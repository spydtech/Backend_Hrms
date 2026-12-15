from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_db, get_user_service
from app.api.v1.endpoints.auth import router
from app.core.security import create_access_token
from app.exceptions import ForbiddenError, UnauthorizedError, register_exception_handlers
from app.models.user import UserRole
from app.schemas.user import UserRegister
from app.services.user_service import UserService


@pytest.mark.asyncio
async def test_list_users_uses_repository_list_all():
    repository = AsyncMock()
    repository.list_all.return_value = ["user"]
    service = UserService(repository)

    assert await service.list_users(offset=3, limit=7) == ["user"]
    repository.list_all.assert_awaited_once_with(offset=3, limit=7)


@pytest.mark.asyncio
async def test_register_checks_permissions_before_email_lookup():
    repository = AsyncMock()
    service = UserService(repository)
    data = UserRegister(name="Test User", email="test@example.com", password="Password1")

    with pytest.raises(UnauthorizedError):
        await service.register(data, None)
    with pytest.raises(ForbiddenError):
        await service.register(data, SimpleNamespace(role=UserRole.employee, company_id=1))
    with pytest.raises(ForbiddenError):
        await service.register(data, SimpleNamespace(role=UserRole.admin, company_id=None))
    repository.get_by_email.assert_not_awaited()


@pytest.mark.asyncio
async def test_register_uses_admins_company(monkeypatch):
    repository = AsyncMock()
    repository.get_by_email.return_value = None
    repository.create.return_value = SimpleNamespace(id=12, company_id=7, role=UserRole.employee)
    repository.count_by_company_and_role.return_value = 0
    repository.session.get.return_value = SimpleNamespace(slug="test")
    repository.session.add = lambda record: None
    from app.services import n8n_automation
    monkeypatch.setattr(n8n_automation, "queue_onboarding", AsyncMock())
    monkeypatch.setattr("app.services.user_service.hash_password", lambda password: "hashed")
    data = UserRegister(name="Test User", email="test@example.com", password="Password1")

    await UserService(repository).register(data, SimpleNamespace(role=UserRole.admin, company_id=7))

    assert repository.create.await_args.kwargs["company_id"] == 7
    n8n_automation.queue_onboarding.assert_awaited_once()


def test_registration_endpoint_requires_active_unsuspended_user():
    app = FastAPI()
    app.include_router(router, prefix="/api/v1")
    register_exception_handlers(app)
    repository = AsyncMock()
    service = UserService(repository)
    session = repository.session
    app.dependency_overrides[get_user_service] = lambda: service
    app.dependency_overrides[get_db] = lambda: session
    payload = {"name": "Test User", "email": "test@example.com", "password": "Password1"}
    headers = {"Authorization": f"Bearer {create_access_token(1)}"}
    with TestClient(app) as client:
        assert client.post("/api/v1/auth/register", json=payload).status_code == 401
        assert client.post("/api/v1/auth/register", json=payload, headers={"Authorization": "Bearer invalid"}).status_code == 401
        repository.get.return_value = SimpleNamespace(id=1, role=UserRole.admin, company_id=7, is_active=False)
        assert client.post("/api/v1/auth/register", json=payload, headers=headers).status_code == 401
        repository.get.return_value.is_active = True
        session.get.return_value = SimpleNamespace(is_active=False)
        assert client.post("/api/v1/auth/register", json=payload, headers=headers).status_code == 403
    repository.create.assert_not_awaited()
