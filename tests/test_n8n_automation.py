from datetime import datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models.n8n_automation import N8nCompanySettings, N8nOnboardingEvent
from app.models.user import UserRole
from app.api.v1.endpoints.automation import _require_n8n_admin
from app.exceptions import ForbiddenError
from app.services import n8n_automation as n8n


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setattr(n8n.settings, "N8N_ONBOARDING_WEBHOOK_URL", "https://n8n.example.test/webhook/onboarding")
    monkeypatch.setattr(n8n.settings, "N8N_WEBHOOK_TOKEN", "test-token")


@pytest.mark.asyncio
async def test_queue_requires_tenant_opt_in_even_if_configuration_is_temporarily_unavailable(configured):
    session = AsyncMock()
    session.add = MagicMock()
    user = SimpleNamespace(id=7, company_id=2)
    session.get.return_value = None
    await n8n.queue_onboarding(session, user)
    session.add.assert_not_called()
    session.get.return_value = N8nCompanySettings(company_id=2, onboarding_enabled=True)
    await n8n.queue_onboarding(session, user)
    event = session.add.call_args.args[0]
    assert (event.company_id, event.user_id) == (2, 7)
    n8n.settings.N8N_WEBHOOK_TOKEN = None
    session.add.reset_mock()
    await n8n.queue_onboarding(session, user)
    session.add.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [200, 503])
async def test_delivery_success_or_retry(configured, status):
    event = N8nOnboardingEvent(id="event-id", company_id=2, user_id=7, attempts=0,
                               next_attempt_at=datetime.utcnow())
    session = AsyncMock()
    result = MagicMock()
    result.scalar_one_or_none.return_value = event
    user_result = MagicMock()
    user_result.one_or_none.return_value = SimpleNamespace(
        id=7, company_id=2, is_active=True, name="Test User", email="test@example.test"
    )
    session.execute.side_effect = [result, user_result]
    requests = []

    def handle(request):
        requests.append(request)
        return httpx.Response(status, request=request)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
        assert await n8n.deliver_one(session, client)
    assert requests[0].headers["Authorization"] == "Bearer test-token"
    assert b'"company_id":2' in requests[0].content
    assert b'"event_id":"event-id"' in requests[0].content
    if status == 200:
        session.delete.assert_awaited_once_with(event)
    else:
        session.delete.assert_not_awaited()
        assert event.attempts == 1
        assert event.next_attempt_at > datetime.utcnow()
    session.commit.assert_awaited_once()


def test_admin_only():
    _require_n8n_admin(SimpleNamespace(role=UserRole.company_admin))
    with pytest.raises(ForbiddenError):
        _require_n8n_admin(SimpleNamespace(role=UserRole.employee))


def test_https_configuration_required(configured):
    assert n8n.configured()
    n8n.settings.N8N_ONBOARDING_WEBHOOK_URL = "http://n8n.example.test/webhook"
    assert not n8n.configured()


@pytest.mark.asyncio
async def test_real_queue_delivery_and_tenant_pause(configured):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            for ddl in (
                "CREATE TABLE companies (id INTEGER PRIMARY KEY, is_active BOOLEAN NOT NULL)",
                "CREATE TABLE users (id INTEGER PRIMARY KEY, company_id INTEGER, is_active BOOLEAN, name TEXT, email TEXT)",
                "CREATE TABLE n8n_company_settings (company_id INTEGER PRIMARY KEY, onboarding_enabled BOOLEAN NOT NULL)",
                "CREATE TABLE n8n_onboarding_events (id TEXT PRIMARY KEY, company_id INTEGER NOT NULL, user_id INTEGER UNIQUE NOT NULL, attempts INTEGER NOT NULL, next_attempt_at DATETIME NOT NULL)",
                "INSERT INTO companies VALUES (1, 1), (2, 1)",
                "INSERT INTO users VALUES (11, 1, 1, 'Test', 'test@example.test'), (22, 2, 1, 'Other', 'other@example.test')",
                "INSERT INTO n8n_company_settings VALUES (1, 1), (2, 0)",
            ):
                await conn.execute(text(ddl))
        factory = async_sessionmaker(engine, expire_on_commit=False)
        async with factory() as session:
            await n8n.queue_onboarding(session, SimpleNamespace(id=11, company_id=1))
            await n8n.queue_onboarding(session, SimpleNamespace(id=22, company_id=2))
            await session.rollback()
            assert (await session.execute(text("SELECT count(*) FROM n8n_onboarding_events"))).scalar_one() == 0
            await n8n.queue_onboarding(session, SimpleNamespace(id=11, company_id=1))
            await n8n.queue_onboarding(session, SimpleNamespace(id=22, company_id=2))
            await session.commit()
            assert (await session.execute(text("SELECT count(*) FROM n8n_onboarding_events"))).scalar_one() == 1
            await session.execute(text("UPDATE n8n_company_settings SET onboarding_enabled=0 WHERE company_id=1"))
            await session.commit()
            async with httpx.AsyncClient(transport=httpx.MockTransport(lambda req: httpx.Response(200, request=req))) as client:
                assert not await n8n.deliver_one(session, client)
                await session.execute(text("UPDATE n8n_company_settings SET onboarding_enabled=1 WHERE company_id=1"))
                await session.commit()
                assert await n8n.deliver_one(session, client)
            assert (await session.execute(text("SELECT count(*) FROM n8n_onboarding_events"))).scalar_one() == 0
    finally:
        await engine.dispose()
