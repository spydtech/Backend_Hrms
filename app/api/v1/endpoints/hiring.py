# # app/api/v1/endpoints/hiring.py
# import json
# from datetime import datetime

# from fastapi import APIRouter, Query, status
# from fastapi.responses import Response
# from sqlalchemy import func, or_, select
# from sqlalchemy.orm import selectinload

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.hiring import (
#     Application, Candidate, Interview, JobOpening, Offer, Onboarding,
# )
# from app.models.notification import NotificationType
# from app.models.user import User, UserRole
# from app.schemas.hiring import (
#     ApplicationCreateInternal, ApplicationRead, ApplicationStageUpdate,
#     HiringStats, InterviewCreate, InterviewFeedback, InterviewRead,
#     JobCreate, JobRead, JobUpdate, OfferCreate, OfferRead,
#     OnboardingRead, OnboardingUpdate,
# )
# from app.services.hiring_service import build_applications_excel, convert_to_employee
# from app.services.notification_service import notify_user

# router = APIRouter(prefix="/hiring", tags=["hiring"])
# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin, UserRole.manager)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# # ---------- Serializers ----------
# def _job_read(j: JobOpening) -> dict:
#     return {
#         "id": j.id, "slug": j.slug, "title": j.title,
#         "department": j.department, "location": j.location,
#         "employment_type": j.employment_type, "openings": j.openings,
#         "salary_min": j.salary_min, "salary_max": j.salary_max,
#         "description": j.description, "requirements": j.requirements,
#         "status": j.status, "application_count": len(j.applications or []),
#         "created_at": j.created_at,
#     }


# def _candidate_read(c: Candidate) -> dict:
#     return {
#         "id": c.id, "name": c.name, "email": c.email, "phone": c.phone,
#         "resume_url": c.resume_url, "portfolio_url": c.portfolio_url,
#         "linkedin_url": c.linkedin_url, "current_ctc": c.current_ctc,
#         "expected_ctc": c.expected_ctc, "notice_period_days": c.notice_period_days,
#         "source": c.source, "created_at": c.created_at,
#     }


# def _app_read(a: Application) -> dict:
#     return {
#         "id": a.id, "job_id": a.job_id, "job_title": a.job.title,
#         "candidate": _candidate_read(a.candidate),
#         "stage": a.stage, "status_token": a.status_token,
#         "recruiter_id": a.recruiter_id,
#         "recruiter_name": a.recruiter.name if a.recruiter else None,
#         "rejected_reason": a.rejected_reason,
#         "applied_at": a.applied_at,
#         "interview_count": len(a.interviews or []),
#         "offer_status": a.offers[0].status if a.offers else None,
#     }


# def _interview_read(i: Interview) -> dict:
#     return {
#         "id": i.id, "application_id": i.application_id, "round_no": i.round_no,
#         "round_name": i.round_name,
#         "interviewer_id": i.interviewer_id,
#         "interviewer_name": i.interviewer.name if i.interviewer else None,
#         "scheduled_at": i.scheduled_at, "duration_minutes": i.duration_minutes,
#         "mode": i.mode, "meeting_link": i.meeting_link, "notes": i.notes,
#         "score": i.score, "feedback": i.feedback, "status": i.status,
#         "created_at": i.created_at,
#     }


# def _offer_read(o: Offer) -> dict:
#     return {
#         "id": o.id, "application_id": o.application_id,
#         "ctc": o.ctc, "joining_bonus": o.joining_bonus,
#         "designation": o.designation, "reporting_to_id": o.reporting_to_id,
#         "start_date": o.start_date, "valid_until": o.valid_until,
#         "offer_letter_url": o.offer_letter_url, "status": o.status,
#         "sent_at": o.sent_at, "responded_at": o.responded_at,
#         "notes": o.notes, "created_at": o.created_at,
#     }


# # ---------- Jobs ----------
# @router.get("/jobs", response_model=list[JobRead])
# async def list_jobs(
#     session: DbSession, current_user: CurrentUser,
#     status_filter: str | None = Query(None, alias="status"),
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can view job openings")
#     stmt = (
#         select(JobOpening)
#         .options(selectinload(JobOpening.applications))
#         .order_by(JobOpening.created_at.desc())
#     )
#     if status_filter:
#         stmt = stmt.where(JobOpening.status == status_filter)
#     rows = (await session.execute(stmt)).scalars().all()
#     return [_job_read(j) for j in rows]


# @router.post("/jobs", response_model=JobRead, status_code=status.HTTP_201_CREATED)
# async def create_job(payload: JobCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create jobs")
#     job = JobOpening(
#         title=payload.title.strip(),
#         department=payload.department,
#         location=payload.location,
#         employment_type=payload.employment_type,
#         openings=payload.openings,
#         salary_min=payload.salary_min,
#         salary_max=payload.salary_max,
#         description=payload.description,
#         requirements=payload.requirements,
#         status=payload.status,
#         created_by_id=current_user.id,
#     )
#     session.add(job)
#     await session.commit()
#     # ← CHANGED: eager-load applications so _job_read() doesn't lazy-load in async
#     await session.refresh(job, ["applications"])
#     return _job_read(job)


# @router.get("/jobs/{job_id}", response_model=JobRead)
# async def get_job(job_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     job = await session.get(
#         JobOpening, job_id, options=[selectinload(JobOpening.applications)]
#     )
#     if not job:
#         raise NotFoundError("Job not found")
#     return _job_read(job)


# @router.patch("/jobs/{job_id}", response_model=JobRead)
# async def update_job(job_id: int, payload: JobUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     job = await session.get(JobOpening, job_id)
#     if not job:
#         raise NotFoundError("Job not found")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(job, k, v)
#     await session.commit()
#     # ← CHANGED: same eager-load fix
#     await session.refresh(job, ["applications"])
#     return _job_read(job)


# @router.delete("/jobs/{job_id}")
# async def delete_job(job_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     job = await session.get(JobOpening, job_id)
#     if not job:
#         raise NotFoundError("Job not found")
#     await session.delete(job)
#     await session.commit()
#     return {"success": True}


# # ---------- Applications ----------
# @router.get("/applications", response_model=list[ApplicationRead])
# async def list_applications(
#     session: DbSession, current_user: CurrentUser,
#     job_id: int | None = None, stage: str | None = None, search: str | None = None,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     stmt = (
#         select(Application)
#         .options(
#             selectinload(Application.candidate),
#             selectinload(Application.job),
#             selectinload(Application.interviews),
#             selectinload(Application.offers),
#             selectinload(Application.recruiter),
#         )
#         .order_by(Application.applied_at.desc())
#     )
#     if job_id:
#         stmt = stmt.where(Application.job_id == job_id)
#     if stage:
#         stmt = stmt.where(Application.stage == stage)
#     if search:
#         q = f"%{search.strip()}%"
#         stmt = stmt.join(Candidate).where(
#             or_(Candidate.name.like(q), Candidate.email.like(q))
#         )
#     rows = (await session.execute(stmt)).scalars().all()
#     return [_app_read(a) for a in rows]


# @router.post("/applications", response_model=ApplicationRead, status_code=201)
# async def create_application(
#     payload: ApplicationCreateInternal, session: DbSession, current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     job = await session.get(JobOpening, payload.job_id)
#     if not job:
#         raise NotFoundError("Job not found")

#     email = payload.candidate.email.lower().strip()
#     cand = (
#         await session.execute(select(Candidate).where(Candidate.email == email))
#     ).scalar_one_or_none()
#     if not cand:
#         cand = Candidate(
#             name=payload.candidate.name.strip(), email=email,
#             phone=payload.candidate.phone,
#             portfolio_url=payload.candidate.portfolio_url,
#             linkedin_url=payload.candidate.linkedin_url,
#             current_ctc=payload.candidate.current_ctc,
#             expected_ctc=payload.candidate.expected_ctc,
#             notice_period_days=payload.candidate.notice_period_days,
#             source=payload.candidate.source or "manual",
#         )
#         session.add(cand)
#         await session.flush()

#     app = Application(
#         job_id=job.id, candidate_id=cand.id, stage="applied",
#         recruiter_id=payload.recruiter_id,
#     )
#     session.add(app)
#     await session.commit()
#     await session.refresh(app, ["candidate", "job", "interviews", "offers", "recruiter"])
#     return _app_read(app)


# @router.patch("/applications/{app_id}/stage", response_model=ApplicationRead)
# async def update_stage(
#     app_id: int, payload: ApplicationStageUpdate,
#     session: DbSession, current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     app = await session.get(
#         Application, app_id,
#         options=[
#             selectinload(Application.candidate),
#             selectinload(Application.job),
#             selectinload(Application.interviews),
#             selectinload(Application.offers),
#             selectinload(Application.recruiter),
#         ],
#     )
#     if not app:
#         raise NotFoundError("Application not found")

#     valid = {
#         "applied": {"screening", "rejected"},
#         "screening": {"interview", "rejected"},
#         "interview": {"offer", "rejected"},
#         "offer": {"hired", "rejected"},
#         "rejected": {"applied"},
#         "hired": set(),
#     }
#     if payload.stage not in valid.get(app.stage, set()):
#         raise ConflictError(f"Cannot move from {app.stage} to {payload.stage}")

#     app.stage = payload.stage
#     if payload.rejected_reason:
#         app.rejected_reason = payload.rejected_reason
#     if payload.recruiter_id is not None:
#         app.recruiter_id = payload.recruiter_id

#     await session.commit()
#     await session.refresh(app, ["candidate", "job", "interviews", "offers", "recruiter"])
#     return _app_read(app)


# # ---------- Interviews ----------
# @router.get("/applications/{app_id}/interviews", response_model=list[InterviewRead])
# async def list_interviews(app_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     rows = (
#         await session.execute(
#             select(Interview).where(Interview.application_id == app_id).order_by(Interview.round_no)
#         )
#     ).scalars().all()
#     return [_interview_read(i) for i in rows]


# @router.post("/applications/{app_id}/interviews", response_model=InterviewRead, status_code=201)
# async def schedule_interview(
#     app_id: int, payload: InterviewCreate,
#     session: DbSession, current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     app = await session.get(
#         Application, app_id,
#         options=[
#             selectinload(Application.interviews),
#             selectinload(Application.job),
#             selectinload(Application.candidate),
#         ],
#     )
#     if not app:
#         raise NotFoundError("Application not found")

#     next_round = len(app.interviews or []) + 1
#     interview = Interview(
#         application_id=app_id, round_no=next_round,
#         round_name=payload.round_name.strip(),
#         interviewer_id=payload.interviewer_id,
#         scheduled_at=payload.scheduled_at,
#         duration_minutes=payload.duration_minutes,
#         mode=payload.mode, meeting_link=payload.meeting_link,
#         notes=payload.notes, status="scheduled",
#     )
#     session.add(interview)

#     if app.stage == "screening":
#         app.stage = "interview"

#     if payload.interviewer_id:
#         await notify_user(
#             session, user_id=payload.interviewer_id,
#             type_=NotificationType.system,
#             title=f"Interview scheduled: {app.job.title}",
#             body=f"{payload.round_name} with {app.candidate.name} · {payload.scheduled_at:%d %b %Y %H:%M}",
#             link="/hr", related_id=app_id, actor_id=current_user.id,
#         )

#     await session.commit()
#     await session.refresh(interview)
#     return _interview_read(interview)


# @router.post("/interviews/{interview_id}/feedback", response_model=InterviewRead)
# async def submit_feedback(
#     interview_id: int, payload: InterviewFeedback,
#     session: DbSession, current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     iv = await session.get(Interview, interview_id)
#     if not iv:
#         raise NotFoundError("Interview not found")
#     iv.score = payload.score
#     iv.feedback = payload.feedback
#     iv.status = payload.status
#     await session.commit()
#     await session.refresh(iv)
#     return _interview_read(iv)


# # ---------- Offers ----------
# @router.get("/applications/{app_id}/offers", response_model=list[OfferRead])
# async def list_offers(app_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     rows = (
#         await session.execute(
#             select(Offer).where(Offer.application_id == app_id).order_by(Offer.created_at.desc())
#         )
#     ).scalars().all()
#     return [_offer_read(o) for o in rows]


# @router.post("/applications/{app_id}/offers", response_model=OfferRead, status_code=201)
# async def create_offer(
#     app_id: int, payload: OfferCreate,
#     session: DbSession, current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     app = await session.get(Application, app_id)
#     if not app:
#         raise NotFoundError("Application not found")
#     offer = Offer(
#         application_id=app_id, ctc=payload.ctc,
#         joining_bonus=payload.joining_bonus,
#         designation=payload.designation,
#         reporting_to_id=payload.reporting_to_id,
#         start_date=payload.start_date, valid_until=payload.valid_until,
#         notes=payload.notes, status="draft",
#     )
#     session.add(offer)
#     if app.stage == "interview":
#         app.stage = "offer"
#     await session.commit()
#     await session.refresh(offer)
#     return _offer_read(offer)


# @router.post("/offers/{offer_id}/send", response_model=OfferRead)
# async def send_offer(offer_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     o = await session.get(Offer, offer_id)
#     if not o:
#         raise NotFoundError("Offer not found")
#     o.status = "sent"
#     o.sent_at = datetime.utcnow()
#     await session.commit()
#     await session.refresh(o)
#     return _offer_read(o)


# # ---------- Hire ----------
# @router.post("/applications/{app_id}/hire", response_model=ApplicationRead)
# async def hire(app_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     app = await session.get(
#         Application, app_id,
#         options=[
#             selectinload(Application.candidate),
#             selectinload(Application.job),
#             selectinload(Application.interviews),
#             selectinload(Application.offers),
#             selectinload(Application.recruiter),
#         ],
#     )
#     if not app:
#         raise NotFoundError("Application not found")
#     if app.stage not in ("offer", "interview"):
#         raise ConflictError("Only offers in offer/interview stage can be hired")

#     try:
#         await convert_to_employee(session, app)
#     except ValueError as e:
#         raise ConflictError(str(e))

#     app.stage = "hired"
#     await session.commit()
#     await session.refresh(app, ["candidate", "job", "interviews", "offers", "recruiter"])
#     return _app_read(app)


# # ---------- Onboarding ----------
# @router.get("/applications/{app_id}/onboarding", response_model=OnboardingRead)
# async def get_onboarding(app_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     ob = (
#         await session.execute(select(Onboarding).where(Onboarding.application_id == app_id))
#     ).scalar_one_or_none()
#     if not ob:
#         raise NotFoundError("Onboarding not started")
#     return {
#         "id": ob.id, "application_id": ob.application_id, "user_id": ob.user_id,
#         "tasks": json.loads(ob.checklist_json or "[]"), "status": ob.status,
#         "started_at": ob.started_at, "completed_at": ob.completed_at,
#     }


# @router.patch("/applications/{app_id}/onboarding", response_model=OnboardingRead)
# async def update_onboarding(
#     app_id: int, payload: OnboardingUpdate,
#     session: DbSession, current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     ob = (
#         await session.execute(select(Onboarding).where(Onboarding.application_id == app_id))
#     ).scalar_one_or_none()
#     if not ob:
#         raise NotFoundError("Onboarding not started")
#     ob.checklist_json = json.dumps([t.model_dump() for t in payload.tasks])
#     done = sum(1 for t in payload.tasks if t.done)
#     if done == len(payload.tasks):
#         ob.status = "completed"
#         ob.completed_at = datetime.utcnow()
#     elif done > 0:
#         ob.status = "in_progress"
#     await session.commit()
#     await session.refresh(ob)
#     return {
#         "id": ob.id, "application_id": ob.application_id, "user_id": ob.user_id,
#         "tasks": payload.tasks, "status": ob.status,
#         "started_at": ob.started_at, "completed_at": ob.completed_at,
#     }


# # ---------- Excel ----------
# @router.get("/jobs/{job_id}/applications/export.xlsx")
# async def export_applications(job_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     job = await session.get(JobOpening, job_id)
#     if not job:
#         raise NotFoundError("Job not found")
#     rows = (
#         await session.execute(
#             select(Application)
#             .where(Application.job_id == job_id)
#             .options(
#                 selectinload(Application.candidate),
#                 selectinload(Application.interviews),
#                 selectinload(Application.offers),
#             )
#             .order_by(Application.applied_at.desc())
#         )
#     ).scalars().all()

#     data = build_applications_excel(job, rows)
#     return Response(
#         content=data,
#         media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
#         headers={"Content-Disposition": f'attachment; filename="{job.slug}-applications.xlsx"'},
#     )


# # ---------- Stats ----------
# @router.get("/stats", response_model=HiringStats)
# async def stats(session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     open_jobs = await session.scalar(
#         select(func.count()).select_from(JobOpening).where(JobOpening.status == "open")
#     )
#     total_apps = await session.scalar(select(func.count()).select_from(Application))
#     rows = (
#         await session.execute(select(Application.stage, func.count()).group_by(Application.stage))
#     ).all()
#     by_stage = {s: int(c) for s, c in rows}
#     month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
#     hired_month = await session.scalar(
#         select(func.count()).select_from(Application)
#         .where(Application.stage == "hired", Application.updated_at >= month_start)
#     )
#     offers_pending = await session.scalar(
#         select(func.count()).select_from(Offer).where(Offer.status == "sent")
#     )
#     return {
#         "open_jobs": int(open_jobs or 0),
#         "total_applications": int(total_apps or 0),
#         "in_screening": by_stage.get("screening", 0),
#         "in_interview": by_stage.get("interview", 0),
#         "offers_pending": int(offers_pending or 0),
#         "hired_this_month": int(hired_month or 0),
#     }







# app/api/v1/endpoints/hiring.py
import json
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks, Query, status
from fastapi.responses import Response
from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.hiring import (
    Application, Candidate, Interview, JobOpening, Offer, Onboarding,
)
from app.models.notification import NotificationType
from app.models.user import User, UserRole
from app.schemas.hiring import (
    ApplicationCreateInternal, ApplicationRead, ApplicationStageUpdate,
    HiringStats, InterviewCreate, InterviewFeedback, InterviewRead,
    JobCreate, JobRead, JobUpdate, OfferCreate, OfferRead,
    OnboardingRead, OnboardingUpdate,
)
from app.services.automation_service import is_auto_enabled
from app.services.hiring_service import (
    autopost_job,
    build_applications_excel,
    convert_to_employee,
    run_interview_automations_async,
    run_offer_automations_async,
    send_application_email_now,
    send_interview_email_now,
    send_offer_email_now,
)
from app.services.notification_service import notify_user

router = APIRouter(prefix="/hiring", tags=["hiring"])
HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin, UserRole.manager)


