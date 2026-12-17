from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.deps import get_current_company, get_current_user, get_db
from app.api.v1.endpoints.documents import router
from app.exceptions import register_exception_handlers
from app.models.user import User, UserRole


@pytest.mark.asyncio
async def test_document_review_tenant_permissions_and_updates():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            columns = ", ".join(f'"{c.name}" TEXT' for c in User.__table__.columns if c.name not in ("id", "company_id"))
            await conn.execute(text(f"CREATE TABLE users (id INTEGER PRIMARY KEY, company_id INTEGER, {columns})"))
            await conn.execute(text("""CREATE TABLE documents (
                id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, employee_id TEXT, id_type TEXT NOT NULL,
                id_number TEXT, file_path TEXT, file_name TEXT,
                uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP, updated_at DATETIME DEFAULT CURRENT_TIMESTAMP)"""))
            await conn.execute(text("""CREATE TABLE document_reviews (
                document_id INTEGER PRIMARY KEY, status TEXT NOT NULL, comment TEXT,
                reviewed_by INTEGER, reviewed_at DATETIME NOT NULL)"""))
            await conn.execute(text("""INSERT INTO users (id, company_id, name, email, hashed_password, role, employee_id, is_active)
                VALUES (1, 7, 'Employee', 'a@example.com', 'x', 'employee', 'E1', '1'),
                       (2, 8, 'Other', 'b@example.com', 'x', 'employee', 'E2', '1')"""))
            await conn.execute(text("""INSERT INTO documents (id, user_id, employee_id, id_type, id_number, file_path, file_name)
                VALUES (10, 1, 'E1', 'passport', '123', '/uploads/documents/a.pdf', 'a.pdf'),
                       (11, 2, 'E2', 'passport', '456', '/uploads/documents/b.pdf', 'b.pdf')"""))
        factory = async_sessionmaker(engine, expire_on_commit=False)

        async def db():
            async with factory() as session:
                yield session

        app = FastAPI()
        register_exception_handlers(app)
        app.include_router(router)
        app.dependency_overrides[get_db] = db
        app.dependency_overrides[get_current_company] = lambda: SimpleNamespace(id=7)
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=9, employee_id="HR", role=UserRole.hr, company_id=7)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            queue = (await client.get("/aadhar/reviews")).json()
            assert queue["total"] == 1
            doc = queue["data"][0]
            assert doc["id"] == 10 and doc["review_status"] == "pending"
            assert (await client.put("/aadhar/reviews/11", json={"status": "verified", "version": doc["version"]})).status_code == 404
            assert (await client.get("/aadhar/reviews/11/file")).status_code == 404
            assert (await client.put("/aadhar/reviews/10", json={"status": "rejected", "version": doc["version"]})).status_code == 422
            response = await client.put("/aadhar/reviews/10", json={"status": "verified", "version": doc["version"]})
            assert response.status_code == 200 and response.json()["review_status"] == "verified"

            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1, employee_id="E1", role=UserRole.employee, company_id=7)
            assert (await client.get("/aadhar/reviews")).status_code == 403
            assert (await client.put("/aadhar/reviews/10", json={"status": "verified", "version": doc["version"]})).status_code == 403
            assert (await client.get("/aadhar/get/E1")).json()[0]["review_status"] == "verified"

            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1, employee_id="E1", role=UserRole.hr, company_id=7)
            assert (await client.get("/aadhar/reviews")).json()["total"] == 0
            assert (await client.put("/aadhar/reviews/10", json={"status": "verified", "version": doc["version"]})).status_code == 404
            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1, employee_id="E1", role=UserRole.employee, company_id=7)
            assert (await client.put("/aadhar/update", data={"idType": "passport", "idNumber": "new", "employeeId": "E1"})).status_code == 200
            assert (await client.get("/aadhar/get/E1")).json()[0]["review_status"] == "pending"

            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=9, employee_id="HR", role=UserRole.hr, company_id=7)
            assert (await client.put("/aadhar/reviews/10", json={"status": "verified", "version": doc["version"]})).status_code == 409
            version = (await client.get("/aadhar/reviews")).json()["data"][0]["version"]
            rejected = await client.put("/aadhar/reviews/10", json={"status": "rejected", "version": version, "comment": "Unreadable"})
            assert rejected.status_code == 200 and rejected.json()["review_comment"] == "Unreadable"
    finally:
        await engine.dispose()
