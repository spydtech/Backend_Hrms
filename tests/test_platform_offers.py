from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.deps import get_current_user, get_platform_service
from app.api.v1.endpoints.platform import PlatformOfferCreate, PlatformOfferUpdate, router
from app.exceptions import BadRequestError, NotFoundError, register_exception_handlers
from app.models.user import UserRole
from app.services.platform_service import PlatformService


def test_campaign_schedule_and_safe_destination_validation():
    payload = PlatformOfferCreate(
        category="advertisement", title="Example", summary="Sample ad",
        starts_at="2026-12-14T10:00:00+05:30",
        destination_url="https://example.test/offer",
    )
    assert payload.starts_at == datetime(2026, 12, 14, 4, 30)
    assert PlatformOfferUpdate(ends_at="2026-12-14T10:00:00Z").ends_at == datetime(2026, 12, 14, 10)
    for url in ("javascript:alert(1)", "http://example.test", "https://u:p@example.test", "https://bad host"):
        with pytest.raises(ValidationError):
            PlatformOfferCreate(category="advertisement", title="Example", summary="Sample", destination_url=url)
    with pytest.raises(ValidationError):
        PlatformOfferCreate(category="promotion", title="  ", summary="Sample")


@pytest.mark.asyncio
async def test_campaign_visibility_response_and_tenant_isolation():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.execute(text("CREATE TABLE companies (id INTEGER PRIMARY KEY, name TEXT NOT NULL, billing_email TEXT)"))
            await conn.execute(text("INSERT INTO companies VALUES (1, 'Company A', 'billing@example.test'), (2, 'Company B', NULL)"))
            await conn.execute(text("""CREATE TABLE platform_offers (
                id INTEGER PRIMARY KEY, category TEXT NOT NULL, title TEXT NOT NULL, summary TEXT NOT NULL,
                description TEXT, destination_url TEXT, price_per_employee NUMERIC, currency TEXT NOT NULL,
                starts_at DATETIME, ends_at DATETIME, is_active BOOLEAN NOT NULL, created_by INTEGER,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)"""))
            await conn.execute(text("""CREATE TABLE company_offer_responses (
                id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL, offer_id INTEGER NOT NULL,
                user_id INTEGER, status TEXT NOT NULL, responded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(company_id, offer_id))"""))
        factory = async_sessionmaker(engine, expire_on_commit=False)
        async with factory() as session:
            svc = PlatformService(session)
            now = datetime.utcnow()
            payload = PlatformOfferCreate(category="advertisement", title="New service", summary="Offer",
                starts_at=now - timedelta(minutes=1), ends_at=now + timedelta(hours=1),
                destination_url="https://example.test").model_dump()
            offer = await svc.create_offer(payload, 9)
            future = dict(payload, title="Future", starts_at=now + timedelta(days=1), ends_at=None)
            await svc.create_offer(future, 9)
            await session.commit()
            assert [x["id"] for x in await svc.list_company_offers(1)] == [offer["id"]]
            assert (await svc.list_company_offers(2))[0]["destination_url"] == "https://example.test"
            await svc.respond_to_offer(1, offer["id"], 9, "interested")
            await session.commit()
            assert await svc.list_company_offers(1) == []
            assert len(await svc.list_company_offers(2)) == 1
            assert (await svc.list_offers())[-1]["response_count"]["interested"] == 1
            responses = await svc.list_offer_responses(offer["id"])
            assert [(r["company_name"], r["billing_email"], r["status"]) for r in responses] == [
                ("Company A", "billing@example.test", "interested")
            ]
            with pytest.raises(NotFoundError):
                await svc.list_offer_responses(999)
            await svc.update_offer(offer["id"], {"is_active": False})
            await session.commit()
            with pytest.raises(NotFoundError):
                await svc.respond_to_offer(2, offer["id"], 10, "dismissed")
            with pytest.raises(BadRequestError):
                await svc.update_offer(offer["id"], {"is_active": None})
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_response_contacts_are_super_admin_only():
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(router)
    service = SimpleNamespace(list_offer_responses=AsyncMock(return_value=[]))
    app.dependency_overrides[get_platform_service] = lambda: service
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role=UserRole.company_admin)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        assert (await client.get("/platform/offers/1/responses")).status_code == 403
        service.list_offer_responses.assert_not_awaited()
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role=UserRole.super_admin)
        assert (await client.get("/platform/offers/1/responses")).json() == {"data": []}
