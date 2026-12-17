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
from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import DbSession, company_has_active_service
from app.models.company import Company
from app.models.hiring import Application, Candidate, JobOpening, Offer
from app.schemas.hiring import JobRead
# Note: If you don't have JobRead, just remove response_model from endpoints below

router = APIRouter(prefix="/careers", tags=["hiring-public"])


async def _require_hiring_service(session, company_id: int) -> None:
    if not await company_has_active_service(session, company_id, "hiring"):
        raise HTTPException(404, "Job not found")


async def _get_company_by_slug(session: DbSession, company_slug: str) -> Company:
    result = await session.execute(
        select(Company).where(
            Company.slug == company_slug,
            Company.is_active == True,  # noqa: E712
        )
    )
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(404, "Company not found")
    return company


@router.get("/jobs")
async def list_public_jobs(
    session: DbSession,
    company_slug: str,  # ✅ Required to identify which company's jobs to show
):
    company = await _get_company_by_slug(session, company_slug)
    await _require_hiring_service(session, company.id)

    result = await session.execute(
        select(JobOpening)
        .where(
            JobOpening.company_id == company.id,  # ✅
            JobOpening.status == "open",
        )
        .order_by(JobOpening.created_at.desc())
    )
    return result.scalars().all()


@router.get("/jobs/{job_slug}")
async def get_public_job(
    job_slug: str,
    session: DbSession,
):
    # Job slugs are globally unique
    result = await session.execute(
        select(JobOpening)
        .where(
            JobOpening.slug == job_slug,
            JobOpening.status == "open",
        )
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(404, "Job not found")
    await _require_hiring_service(session, job.company_id)
    return job


@router.post("/jobs/{job_slug}/apply", status_code=status.HTTP_201_CREATED)
async def apply_public(
    job_slug: str,
    session: DbSession,
    background_tasks: BackgroundTasks,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(None),
    resume: UploadFile = File(None),
):
    # 1. Find job
    job_res = await session.execute(
        select(JobOpening).where(
            JobOpening.slug == job_slug,
            JobOpening.status == "open",
        )
    )
    job = job_res.scalar_one_or_none()
    if not job:
        raise HTTPException(404, "Job not found")
    await _require_hiring_service(session, job.company_id)

    # 2. Check if candidate already exists for THIS company
    cand_res = await session.execute(
        select(Candidate).where(
            Candidate.email == email.lower().strip(),
            Candidate.company_id == job.company_id,  # ✅
        )
    )
    candidate = cand_res.scalar_one_or_none()

    if not candidate:
        candidate = Candidate(
            name=name.strip(),
            email=email.lower().strip(),
            phone=phone,
            company_id=job.company_id,  # ✅
        )
        session.add(candidate)
        await session.flush()

    # 3. Prevent duplicate applications for the same job
    dup_res = await session.execute(
        select(Application).where(
            Application.job_id == job.id,
            Application.candidate_id == candidate.id,
        )
    )
    if dup_res.scalar_one_or_none():
        raise HTTPException(400, "You have already applied for this job")

    # 4. Create application
    app_obj = Application(
        job_id=job.id,
        candidate_id=candidate.id,
        stage="applied",
        company_id=job.company_id,  # ✅
    )
    session.add(app_obj)
    await session.commit()
    await session.refresh(app_obj)

    # Optional: Trigger auto-email (respects company's automation settings)
    from app.services.hiring_service import run_application_automations_async
    background_tasks.add_task(run_application_automations_async, session, app_obj.id)

    return {
        "success": True,
        "application_id": app_obj.id,
        "status_token": app_obj.status_token,
    }


@router.get("/status/{token}")
async def application_status(
    token: str,
    session: DbSession,
):
    result = await session.execute(
        select(Application)
        .where(Application.status_token == token)
        .options(
            selectinload(Application.job),
            selectinload(Application.interviews),
            selectinload(Application.offers),
        )
    )
    app_obj = result.scalar_one_or_none()
    if not app_obj:
        raise HTTPException(404, "Application not found")
    await _require_hiring_service(session, app_obj.company_id)

    return {
        "stage": app_obj.stage,
        "applied_at": app_obj.applied_at,
        "job": {"title": app_obj.job.title, "slug": app_obj.job.slug},
        "interviews": [
            {
                "round": iv.round_name,
                "scheduled_at": iv.scheduled_at,
                "status": iv.status,
            }
            for iv in app_obj.interviews
        ],
        "offer": (
            {
                "status": app_obj.offers[0].status,
                "ctc": float(app_obj.offers[0].ctc),
                "start_date": app_obj.offers[0].start_date,
            }
            if app_obj.offers
            else None
        ),
    }


@router.post("/offers/{token}/accept")
async def accept_offer(
    token: str,
    session: DbSession,
):
    # Find the offer via the application's status token
    app_res = await session.execute(
        select(Application)
        .where(Application.status_token == token)
        .with_for_update()
        .options(selectinload(Application.offers))
    )
    app_obj = app_res.scalar_one_or_none()
    if not app_obj or not app_obj.offers:
        raise HTTPException(404, "Offer not found")
    await _require_hiring_service(session, app_obj.company_id)
    if app_obj.stage == "hired":
        raise HTTPException(409, "Application has already been hired")

    offer = app_obj.offers[0]
    offer.status = "accepted"
    app_obj.stage = "offer"
    await session.commit()
    return {"success": True, "message": "Offer accepted"}


@router.post("/offers/{token}/decline")
async def decline_offer(
    token: str,
    session: DbSession,
):
    app_res = await session.execute(
        select(Application)
        .where(Application.status_token == token)
        .with_for_update()
        .options(selectinload(Application.offers))
    )
    app_obj = app_res.scalar_one_or_none()
    if not app_obj or not app_obj.offers:
        raise HTTPException(404, "Offer not found")
    await _require_hiring_service(session, app_obj.company_id)
    if app_obj.stage == "hired":
        raise HTTPException(409, "Application has already been hired")

    offer = app_obj.offers[0]
    offer.status = "declined"
    app_obj.stage = "rejected"
    await session.commit()
    return {"success": True, "message": "Offer declined"}