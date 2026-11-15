# # app/api/v1/endpoints/hiring_public.py
# import uuid
# from pathlib import Path

# from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile, status
# from sqlalchemy import select
# from sqlalchemy.orm import selectinload

# from app.api.deps import DbSession
# from app.exceptions import NotFoundError
# from app.models.hiring import Application, Candidate, JobOpening, Offer
# from app.schemas.hiring import JobPublicRead

# router = APIRouter(prefix="/careers", tags=["careers"])

# UPLOAD_RESUMES = Path("uploads/resumes")
# UPLOAD_RESUMES.mkdir(parents=True, exist_ok=True)
# MAX_RESUME_BYTES = 10 * 1024 * 1024
# ALLOWED_EXT = {".pdf", ".doc", ".docx"}


# @router.get("/jobs", response_model=list[JobPublicRead])
# async def public_jobs(session: DbSession):
#     """No auth — list open jobs for the public careers page."""
#     rows = (
#         await session.execute(
#             select(JobOpening)
#             .where(JobOpening.status == "open")
#             .order_by(JobOpening.created_at.desc())
#         )
#     ).scalars().all()
#     return rows


# @router.get("/jobs/{slug}", response_model=JobPublicRead)
# async def public_job(slug: str, session: DbSession):
#     job = (
#         await session.execute(select(JobOpening).where(JobOpening.slug == slug))
#     ).scalar_one_or_none()
#     if not job or job.status != "open":
#         raise NotFoundError("Job not found or closed")
#     return job


# @router.post("/jobs/{slug}/apply", status_code=status.HTTP_201_CREATED)
# async def public_apply(
#     slug: str,
#     request: Request,
#     session: DbSession,
#     name: str = Form(...),
#     email: str = Form(...),
#     phone: str | None = Form(None),
#     portfolio_url: str | None = Form(None),
#     linkedin_url: str | None = Form(None),
#     current_ctc: str | None = Form(None),
#     expected_ctc: str | None = Form(None),
#     notice_period_days: int | None = Form(None),
#     resume: UploadFile | None = File(None),
# ):
#     job = (
#         await session.execute(select(JobOpening).where(JobOpening.slug == slug))
#     ).scalar_one_or_none()
#     if not job or job.status != "open":
#         raise NotFoundError("Job not found or closed")

#     resume_url = None
#     if resume:
#         ext = Path(resume.filename or "").suffix.lower()
#         if ext not in ALLOWED_EXT:
#             raise HTTPException(400, detail=f"Unsupported resume type '{ext}'")
#         uniq = f"{uuid.uuid4().hex}{ext}"
#         dest = UPLOAD_RESUMES / uniq
#         size = 0
#         try:
#             with dest.open("wb") as buffer:
#                 while chunk := await resume.read(512 * 1024):
#                     size += len(chunk)
#                     if size > MAX_RESUME_BYTES:
#                         buffer.close()
#                         dest.unlink(missing_ok=True)
#                         raise HTTPException(413, detail="Resume exceeds 10 MB")
#                     buffer.write(chunk)
#         finally:
#             await resume.close()
#         base = str(request.base_url).rstrip("/")
#         resume_url = f"{base}/uploads/resumes/{uniq}"

#     email_lower = email.lower().strip()

#     # Reuse candidate if exists
#     cand = (
#         await session.execute(select(Candidate).where(Candidate.email == email_lower))
#     ).scalar_one_or_none()
#     if not cand:
#         cand = Candidate(
#             name=name.strip(), email=email_lower, phone=phone,
#             portfolio_url=portfolio_url, linkedin_url=linkedin_url,
#             current_ctc=float(current_ctc) if current_ctc else None,
#             expected_ctc=float(expected_ctc) if expected_ctc else None,
#             notice_period_days=notice_period_days,
#             resume_url=resume_url,
#             source="public",
#         )
#         session.add(cand)
#         await session.flush()

#     # Prevent duplicate application for same job
#     existing = (
#         await session.execute(
#             select(Application).where(
#                 Application.job_id == job.id,
#                 Application.candidate_id == cand.id,
#             )
#         )
#     ).scalar_one_or_none()
#     if existing:
#         raise HTTPException(409, detail="You have already applied for this role")

#     app = Application(job_id=job.id, candidate_id=cand.id, stage="applied")
#     session.add(app)
#     await session.commit()
#     await session.refresh(app)

#     return {
#         "success": True,
#         "application_id": app.id,
#         "status_token": app.status_token,
#         "message": "Application received. Save your status link to track progress.",
#     }


