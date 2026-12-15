from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.v1.endpoints import company_settings
from app.exceptions import ForbiddenError
from app.models.user import UserRole


@pytest.mark.asyncio
async def test_company_inbox_choice_and_isolation(monkeypatch):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    monkeypatch.setattr(company_settings, "log_activity", AsyncMock())
    try:
        async with engine.begin() as conn:
            await conn.execute(text("CREATE TABLE companies (id INTEGER PRIMARY KEY)"))
            await conn.execute(text("CREATE TABLE company_inbox_settings (company_id INTEGER PRIMARY KEY, enabled BOOLEAN NOT NULL)"))
            await conn.execute(text("INSERT INTO companies VALUES (1), (2)"))
        factory = async_sessionmaker(engine, expire_on_commit=False)
        admin = SimpleNamespace(id=9, role=UserRole.company_admin)
        employee = SimpleNamespace(id=10, role=UserRole.employee)
        company1, company2 = SimpleNamespace(id=1), SimpleNamespace(id=2)
        async with factory() as session:
            assert await company_settings.get_inbox_setting(session, employee, company1) == {"enabled": True}
            with pytest.raises(ForbiddenError):
                await company_settings.update_inbox_setting(
                    company_settings.InboxSettingUpdate(enabled=False), session, employee, company1
                )
            assert await company_settings.update_inbox_setting(
                company_settings.InboxSettingUpdate(enabled=False), session, admin, company1
            ) == {"enabled": False}
            assert await company_settings.get_inbox_setting(session, employee, company1) == {"enabled": False}
            assert await company_settings.get_inbox_setting(session, employee, company2) == {"enabled": True}
            await company_settings.update_inbox_setting(
                company_settings.InboxSettingUpdate(enabled=True), session, admin, company1
            )
            assert await company_settings.get_inbox_setting(session, employee, company1) == {"enabled": True}
        assert company_settings.log_activity.await_count == 2
    finally:
        await engine.dispose()
