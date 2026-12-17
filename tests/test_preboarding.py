from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI, HTTPException
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.deps import get_current_company, get_current_user, get_db
from app.api.v1.endpoints import preboarding
from app.api.v1.endpoints import hiring, hiring_public
from app.api.v1.endpoints.hiring import hire
from app.models.user import UserRole


@pytest.mark.asyncio
async def test_candidate_upload_and_tenant_review(tmp_path, monkeypatch):
    monkeypatch.setattr(preboarding, "PRIVATE_DIR", tmp_path)
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.execute(text("CREATE TABLE applications (id INTEGER PRIMARY KEY, company_id INTEGER, stage TEXT)"))
            await conn.execute(text("INSERT INTO applications VALUES (1, 7, 'offer'), (2, 8, 'offer')"))
            await conn.execute(text("""CREATE TABLE preboarding_invites (
                application_id INTEGER PRIMARY KEY, token_hash TEXT UNIQUE NOT NULL, expires_at DATETIME NOT NULL, revoked_at DATETIME)"""))
            await conn.execute(text("""CREATE TABLE preboarding_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT, application_id INTEGER NOT NULL, category TEXT NOT NULL,
                file_key TEXT NOT NULL, file_name TEXT NOT NULL, status TEXT NOT NULL, review_note TEXT,
                reviewed_by INTEGER, reviewed_at DATETIME, uploaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(application_id, category))"""))
        factory = async_sessionmaker(engine, expire_on_commit=False)

        async def db():
            async with factory() as session:
                yield session

        app = FastAPI()
        app.include_router(preboarding.router)
        app.dependency_overrides[get_db] = db
        app.dependency_overrides[get_current_company] = lambda: SimpleNamespace(id=7)
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=9, role=UserRole.hr)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            assert (await client.post("/hiring/applications/2/preboarding/invite")).status_code == 404
            token = (await client.post("/hiring/applications/1/preboarding/invite")).json()["token"]
            headers = {"X-Preboarding-Token": token}
            assert (await client.get("/preboarding/documents")).status_code == 401
            assert (await client.post("/preboarding/documents", headers=headers, data={"category": "identity"}, files={"file": ("bad.pdf", b"not a pdf")})).status_code == 400
            assert (await client.post("/preboarding/documents", headers=headers, data={"category": "identity"}, files={"file": ("id.pdf", b"%PDF-1.4 example")})).status_code == 200
            doc = (await client.get("/hiring/applications/1/preboarding")).json()["documents"][0]
            assert doc["status"] == "pending"
            assert (await client.get(f"/hiring/applications/2/preboarding/{doc['id']}/file")).status_code == 404
            assert (await client.put(f"/hiring/applications/1/preboarding/{doc['id']}", json={"status": "rejected", "version": doc["version"]})).status_code == 422
            response = await client.put(f"/hiring/applications/1/preboarding/{doc['id']}", json={"status": "rejected", "version": doc["version"], "note": "Unreadable"})
            assert response.status_code == 200
            assert (await client.get("/preboarding/documents", headers=headers)).json()["documents"][0]["review_note"] == "Unreadable"
            assert (await client.post("/preboarding/documents", headers=headers, data={"category": "identity"}, files={"file": ("new.pdf", b"%PDF-1.4 new")})).status_code == 200
            assert (await client.put(f"/hiring/applications/1/preboarding/{doc['id']}", json={"status": "verified", "version": doc["version"]})).status_code == 409
            new = (await client.get("/hiring/applications/1/preboarding")).json()["documents"][0]
            assert new["status"] == "pending"
            assert (await client.put(f"/hiring/applications/1/preboarding/{doc['id']}", json={"status": "verified", "version": new["version"]})).status_code == 200
            assert len(list(tmp_path.iterdir())) == 1
            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=3, role=UserRole.employee)
            assert (await client.get("/hiring/applications/1/preboarding")).status_code == 403
            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=9, role=UserRole.hr)
            new_token = (await client.post("/hiring/applications/1/preboarding/invite")).json()["token"]
            assert (await client.get("/preboarding/documents", headers=headers)).status_code == 401
            async with engine.begin() as conn:
                await conn.execute(text("UPDATE preboarding_invites SET expires_at = '2000-01-01 00:00:00' WHERE application_id = 1"))
            assert (await client.get("/preboarding/documents", headers={"X-Preboarding-Token": new_token})).status_code == 401
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_hire_requires_verified_documents():
    app_result = SimpleNamespace(scalar_one_or_none=lambda: SimpleNamespace(id=1, stage="offer"))
    docs_result = SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: []))
    session = SimpleNamespace(execute=AsyncMock(side_effect=[app_result, docs_result]))
    with pytest.raises(HTTPException) as exc:
        await hire(1, session, SimpleNamespace(role=UserRole.hr_admin), SimpleNamespace(id=7))
    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_hire_requires_all_documents_and_revokes_link(monkeypatch):
    app_obj = SimpleNamespace(id=1, stage="offer")
    docs = [SimpleNamespace(category="identity", status="verified"), SimpleNamespace(category="address", status="pending")]
    invite = SimpleNamespace(revoked_at=None)
    session = SimpleNamespace(
        execute=AsyncMock(side_effect=lambda *args: SimpleNamespace(scalar_one_or_none=lambda: app_obj, scalars=lambda: SimpleNamespace(all=lambda: docs))),
        get=AsyncMock(return_value=invite),
        commit=AsyncMock(),
    )
    convert = AsyncMock(return_value=SimpleNamespace(id=42))
    monkeypatch.setattr(hiring, "convert_to_employee", convert)
    user, company = SimpleNamespace(role=UserRole.hr_admin), SimpleNamespace(id=7)
    with pytest.raises(HTTPException) as exc:
        await hire(1, session, user, company)
    assert exc.value.status_code == 409
    convert.assert_not_awaited()
    docs[1].status = "verified"
    assert await hire(1, session, user, company) == {"success": True, "user_id": 42}
    assert app_obj.stage == "hired"
    assert invite.revoked_at is not None
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_hired_stage_cannot_bypass_verification_or_be_reopened(monkeypatch):
    user = SimpleNamespace(role=UserRole.hr_admin)
    company = SimpleNamespace(id=7)
    session = SimpleNamespace(execute=AsyncMock())
    with pytest.raises(HTTPException) as exc:
        await hiring.create_application(hiring.ApplicationCreate(job_id=1, candidate_id=1, stage=" Hired "), session, user, company, None)
    assert exc.value.status_code == 400
    with pytest.raises(HTTPException) as exc:
        await hiring.update_stage(1, hiring.ApplicationStageUpdate(stage="hired"), session, user, company)
    assert exc.value.status_code == 400

    app_obj = SimpleNamespace(id=1, stage="hired", company_id=7, offers=[SimpleNamespace(status="sent")])
    session.execute.return_value = SimpleNamespace(scalar_one_or_none=lambda: app_obj)
    with pytest.raises(HTTPException) as exc:
        await hiring.update_stage(1, hiring.ApplicationStageUpdate(stage="offer"), session, user, company)
    assert exc.value.status_code == 409
    with pytest.raises(HTTPException) as exc:
        await hire(1, session, user, company)
    assert exc.value.status_code == 409

    monkeypatch.setattr(hiring_public, "_require_hiring_service", AsyncMock())
    for action in (hiring_public.accept_offer, hiring_public.decline_offer):
        with pytest.raises(HTTPException) as exc:
            await action("token", session)
        assert exc.value.status_code == 409
    assert app_obj.stage == "hired"
    assert app_obj.offers[0].status == "sent"