# @router.get("/status/{token}")
# async def public_status(token: str, session: DbSession):
#     """Candidate checks their own application status via a secret token."""
#     app = (
#         await session.execute(
#             select(Application)
#             .where(Application.status_token == token)
#             .options(
#                 selectinload(Application.candidate),
#                 selectinload(Application.job),
#                 selectinload(Application.interviews),
#                 selectinload(Application.offers),
#             )
#         )
#     ).scalar_one_or_none()
#     if not app:
#         raise NotFoundError("Application not found")

#     offer = app.offers[0] if app.offers else None
#     return {
#         "application_id": app.id,
#         "job_title": app.job.title,
#         "candidate_name": app.candidate.name,
#         "stage": app.stage,
#         "applied_at": app.applied_at,
#         "interviews": [
#             {
#                 "round_no": i.round_no,
#                 "round_name": i.round_name,
#                 "scheduled_at": i.scheduled_at,
#                 "mode": i.mode,
#                 "status": i.status,
#             }
#             for i in app.interviews
#         ],
#         "offer": {
#             "status": offer.status,
#             "ctc": offer.ctc,
#             "designation": offer.designation,
#             "start_date": offer.start_date,
#             "valid_until": offer.valid_until,
#         } if offer else None,
#     }


# @router.post("/offers/{token}/accept")
# async def public_accept_offer(token: str, session: DbSession):
#     app = (
#         await session.execute(
#             select(Application).where(Application.status_token == token)
#             .options(selectinload(Application.offers))
#         )
#     ).scalar_one_or_none()
#     if not app:
#         raise NotFoundError("Application not found")
#     if not app.offers:
#         raise NotFoundError("No offer to accept")
#     from datetime import datetime
#     offer = app.offers[0]
#     offer.status = "accepted"
#     offer.responded_at = datetime.utcnow()
#     await session.commit()
#     return {"success": True, "message": "Offer accepted. HR will contact you shortly."}


# @router.post("/offers/{token}/decline")
# async def public_decline_offer(token: str, session: DbSession):
#     app = (
#         await session.execute(
#             select(Application).where(Application.status_token == token)
#             .options(selectinload(Application.offers))
#         )
#     ).scalar_one_or_none()
#     if not app:
#         raise NotFoundError("Application not found")
#     if not app.offers:
#         raise NotFoundError("No offer to decline")
#     from datetime import datetime
#     offer = app.offers[0]
#     offer.status = "declined"
#     offer.responded_at = datetime.utcnow()
#     app.stage = "rejected"
#     app.rejected_reason = "Offer declined by candidate"
#     await session.commit()
#     return {"success": True, "message": "Offer declined."}




# app/api/v1/endpoints/hiring_public.py
import uuid
from pathlib import Path

from fastapi import (
    APIRouter, BackgroundTasks, File, Form, HTTPException, Request,
    UploadFile, status,
)
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import DbSession
from app.exceptions import NotFoundError
from app.models.hiring import Application, Candidate, JobOpening
from app.schemas.hiring import JobPublicRead
from app.services.hiring_service import run_application_automations_async

router = APIRouter(prefix="/careers", tags=["careers"])

UPLOAD_RESUMES = Path("uploads/resumes")
UPLOAD_RESUMES.mkdir(parents=True, exist_ok=True)
MAX_RESUME_BYTES = 10 * 1024 * 1024
ALLOWED_EXT = {".pdf", ".doc", ".docx"}


async def _dispatch_application(application_id: int) -> None:
    from app.db.session import AsyncSessionLocal
    async with AsyncSessionLocal() as bg:
        try:
            await run_application_automations_async(bg, application_id)
        except Exception:
            import logging
            logging.getLogger(__name__).exception(
                "[automation] application %s failed", application_id
            )


@router.get("/jobs", response_model=list[JobPublicRead])
async def public_jobs(session: DbSession):
    rows = (await session.execute(
        select(JobOpening).where(JobOpening.status == "open")
        .order_by(JobOpening.created_at.desc())
    )).scalars().all()
    return rows


@router.get("/jobs/{slug}", response_model=JobPublicRead)
async def public_job(slug: str, session: DbSession):
    job = (await session.execute(
        select(JobOpening).where(JobOpening.slug == slug)
    )).scalar_one_or_none()
    if not job or job.status != "open":
        raise NotFoundError("Job not found or closed")
    return job


