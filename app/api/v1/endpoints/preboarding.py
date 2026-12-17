import hashlib
import logging
import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, File, Form, Header, HTTPException, UploadFile, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select

from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.models.hiring import Application, Candidate, JobOpening
from app.models.preboarding import PreboardingDocument, PreboardingInvite
from app.models.user import UserRole

logger = logging.getLogger(__name__)
router = APIRouter(tags=["preboarding verification"])
PRIVATE_DIR = Path(os.environ.get("PREBOARDING_PRIVATE_DIR", str(Path.cwd().parent / "hrms_private_preboarding"))).resolve()
MAX_SIZE = 10 * 1024 * 1024
REVIEWERS = {UserRole.hr, UserRole.hr_admin, UserRole.admin, UserRole.company_admin, UserRole.super_admin}


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _reviewer(user):
    if user.role not in REVIEWERS:
        raise HTTPException(403, "HR or administrator access required")


async def _application(session, app_id, company_id, lock=False):
    query = select(Application.id, Application.stage).where(Application.id == app_id, Application.company_id == company_id)
    if lock:
        query = query.with_for_update()
    app = (await session.execute(query)).first()
    if not app:
        raise HTTPException(404, "Application not found")
    return app


async def _candidate(session, token, lock=False):
    if not token or len(token) > 200:
        raise HTTPException(401, "Invalid or expired upload link")
    query = select(PreboardingInvite).where(PreboardingInvite.token_hash == hashlib.sha256(token.encode()).hexdigest())
    if lock:
        query = query.with_for_update()
    invite = (await session.execute(query)).scalar_one_or_none()
    if not invite or invite.revoked_at or invite.expires_at <= now():
        raise HTTPException(401, "Invalid or expired upload link")
    return invite


def _serialize(doc):
    return {"id": doc.id, "category": doc.category, "file_name": doc.file_name, "status": doc.status,
            "review_note": doc.review_note, "uploaded_at": doc.uploaded_at, "reviewed_at": doc.reviewed_at,
            "version": doc.file_key}