def _is_hr(u) -> bool:
    return u.role in HR_ROLES


# ---------- Serializers ----------
def _job_read(j: JobOpening) -> dict:
    return {
        "id": j.id, "slug": j.slug, "title": j.title,
        "department": j.department, "location": j.location,
        "employment_type": j.employment_type, "openings": j.openings,
        "salary_min": j.salary_min, "salary_max": j.salary_max,
        "description": j.description, "requirements": j.requirements,
        "status": j.status, "application_count": len(j.applications or []),
        "created_at": j.created_at,
        "auto_posted_at": j.auto_posted_at,
        "auto_post_results": (
            json.loads(j.auto_post_results_json) if j.auto_post_results_json else None
        ),
    }


def _candidate_read(c: Candidate) -> dict:
    return {
        "id": c.id, "name": c.name, "email": c.email, "phone": c.phone,
        "resume_url": c.resume_url, "portfolio_url": c.portfolio_url,
        "linkedin_url": c.linkedin_url, "current_ctc": c.current_ctc,
        "expected_ctc": c.expected_ctc, "notice_period_days": c.notice_period_days,
        "source": c.source, "created_at": c.created_at,
    }


def _app_read(a: Application) -> dict:
    return {
        "id": a.id, "job_id": a.job_id, "job_title": a.job.title,
        "candidate": _candidate_read(a.candidate),
        "stage": a.stage, "status_token": a.status_token,
        "recruiter_id": a.recruiter_id,
        "recruiter_name": a.recruiter.name if a.recruiter else None,
        "rejected_reason": a.rejected_reason,
        "applied_at": a.applied_at,
        "interview_count": len(a.interviews or []),
        "offer_status": a.offers[0].status if a.offers else None,
        "auto_email_sent_at": a.auto_email_sent_at,
        "auto_call_status": a.auto_call_status,
        "auto_call_sid": a.auto_call_sid,
        "auto_call_error": a.auto_call_error,
    }