@router.post("/jobs/{slug}/apply", status_code=status.HTTP_201_CREATED)
async def public_apply(
    slug: str, request: Request, session: DbSession,
    background_tasks: BackgroundTasks,
    name: str = Form(...), email: str = Form(...),
    phone: str | None = Form(None),
    portfolio_url: str | None = Form(None),
    linkedin_url: str | None = Form(None),
    current_ctc: str | None = Form(None),
    expected_ctc: str | None = Form(None),
    notice_period_days: int | None = Form(None),
    resume: UploadFile | None = File(None),
):
    job = (await session.execute(
        select(JobOpening).where(JobOpening.slug == slug)
    )).scalar_one_or_none()
    if not job or job.status != "open":
        raise NotFoundError("Job not found or closed")

    resume_url = None
    if resume:
        ext = Path(resume.filename or "").suffix.lower()
        if ext not in ALLOWED_EXT:
            raise HTTPException(400, detail=f"Unsupported resume type '{ext}'")
        uniq = f"{uuid.uuid4().hex}{ext}"
        dest = UPLOAD_RESUMES / uniq
        size = 0
        try:
            with dest.open("wb") as buffer:
                while chunk := await resume.read(512 * 1024):
                    size += len(chunk)
                    if size > MAX_RESUME_BYTES:
                        buffer.close()
                        dest.unlink(missing_ok=True)
                        raise HTTPException(413, detail="Resume exceeds 10 MB")
                    buffer.write(chunk)
        finally:
            await resume.close()
        base = str(request.base_url).rstrip("/")
        resume_url = f"{base}/uploads/resumes/{uniq}"

    email_lower = email.lower().strip()
    cand = (await session.execute(
        select(Candidate).where(Candidate.email == email_lower)
    )).scalar_one_or_none()
    if not cand:
        cand = Candidate(
            name=name.strip(), email=email_lower, phone=phone,
            portfolio_url=portfolio_url, linkedin_url=linkedin_url,
            current_ctc=float(current_ctc) if current_ctc else None,
            expected_ctc=float(expected_ctc) if expected_ctc else None,
            notice_period_days=notice_period_days,
            resume_url=resume_url, source="public",
        )
        session.add(cand)
        await session.flush()

    existing = (await session.execute(
        select(Application).where(
            Application.job_id == job.id,
            Application.candidate_id == cand.id,
        )
    )).scalar_one_or_none()
    if existing:
        raise HTTPException(409, detail="You have already applied for this role")

    app = Application(job_id=job.id, candidate_id=cand.id, stage="applied")
    session.add(app)
    await session.commit()
    await session.refresh(app)

    background_tasks.add_task(_dispatch_application, app.id)

    return {
        "success": True,
        "application_id": app.id,
        "status_token": app.status_token,
        "message": "Application received. Save your status link to track progress.",
    }


@router.get("/status/{token}")
async def public_status(token: str, session: DbSession):
    app = (await session.execute(
        select(Application).where(Application.status_token == token)
        .options(
            selectinload(Application.candidate), selectinload(Application.job),
            selectinload(Application.interviews), selectinload(Application.offers),
        )
    )).scalar_one_or_none()
    if not app:
        raise NotFoundError("Application not found")
    offer = app.offers[0] if app.offers else None
    return {
        "application_id": app.id, "job_title": app.job.title,
        "candidate_name": app.candidate.name, "stage": app.stage,
        "applied_at": app.applied_at,
        "interviews": [
            {
                "round_no": i.round_no, "round_name": i.round_name,
                "scheduled_at": i.scheduled_at, "mode": i.mode, "status": i.status,
            }
            for i in app.interviews
        ],
        "offer": {
            "status": offer.status, "ctc": offer.ctc,
            "designation": offer.designation, "start_date": offer.start_date,
            "valid_until": offer.valid_until,
        } if offer else None,
    }


@router.post("/offers/{token}/accept")
async def public_accept_offer(token: str, session: DbSession):
    from datetime import datetime as _dt
    app = (await session.execute(
        select(Application).where(Application.status_token == token)
        .options(selectinload(Application.offers))
    )).scalar_one_or_none()
    if not app:
        raise NotFoundError("Application not found")
    if not app.offers:
        raise NotFoundError("No offer to accept")
    offer = app.offers[0]
    offer.status = "accepted"
    offer.responded_at = _dt.utcnow()
    await session.commit()
    return {"success": True, "message": "Offer accepted. HR will contact you shortly."}


@router.post("/offers/{token}/decline")
async def public_decline_offer(token: str, session: DbSession):
    from datetime import datetime as _dt
    app = (await session.execute(
        select(Application).where(Application.status_token == token)
        .options(selectinload(Application.offers))
    )).scalar_one_or_none()
    if not app:
        raise NotFoundError("Application not found")
    if not app.offers:
        raise NotFoundError("No offer to decline")
    offer = app.offers[0]
    offer.status = "declined"
    offer.responded_at = _dt.utcnow()
    app.stage = "rejected"
    app.rejected_reason = "Offer declined by candidate"
    await session.commit()
    return {"success": True, "message": "Offer declined."}