@router.get("/hiring/preboarding/applications")
async def applications(session: DbSession, current_user: CurrentUser, company: CurrentCompany,
                       page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
    _reviewer(current_user)
    rows = (await session.execute(
        select(Application.id, Application.stage, Candidate.name, JobOpening.title)
        .join(Candidate, Candidate.id == Application.candidate_id)
        .join(JobOpening, JobOpening.id == Application.job_id)
        .where(Application.company_id == company.id, Candidate.company_id == company.id, JobOpening.company_id == company.id)
        .order_by(Application.id.desc()).offset((page - 1) * size).limit(size + 1)
    )).all()
    return {"data": [{"id": row.id, "stage": row.stage, "name": row.name, "job": row.title} for row in rows[:size]], "has_more": len(rows) > size}


@router.post("/hiring/applications/{app_id}/preboarding/invite")
async def create_invite(app_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    _reviewer(current_user)
    app = await _application(session, app_id, company.id, lock=True)
    if app.stage in ("rejected", "hired"):
        raise HTTPException(409, "Cannot invite a rejected or already hired application")
    token = secrets.token_urlsafe(32)
    invite = await session.get(PreboardingInvite, app_id)
    if not invite:
        invite = PreboardingInvite(application_id=app_id)
        session.add(invite)
    invite.token_hash = hashlib.sha256(token.encode()).hexdigest()
    invite.expires_at = now() + timedelta(days=7)
    invite.revoked_at = None
    await session.commit()
    return {"token": token, "expires_at": invite.expires_at}


@router.get("/hiring/applications/{app_id}/preboarding")
async def admin_documents(app_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    _reviewer(current_user)
    await _application(session, app_id, company.id)
    docs = (await session.execute(select(PreboardingDocument).where(PreboardingDocument.application_id == app_id).order_by(PreboardingDocument.id))).scalars().all()
    return {"documents": [_serialize(d) for d in docs]}


@router.get("/preboarding/documents")
async def candidate_documents(session: DbSession, token: str | None = Header(None, alias="X-Preboarding-Token")):
    invite = await _candidate(session, token)
    docs = (await session.execute(select(PreboardingDocument).where(PreboardingDocument.application_id == invite.application_id))).scalars().all()
    return {"documents": [{k: v for k, v in _serialize(d).items() if k != "version"} for d in docs], "expires_at": invite.expires_at}


@router.post("/preboarding/documents")
async def candidate_upload(
    session: DbSession, category: Literal["identity", "address", "employment", "education"] = Form(...),
    file: UploadFile = File(...), token: str | None = Header(None, alias="X-Preboarding-Token"),
):
    invite = await _candidate(session, token)
    application = (await session.execute(
        select(Application.stage).where(Application.id == invite.application_id).with_for_update()
    )).scalar_one_or_none()
    if application is None or application in ("rejected", "hired"):
        raise HTTPException(409, "This application is no longer accepting documents")
    invite = await _candidate(session, token, lock=True)
    content = await file.read(MAX_SIZE + 1)
    if not content or len(content) > MAX_SIZE:
        raise HTTPException(413, "File must be non-empty and at most 10 MB")
    if not (content.startswith(b"%PDF-") or content.startswith(b"\x89PNG\r\n\x1a\n") or content.startswith(b"\xff\xd8\xff")):
        raise HTTPException(400, "Only PDF, PNG or JPEG files are supported")
    PRIVATE_DIR.mkdir(parents=True, exist_ok=True)
    if PRIVATE_DIR == Path("uploads").resolve() or Path("uploads").resolve() in PRIVATE_DIR.parents:
        raise HTTPException(500, "Private document storage cannot be inside the public uploads directory")
    key = uuid4().hex
    path = PRIVATE_DIR / key
    path.write_bytes(content)
    try:
        doc = (await session.execute(select(PreboardingDocument).where(
            PreboardingDocument.application_id == invite.application_id, PreboardingDocument.category == category
        ).with_for_update())).scalar_one_or_none()
        old_key = doc.file_key if doc else None
        if not doc:
            doc = PreboardingDocument(application_id=invite.application_id, category=category)
            session.add(doc)
        doc.file_key = key
        doc.file_name = Path((file.filename or "document").replace("\\", "/")).name[:255]
        doc.status, doc.review_note, doc.reviewed_at, doc.reviewed_by = "pending", None, None, None
        doc.uploaded_at = now()
        await session.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    if old_key:
        try:
            (PRIVATE_DIR / old_key).unlink(missing_ok=True)
        except OSError:
            logger.exception("Could not remove replaced preboarding document")
    return {"message": "Document uploaded for review"}


@router.get("/hiring/applications/{app_id}/preboarding/{document_id}/file")
async def admin_file(app_id: int, document_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    _reviewer(current_user)
    await _application(session, app_id, company.id)
    doc = await session.get(PreboardingDocument, document_id)
    if not doc or doc.application_id != app_id or not (PRIVATE_DIR / doc.file_key).is_file():
        raise HTTPException(404, "Document not found")
    return FileResponse(PRIVATE_DIR / doc.file_key, filename=doc.file_name, media_type="application/octet-stream", headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})


class Review(BaseModel):
    status: Literal["verified", "rejected"]
    version: str = Field(min_length=32, max_length=32)
    note: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def check_note(self):
        self.note = self.note.strip() if self.note else None
        if self.status == "rejected" and not self.note:
            raise ValueError("A rejection reason is required")
        return self


@router.put("/hiring/applications/{app_id}/preboarding/{document_id}")
async def review(app_id: int, document_id: int, payload: Review, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    _reviewer(current_user)
    await _application(session, app_id, company.id, lock=True)
    doc = (await session.execute(select(PreboardingDocument).where(
        PreboardingDocument.id == document_id, PreboardingDocument.application_id == app_id
    ).with_for_update())).scalar_one_or_none()
    if not doc:
        raise HTTPException(404, "Document not found")
    if not secrets.compare_digest(doc.file_key, payload.version):
        raise HTTPException(409, "Document changed. Reload and review the current version")
    doc.status, doc.review_note, doc.reviewed_by, doc.reviewed_at = payload.status, payload.note, current_user.id, now()
    await session.commit()
    return _serialize(doc)