def _interview_read(i: Interview) -> dict:
    return {
        "id": i.id, "application_id": i.application_id, "round_no": i.round_no,
        "round_name": i.round_name,
        "interviewer_id": i.interviewer_id,
        "interviewer_name": i.interviewer.name if i.interviewer else None,
        "scheduled_at": i.scheduled_at, "duration_minutes": i.duration_minutes,
        "mode": i.mode, "meeting_link": i.meeting_link, "notes": i.notes,
        "score": i.score, "feedback": i.feedback, "status": i.status,
        "created_at": i.created_at,
    }


def _offer_read(o: Offer) -> dict:
    return {
        "id": o.id, "application_id": o.application_id,
        "ctc": o.ctc, "joining_bonus": o.joining_bonus,
        "designation": o.designation, "reporting_to_id": o.reporting_to_id,
        "start_date": o.start_date, "valid_until": o.valid_until,
        "offer_letter_url": o.offer_letter_url, "status": o.status,
        "sent_at": o.sent_at, "responded_at": o.responded_at,
        "notes": o.notes, "created_at": o.created_at,
    }


# ---------- Background dispatchers ----------
async def _dispatch_interview_automation(interview_id: int) -> None:
    from app.db.session import AsyncSessionLocal
    async with AsyncSessionLocal() as bg:
        try:
            await run_interview_automations_async(bg, interview_id)
        except Exception:
            import logging
            logging.getLogger(__name__).exception(
                "[automation] interview %s failed", interview_id
            )


