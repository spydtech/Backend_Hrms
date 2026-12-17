from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.deps import get_current_user, get_db
from app.api.v1.endpoints.website_enquiries import router
from app.exceptions import register_exception_handlers
from app.models.user import UserRole


@pytest.mark.asyncio
async def test_public_submission_and_super_admin_inbox():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.execute(text("""CREATE TABLE website_enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT, kind VARCHAR(16) NOT NULL,
                name VARCHAR(100) NOT NULL, email VARCHAR(254) NOT NULL,
                company VARCHAR(150), message TEXT NOT NULL,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""))
        factory = async_sessionmaker(engine, expire_on_commit=False)

        async def db():
            async with factory() as session:
                yield session

        app = FastAPI()
        register_exception_handlers(app)
        app.include_router(router)
        app.dependency_overrides[get_db] = db
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            payload = {"kind": "customer", "name": "  Alex  ", "email": "alex@example.com", "company": "", "message": "  Hello  "}
            response = await client.post("/website/enquiries", json=payload)
            assert response.status_code == 201
            assert (await client.post("/website/enquiries", json={**payload, "message": "  "})).status_code == 422
            assert (await client.post("/website/enquiries", json={**payload, "email": "invalid"})).status_code == 422
            assert (await client.post("/website/enquiries", json={**payload, "kind": "other"})).status_code == 422
            assert (await client.get("/platform/enquiries")).status_code == 401

            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role=UserRole.company_admin)
            assert (await client.get("/platform/enquiries")).status_code == 403
            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role=UserRole.super_admin)
            assert (await client.post("/website/enquiries", json={**payload, "kind": "investor"})).status_code == 201
            result = (await client.get("/platform/enquiries", params={"kind": "customer"})).json()
            assert result["total"] == 1
            assert result["data"][0]["name"] == "Alex"
            assert result["data"][0]["message"] == "Hello"
            assert (await client.get("/platform/enquiries", params={"page": 2, "size": 1})).json()["total"] == 2
            assert len((await client.get("/platform/enquiries", params={"page": 2, "size": 1})).json()["data"]) == 1
    finally:
        await engine.dispose()
