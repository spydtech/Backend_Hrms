from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.api.v1.endpoints.auth import PasswordChange, change_password
from app.api.v1.endpoints.employees import _PasswordChange, update_password
from app.core.security import hash_password, verify_password
from app.exceptions import ForbiddenError, UnauthorizedError
from app.exceptions import BadRequestError
from app.models.user import UserRole


@pytest.mark.asyncio
async def test_company_admin_can_reset_employee_without_current_password():
    session = AsyncMock()
    target = SimpleNamespace(id=2, role=UserRole.employee, hashed_password="old")
    result = MagicMock()
    result.scalar_one_or_none.return_value = target
    session.execute.return_value = result
    await update_password("employee@example.test", _PasswordChange(newPassword="NewPassword1"),
                          session, SimpleNamespace(id=1, role=UserRole.company_admin), SimpleNamespace(id=7))
    assert verify_password("NewPassword1", target.hashed_password)
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_self_change_requires_current_password():
    session = AsyncMock()
    user = SimpleNamespace(id=2, role=UserRole.employee, hashed_password=hash_password("OldPassword1"))
    result = MagicMock()
    result.scalar_one_or_none.return_value = user
    session.execute.return_value = result
    with pytest.raises(UnauthorizedError):
        await update_password("employee@example.test", _PasswordChange(newPassword="NewPassword1"),
                              session, SimpleNamespace(id=2, role=UserRole.employee), SimpleNamespace(id=7))
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_auth_change_accepts_json_body():
    session = AsyncMock()
    user = SimpleNamespace(hashed_password=hash_password("OldPassword1"))
    result = await change_password(PasswordChange(currentPassword="OldPassword1", newPassword="NewPassword1"), user, session)
    assert result.message == "password updated successfully"
    assert verify_password("NewPassword1", user.hashed_password)


@pytest.mark.asyncio
async def test_auth_change_rejects_confirmation_mismatch():
    session = AsyncMock()
    user = SimpleNamespace(hashed_password=hash_password("OldPassword1"))
    with pytest.raises(BadRequestError, match="do not match"):
        await change_password(PasswordChange(currentPassword="OldPassword1", newPassword="NewPassword1", confirmPassword="Mismatch1"), user, session)
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_regular_admin_cannot_reset_company_admin():
    session = AsyncMock()
    target = SimpleNamespace(id=2, role=UserRole.company_admin, hashed_password="old")
    result = MagicMock()
    result.scalar_one_or_none.return_value = target
    session.execute.return_value = result
    with pytest.raises(ForbiddenError):
        await update_password("owner@example.test", _PasswordChange(newPassword="NewPassword1"),
                              session, SimpleNamespace(id=1, role=UserRole.admin), SimpleNamespace(id=7))