async def _dispatch_offer_automation(offer_id: int) -> None:
    from app.db.session import AsyncSessionLocal
    async with AsyncSessionLocal() as bg:
        try:
            await run_offer_automations_async(bg, offer_id)
        except Exception:
            import logging
            logging.getLogger(__name__).exception(
                "[automation] offer %s failed", offer_id
            )


# ---------- Jobs ----------
@router.get("/jobs", response_model=list[JobRead])
async def list_jobs(
    session: DbSession, current_user: CurrentUser,
    status_filter: str | None = Query(None, alias="status"),
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view job openings")
    stmt = (
        select(JobOpening)
        .options(selectinload(JobOpening.applications))
        .order_by(JobOpening.created_at.desc())
    )
    if status_filter:
        stmt = stmt.where(JobOpening.status == status_filter)
    return [_job_read(j) for j in (await session.execute(stmt)).scalars().all()]


@router.post("/jobs", response_model=JobRead, status_code=status.HTTP_201_CREATED)
async def create_job(payload: JobCreate, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can create jobs")
    job = JobOpening(
        title=payload.title.strip(),
        department=payload.department, location=payload.location,
        employment_type=payload.employment_type, openings=payload.openings,
        salary_min=payload.salary_min, salary_max=payload.salary_max,
        description=payload.description, requirements=payload.requirements,
        status=payload.status, created_by_id=current_user.id,
    )
    session.add(job)
    await session.commit()
    await session.refresh(job, ["applications"])

    if payload.status == "open" and await is_auto_enabled(session):
        try:
            await autopost_job(session, job)
        except Exception:
            pass
    return _job_read(job)


@router.get("/jobs/{job_id}", response_model=JobRead)
async def get_job(job_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    job = await session.get(
        JobOpening, job_id, options=[selectinload(JobOpening.applications)]
    )
    if not job:
        raise NotFoundError("Job not found")
    return _job_read(job)


@router.patch("/jobs/{job_id}", response_model=JobRead)
async def update_job(job_id: int, payload: JobUpdate, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    job = await session.get(JobOpening, job_id)
    if not job:
        raise NotFoundError("Job not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(job, k, v)
    await session.commit()
    await session.refresh(job, ["applications"])
    return _job_read(job)


@router.delete("/jobs/{job_id}")
async def delete_job(job_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    job = await session.get(JobOpening, job_id)
    if not job:
        raise NotFoundError("Job not found")
    await session.delete(job)
    await session.commit()
    return {"success": True}


@router.post("/jobs/{job_id}/autopost", response_model=JobRead)
async def repost_job(job_id: int, session: DbSession, current_user: CurrentUser):
    """Manual repost — always runs, ignores the auto-mode toggle."""
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    job = await session.get(
        JobOpening, job_id, options=[selectinload(JobOpening.applications)]
    )
    if not job:
        raise NotFoundError("Job not found")
    try:
        await autopost_job(session, job)
    except Exception as exc:
        raise ConflictError(f"Auto-post failed: {exc}")
    return _job_read(job)


# ---------- Applications ----------
@router.get("/applications", response_model=list[ApplicationRead])
async def list_applications(
    session: DbSession, current_user: CurrentUser,
    job_id: int | None = None, stage: str | None = None, search: str | None = None,
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    stmt = (
        select(Application)
        .options(
            selectinload(Application.candidate), selectinload(Application.job),
            selectinload(Application.interviews), selectinload(Application.offers),
            selectinload(Application.recruiter),
        )
        .order_by(Application.applied_at.desc())
    )
    if job_id:
        stmt = stmt.where(Application.job_id == job_id)
    if stage:
        stmt = stmt.where(Application.stage == stage)
    if search:
        q = f"%{search.strip()}%"
        stmt = stmt.join(Candidate).where(
            or_(Candidate.name.like(q), Candidate.email.like(q))
        )
    return [_app_read(a) for a in (await session.execute(stmt)).scalars().all()]


@router.post("/applications", response_model=ApplicationRead, status_code=201)
async def create_application(
    payload: ApplicationCreateInternal, session: DbSession, current_user: CurrentUser,
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    job = await session.get(JobOpening, payload.job_id)
    if not job:
        raise NotFoundError("Job not found")

    email = payload.candidate.email.lower().strip()
    cand = (
        await session.execute(select(Candidate).where(Candidate.email == email))
    ).scalar_one_or_none()
    if not cand:
        cand = Candidate(
            name=payload.candidate.name.strip(), email=email,
            phone=payload.candidate.phone,
            portfolio_url=payload.candidate.portfolio_url,
            linkedin_url=payload.candidate.linkedin_url,
            current_ctc=payload.candidate.current_ctc,
            expected_ctc=payload.candidate.expected_ctc,
            notice_period_days=payload.candidate.notice_period_days,
            source=payload.candidate.source or "manual",
        )
        session.add(cand)
        await session.flush()

    app = Application(
        job_id=job.id, candidate_id=cand.id, stage="applied",
        recruiter_id=payload.recruiter_id,
    )
    session.add(app)
    await session.commit()
    await session.refresh(app, ["candidate", "job", "interviews", "offers", "recruiter"])
    return _app_read(app)


@router.patch("/applications/{app_id}/stage", response_model=ApplicationRead)
async def update_stage(
    app_id: int, payload: ApplicationStageUpdate,
    session: DbSession, current_user: CurrentUser,
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    app = await session.get(
        Application, app_id,
        options=[
            selectinload(Application.candidate), selectinload(Application.job),
            selectinload(Application.interviews), selectinload(Application.offers),
            selectinload(Application.recruiter),
        ],
    )
    if not app:
        raise NotFoundError("Application not found")
    valid = {
        "applied": {"screening", "rejected"},
        "screening": {"interview", "rejected"},
        "interview": {"offer", "rejected"},
        "offer": {"hired", "rejected"},
        "rejected": {"applied"},
        "hired": set(),
    }
    if payload.stage not in valid.get(app.stage, set()):
        raise ConflictError(f"Cannot move from {app.stage} to {payload.stage}")
    app.stage = payload.stage
    if payload.rejected_reason:
        app.rejected_reason = payload.rejected_reason
    if payload.recruiter_id is not None:
        app.recruiter_id = payload.recruiter_id
    await session.commit()
    await session.refresh(app, ["candidate", "job", "interviews", "offers", "recruiter"])
    return _app_read(app)


@router.post("/applications/{app_id}/send-ack-email")
async def manual_ack_email(app_id: int, session: DbSession, current_user: CurrentUser):
    """Manual send — ignores auto-mode toggle."""
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    result = await send_application_email_now(session, app_id)
    return {"sent": bool(result.get("sent")), "detail": result}


# ---------- Interviews ----------
@router.get("/applications/{app_id}/interviews", response_model=list[InterviewRead])
async def list_interviews(app_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    rows = (
        await session.execute(
            select(Interview).where(Interview.application_id == app_id).order_by(Interview.round_no)
        )
    ).scalars().all()
    return [_interview_read(i) for i in rows]


@router.post("/applications/{app_id}/interviews", response_model=InterviewRead, status_code=201)
async def schedule_interview(
    app_id: int, payload: InterviewCreate, session: DbSession,
    current_user: CurrentUser, background_tasks: BackgroundTasks,
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    app = await session.get(
        Application, app_id,
        options=[
            selectinload(Application.interviews), selectinload(Application.job),
            selectinload(Application.candidate),
        ],
    )
    if not app:
        raise NotFoundError("Application not found")

    next_round = len(app.interviews or []) + 1
    interview = Interview(
        application_id=app_id, round_no=next_round,
        round_name=payload.round_name.strip(),
        interviewer_id=payload.interviewer_id,
        scheduled_at=payload.scheduled_at,
        duration_minutes=payload.duration_minutes,
        mode=payload.mode, meeting_link=payload.meeting_link,
        notes=payload.notes, status="scheduled",
    )
    session.add(interview)
    if app.stage == "screening":
        app.stage = "interview"
    if payload.interviewer_id:
        await notify_user(
            session, user_id=payload.interviewer_id, type_=NotificationType.system,
            title=f"Interview scheduled: {app.job.title}",
            body=f"{payload.round_name} with {app.candidate.name} · "
                 f"{payload.scheduled_at:%d %b %Y %H:%M}",
            link="/hr", related_id=app_id, actor_id=current_user.id,
        )
    await session.commit()
    await session.refresh(interview)
    background_tasks.add_task(_dispatch_interview_automation, interview.id)
    return _interview_read(interview)


@router.post("/interviews/{interview_id}/feedback", response_model=InterviewRead)
async def submit_feedback(
    interview_id: int, payload: InterviewFeedback,
    session: DbSession, current_user: CurrentUser,
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    iv = await session.get(Interview, interview_id)
    if not iv:
        raise NotFoundError("Interview not found")
    iv.score = payload.score
    iv.feedback = payload.feedback
    iv.status = payload.status
    await session.commit()
    await session.refresh(iv)
    return _interview_read(iv)


@router.post("/interviews/{interview_id}/send-email")
async def manual_interview_email(interview_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    result = await send_interview_email_now(session, interview_id)
    return {"sent": bool(result.get("sent")), "detail": result}


# ---------- Offers ----------
@router.get("/applications/{app_id}/offers", response_model=list[OfferRead])
async def list_offers(app_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    rows = (
        await session.execute(
            select(Offer).where(Offer.application_id == app_id).order_by(Offer.created_at.desc())
        )
    ).scalars().all()
    return [_offer_read(o) for o in rows]


@router.post("/applications/{app_id}/offers", response_model=OfferRead, status_code=201)
async def create_offer(
    app_id: int, payload: OfferCreate, session: DbSession, current_user: CurrentUser,
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    app = await session.get(Application, app_id)
    if not app:
        raise NotFoundError("Application not found")
    offer = Offer(
        application_id=app_id, ctc=payload.ctc,
        joining_bonus=payload.joining_bonus, designation=payload.designation,
        reporting_to_id=payload.reporting_to_id,
        start_date=payload.start_date, valid_until=payload.valid_until,
        notes=payload.notes, status="draft",
    )
    session.add(offer)
    if app.stage == "interview":
        app.stage = "offer"
    await session.commit()
    await session.refresh(offer)
    return _offer_read(offer)


@router.post("/offers/{offer_id}/send", response_model=OfferRead)
async def send_offer(
    offer_id: int, session: DbSession, current_user: CurrentUser,
    background_tasks: BackgroundTasks,
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    o = await session.get(Offer, offer_id)
    if not o:
        raise NotFoundError("Offer not found")
    o.status = "sent"
    o.sent_at = datetime.utcnow()
    await session.commit()
    await session.refresh(o)
    background_tasks.add_task(_dispatch_offer_automation, o.id)
    return _offer_read(o)


@router.post("/offers/{offer_id}/send-email")
async def manual_offer_email(offer_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    result = await send_offer_email_now(session, offer_id)
    return {"sent": bool(result.get("sent")), "detail": result}


# ---------- Hire ----------
@router.post("/applications/{app_id}/hire", response_model=ApplicationRead)
async def hire(app_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    app = await session.get(
        Application, app_id,
        options=[
            selectinload(Application.candidate), selectinload(Application.job),
            selectinload(Application.interviews), selectinload(Application.offers),
            selectinload(Application.recruiter),
        ],
    )
    if not app:
        raise NotFoundError("Application not found")
    if app.stage not in ("offer", "interview"):
        raise ConflictError("Only offers in offer/interview stage can be hired")
    try:
        await convert_to_employee(session, app)
    except ValueError as e:
        raise ConflictError(str(e))
    app.stage = "hired"
    await session.commit()
    await session.refresh(app, ["candidate", "job", "interviews", "offers", "recruiter"])
    return _app_read(app)


# ---------- Onboarding ----------
@router.get("/applications/{app_id}/onboarding", response_model=OnboardingRead)
async def get_onboarding(app_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    ob = (
        await session.execute(select(Onboarding).where(Onboarding.application_id == app_id))
    ).scalar_one_or_none()
    if not ob:
        raise NotFoundError("Onboarding not started")
    return {
        "id": ob.id, "application_id": ob.application_id, "user_id": ob.user_id,
        "tasks": json.loads(ob.checklist_json or "[]"), "status": ob.status,
        "started_at": ob.started_at, "completed_at": ob.completed_at,
    }


@router.patch("/applications/{app_id}/onboarding", response_model=OnboardingRead)
async def update_onboarding(
    app_id: int, payload: OnboardingUpdate, session: DbSession, current_user: CurrentUser,
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    ob = (
        await session.execute(select(Onboarding).where(Onboarding.application_id == app_id))
    ).scalar_one_or_none()
    if not ob:
        raise NotFoundError("Onboarding not started")
    ob.checklist_json = json.dumps([t.model_dump() for t in payload.tasks])
    done = sum(1 for t in payload.tasks if t.done)
    if done == len(payload.tasks):
        ob.status = "completed"
        ob.completed_at = datetime.utcnow()
    elif done > 0:
        ob.status = "in_progress"
    await session.commit()
    await session.refresh(ob)
    return {
        "id": ob.id, "application_id": ob.application_id, "user_id": ob.user_id,
        "tasks": payload.tasks, "status": ob.status,
        "started_at": ob.started_at, "completed_at": ob.completed_at,
    }


# ---------- Excel ----------
@router.get("/jobs/{job_id}/applications/export.xlsx")
async def export_applications(job_id: int, session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    job = await session.get(JobOpening, job_id)
    if not job:
        raise NotFoundError("Job not found")
    rows = (
        await session.execute(
            select(Application).where(Application.job_id == job_id)
            .options(
                selectinload(Application.candidate),
                selectinload(Application.interviews),
                selectinload(Application.offers),
            )
            .order_by(Application.applied_at.desc())
        )
    ).scalars().all()
    data = build_applications_excel(job, rows)
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{job.slug}-applications.xlsx"'},
    )


# ---------- Stats ----------
@router.get("/stats", response_model=HiringStats)
async def stats(session: DbSession, current_user: CurrentUser):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    open_jobs = await session.scalar(
        select(func.count()).select_from(JobOpening).where(JobOpening.status == "open")
    )
    total_apps = await session.scalar(select(func.count()).select_from(Application))
    rows = (await session.execute(
        select(Application.stage, func.count()).group_by(Application.stage)
    )).all()
    by_stage = {s: int(c) for s, c in rows}
    month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    hired_month = await session.scalar(
        select(func.count()).select_from(Application)
        .where(Application.stage == "hired", Application.updated_at >= month_start)
    )
    offers_pending = await session.scalar(
        select(func.count()).select_from(Offer).where(Offer.status == "sent")
    )
    return {
        "open_jobs": int(open_jobs or 0),
        "total_applications": int(total_apps or 0),
        "in_screening": by_stage.get("screening", 0),
        "in_interview": by_stage.get("interview", 0),
        "offers_pending": int(offers_pending or 0),
        "hired_this_month": int(hired_month or 0),
    }