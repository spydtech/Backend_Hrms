# # app/services/hiring_service.py
# import io
# import json
# from datetime import datetime

# from openpyxl import Workbook
# from openpyxl.styles import Alignment, Font, PatternFill
# from sqlalchemy import select

# from app.core.security import hash_password
# from app.models.hiring import Application, Interview, Onboarding
# from app.models.notification import NotificationType
# from app.models.user import User, UserRole
# from app.services.notification_service import notify_role, notify_user

# PASSWORD_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789"


# def _gen_password(n: int = 10) -> str:
#     import secrets
#     return "".join(secrets.choice(PASSWORD_ALPHABET) for _ in range(n)) + "@1Aa"


# DEFAULT_ONBOARDING_TASKS = [
#     {"key": "documents", "label": "Collect documents (Aadhar, PAN, education)", "done": False},
#     {"key": "bank", "label": "Collect bank account details", "done": False},
#     {"key": "offer_signed", "label": "Receive signed offer letter", "done": False},
#     {"key": "laptop", "label": "Assign laptop / assets", "done": False},
#     {"key": "email", "label": "Create official email account", "done": False},
#     {"key": "intro", "label": "Intro session with team", "done": False},
#     {"key": "policy", "label": "Share HR policies handbook", "done": False},
#     {"key": "payroll", "label": "Enroll in payroll", "done": False},
# ]


# def build_applications_excel(job, applications: list[Application]) -> bytes:
#     wb = Workbook()
#     ws = wb.active
#     ws.title = "Applications"

#     header_fill = PatternFill(start_color="2A546D", end_color="2A546D", fill_type="solid")
#     header_font = Font(bold=True, color="FFFFFF")

#     ws.append([
#         "Ticket No", "Job Title", "Candidate", "Email", "Phone",
#         "Stage", "Current CTC", "Expected CTC", "Notice (days)",
#         "Applied At", "Interviews", "Offer Status", "Rejected Reason",
#     ])
#     for cell in ws[1]:
#         cell.fill = header_fill
#         cell.font = header_font
#         cell.alignment = Alignment(horizontal="center", vertical="center")

#     for i, a in enumerate(applications, start=1):
#         offer_status = a.offers[0].status if a.offers else ""
#         ws.append([
#             f"APP-{a.id:04d}",
#             job.title,
#             a.candidate.name,
#             a.candidate.email,
#             a.candidate.phone or "",
#             a.stage,
#             float(a.candidate.current_ctc) if a.candidate.current_ctc else "",
#             float(a.candidate.expected_ctc) if a.candidate.expected_ctc else "",
#             a.candidate.notice_period_days or "",
#             a.applied_at.strftime("%Y-%m-%d %H:%M"),
#             len(a.interviews),
#             offer_status,
#             a.rejected_reason or "",
#         ])

#     for col, width in zip("ABCDEFGHIJKLM", [10, 25, 22, 28, 16, 14, 14, 14, 14, 18, 12, 14, 30]):
#         ws.column_dimensions[col].width = width

#     ws.freeze_panes = "A2"
#     buf = io.BytesIO()
#     wb.save(buf)
#     return buf.getvalue()


# async def convert_to_employee(session, application: Application) -> User:
#     """Turn an accepted offer into a User (role=employee) + onboarding record."""
#     cand = application.candidate
#     job = application.job
#     offer = application.offers[0] if application.offers else None

#     existing = (
#         await session.execute(select(User).where(User.email == cand.email.lower().strip()))
#     ).scalar_one_or_none()
#     if existing:
#         raise ValueError("A user with this email already exists")

#     password = _gen_password()
#     user = User(
#         name=cand.name,
#         email=cand.email.lower().strip(),
#         hashed_password=hash_password(password),
#         role=UserRole.employee,
#         date_of_joining=offer.start_date if offer else None,
#         contact_no=cand.phone,
#         designation=offer.designation if offer else job.title,
#         is_active=True,
#     )
#     session.add(user)
#     await session.flush()

#     # Auto employee_id
#     if not user.employee_id:
#         user.employee_id = f"EMP-SDT{user.id:05d}"
#         await session.flush()

#     # Onboarding record
#     onboarding = Onboarding(
#         application_id=application.id,
#         user_id=user.id,
#         checklist_json=json.dumps(DEFAULT_ONBOARDING_TASKS),
#         status="pending",
#         started_at=datetime.utcnow(),
#     )
#     session.add(onboarding)

#     # Notifications
#     await notify_user(
#         session,
#         user_id=user.id,
#         type_=NotificationType.system,
#         title="Welcome to the team!",
#         body=f"Your account is ready. Email: {user.email} · Password: {password}",
#         link="/employee",
#         related_id=user.id,
#     )
#     await notify_role(
#         session,
#         roles=[UserRole.super_admin, UserRole.hr_admin],
#         type_=NotificationType.system,
#         title=f"New hire: {user.name}",
#         body=f"{job.title} · {user.employee_id}",
#         link="/hr",
#         related_id=user.id,
#     )

#     return user



# # app/services/hiring_service.py
# import io
# import json
# from datetime import datetime

# from openpyxl import Workbook
# from openpyxl.styles import Alignment, Font, PatternFill
# from sqlalchemy import select
# from sqlalchemy.orm import selectinload

# from app.core.security import hash_password
# from app.models.hiring import Application, Interview, Onboarding, Offer
# from app.models.notification import NotificationType
# from app.models.user import User, UserRole
# from app.services.ai_post_generator import generate_social_posts
# from app.services.automation_service import is_auto_enabled
# from app.services.google_mailer import (
#     send_application_received,
#     send_interview_scheduled,
#     send_offer,
# )
# from app.services.notification_service import notify_role, notify_user
# from app.services.social_publisher import publish_posts

# PASSWORD_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789"

# DEFAULT_ONBOARDING_TASKS = [
#     {"key": "documents", "label": "Collect documents (Aadhar, PAN, education)", "done": False},
#     {"key": "bank", "label": "Collect bank account details", "done": False},
#     {"key": "offer_signed", "label": "Receive signed offer letter", "done": False},
#     {"key": "laptop", "label": "Assign laptop / assets", "done": False},
#     {"key": "email", "label": "Create official email account", "done": False},
#     {"key": "intro", "label": "Intro session with team", "done": False},
#     {"key": "policy", "label": "Share HR policies handbook", "done": False},
#     {"key": "payroll", "label": "Enroll in payroll", "done": False},
# ]


# def _gen_password(n: int = 10) -> str:
#     import secrets
#     return "".join(secrets.choice(PASSWORD_ALPHABET) for _ in range(n)) + "@1Aa"


# def build_applications_excel(job, applications: list[Application]) -> bytes:
#     wb = Workbook()
#     ws = wb.active
#     ws.title = "Applications"

#     header_fill = PatternFill(start_color="2A546D", end_color="2A546D", fill_type="solid")
#     header_font = Font(bold=True, color="FFFFFF")

#     ws.append([
#         "App ID", "Job Title", "Candidate", "Email", "Phone", "Stage",
#         "Current CTC", "Expected CTC", "Notice (days)", "Applied At",
#         "Interviews", "Offer Status", "Rejected Reason",
#     ])
#     for cell in ws[1]:
#         cell.fill = header_fill
#         cell.font = header_font
#         cell.alignment = Alignment(horizontal="center", vertical="center")

#     for a in applications:
#         offer_status = a.offers[0].status if a.offers else ""
#         ws.append([
#             f"APP-{a.id:04d}", job.title, a.candidate.name, a.candidate.email,
#             a.candidate.phone or "", a.stage,
#             float(a.candidate.current_ctc) if a.candidate.current_ctc else "",
#             float(a.candidate.expected_ctc) if a.candidate.expected_ctc else "",
#             a.candidate.notice_period_days or "",
#             a.applied_at.strftime("%Y-%m-%d %H:%M"),
#             len(a.interviews), offer_status, a.rejected_reason or "",
#         ])

#     for col, w in zip("ABCDEFGHIJKLM", [10, 25, 22, 28, 16, 14, 14, 14, 14, 18, 12, 14, 30]):
#         ws.column_dimensions[col].width = w

#     ws.freeze_panes = "A2"
#     buf = io.BytesIO()
#     wb.save(buf)
#     return buf.getvalue()


# async def convert_to_employee(session, application: Application) -> User:
#     cand = application.candidate
#     job = application.job
#     offer = application.offers[0] if application.offers else None

#     existing = (
#         await session.execute(select(User).where(User.email == cand.email.lower().strip()))
#     ).scalar_one_or_none()
#     if existing:
#         raise ValueError("A user with this email already exists")

#     password = _gen_password()
#     user = User(
#         name=cand.name,
#         email=cand.email.lower().strip(),
#         hashed_password=hash_password(password),
#         role=UserRole.employee,
#         date_of_joining=offer.start_date if offer else None,
#         contact_no=cand.phone,
#         designation=offer.designation if offer else job.title,
#         is_active=True,
#     )
#     session.add(user)
#     await session.flush()

#     if not user.employee_id:
#         user.employee_id = f"EMP-SDT{user.id:05d}"
#         await session.flush()

#     onboarding = Onboarding(
#         application_id=application.id,
#         user_id=user.id,
#         checklist_json=json.dumps(DEFAULT_ONBOARDING_TASKS),
#         status="pending",
#         started_at=datetime.utcnow(),
#     )
#     session.add(onboarding)

#     await notify_user(
#         session, user_id=user.id, type_=NotificationType.system,
#         title="Welcome to the team!",
#         body=f"Your account is ready. Email: {user.email} · Password: {password}",
#         link="/employee", related_id=user.id,
#     )
#     await notify_role(
#         session, roles=[UserRole.super_admin, UserRole.hr_admin],
#         type_=NotificationType.system, title=f"New hire: {user.name}",
#         body=f"{job.title} · {user.employee_id}", link="/hr", related_id=user.id,
#     )
#     return user


# # ---------------------------------------------------------------------------
# # Social auto-post
# # ---------------------------------------------------------------------------
# async def autopost_job(session, job) -> dict:
#     """Generate posts via AI, publish, store results on the job row."""
#     posts = await generate_social_posts(job)
#     results = await publish_posts(posts)
#     job.auto_posted_at = datetime.utcnow()
#     job.auto_post_results_json = json.dumps(
#         {"posts": posts, "results": results}, ensure_ascii=False
#     )
#     await session.commit()
#     return {"posts": posts, "results": results}


# # ---------------------------------------------------------------------------
# # Gated auto orchestrators (BackgroundTasks — respect is_auto_enabled)
# # ---------------------------------------------------------------------------
# async def run_application_automations_async(session, application_id: int) -> None:
#     if not await is_auto_enabled(session):
#         import logging
#         logging.getLogger(__name__).info(
#             "[automation] paused — skipping application %s", application_id
#         )
#         return
#     res = await session.execute(
#         select(Application).where(Application.id == application_id)
#         .options(selectinload(Application.candidate), selectinload(Application.job))
#     )
#     app_obj = res.scalar_one_or_none()
#     if not app_obj:
#         return
#     # ✅ FIXED: signature is send_application_received(candidate, job)
#     email_res = await send_application_received(app_obj.candidate, app_obj.job)
#     if email_res.get("sent"):
#         app_obj.auto_email_sent_at = datetime.utcnow()
#         await session.commit()


# async def run_interview_automations_async(session, interview_id: int) -> None:
#     if not await is_auto_enabled(session):
#         import logging
#         logging.getLogger(__name__).info(
#             "[automation] paused — skipping interview %s", interview_id
#         )
#         return
#     res = await session.execute(
#         select(Interview).where(Interview.id == interview_id).options(
#             selectinload(Interview.application).selectinload(Application.candidate),
#             selectinload(Interview.application).selectinload(Application.job),
#             selectinload(Interview.interviewer),
#         )
#     )
#     iv = res.scalar_one_or_none()
#     if not iv or not iv.application:
#         return
#     await send_interview_scheduled(
#         iv.application.candidate, iv.application.job, iv,
#         iv.interviewer.name if iv.interviewer else None,
#     )


# async def run_offer_automations_async(session, offer_id: int) -> None:
#     if not await is_auto_enabled(session):
#         import logging
#         logging.getLogger(__name__).info(
#             "[automation] paused — skipping offer %s", offer_id
#         )
#         return
#     res = await session.execute(
#         select(Offer).where(Offer.id == offer_id).options(
#             selectinload(Offer.application).selectinload(Application.candidate),
#             selectinload(Offer.application).selectinload(Application.job),
#         )
#     )
#     o = res.scalar_one_or_none()
#     if not o or not o.application:
#         return
#     await send_offer(o.application.candidate, o.application.job, o)


# # ---------------------------------------------------------------------------
# # Manual senders (bypass is_auto_enabled — always run)
# # ---------------------------------------------------------------------------
# async def send_application_email_now(session, application_id: int) -> dict:
#     res = await session.execute(
#         select(Application).where(Application.id == application_id)
#         .options(selectinload(Application.candidate), selectinload(Application.job))
#     )
#     app_obj = res.scalar_one_or_none()
#     if not app_obj:
#         return {"sent": False, "reason": "application not found"}

#     # ✅ FIXED: signature is send_application_received(candidate, job)
#     result = await send_application_received(app_obj.candidate, app_obj.job)
#     if result.get("sent"):
#         app_obj.auto_email_sent_at = datetime.utcnow()
#         await session.commit()
#     return result


# async def send_interview_email_now(session, interview_id: int) -> dict:
#     res = await session.execute(
#         select(Interview).where(Interview.id == interview_id).options(
#             selectinload(Interview.application).selectinload(Application.candidate),
#             selectinload(Interview.application).selectinload(Application.job),
#             selectinload(Interview.interviewer),
#         )
#     )
#     iv = res.scalar_one_or_none()
#     if not iv or not iv.application:
#         return {"sent": False, "reason": "interview not found"}
#     return await send_interview_scheduled(
#         iv.application.candidate, iv.application.job, iv,
#         iv.interviewer.name if iv.interviewer else None,
#     )


# async def send_offer_email_now(session, offer_id: int) -> dict:
#     res = await session.execute(
#         select(Offer).where(Offer.id == offer_id).options(
#             selectinload(Offer.application).selectinload(Application.candidate),
#             selectinload(Offer.application).selectinload(Application.job),
#         )
#     )
#     o = res.scalar_one_or_none()
#     if not o or not o.application:
#         return {"sent": False, "reason": "offer not found"}
#     return await send_offer(o.application.candidate, o.application.job, o)




# app/services/hiring_service.py
import io
import json
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.core.security import hash_password
from app.models.company import Company
from app.models.hiring import Application, Interview, Onboarding, Offer
from app.models.notification import NotificationType
from app.models.user import User, UserRole
from app.services.ai_post_generator import generate_social_posts
from app.services.automation_service import is_auto_enabled
from app.services.google_mailer import (
    send_application_received,
    send_interview_scheduled,
    send_offer,
)
from app.services.notification_service import notify_many, notify_user
from app.services.social_publisher import publish_posts

PASSWORD_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789"

DEFAULT_ONBOARDING_TASKS = [
    {"key": "documents", "label": "Collect documents (Aadhar, PAN, education)", "done": False},
    {"key": "bank", "label": "Collect bank account details", "done": False},
    {"key": "offer_signed", "label": "Receive signed offer letter", "done": False},
    {"key": "laptop", "label": "Assign laptop / assets", "done": False},
    {"key": "email", "label": "Create official email account", "done": False},
    {"key": "intro", "label": "Intro session with team", "done": False},
    {"key": "policy", "label": "Share HR policies handbook", "done": False},
    {"key": "payroll", "label": "Enroll in payroll", "done": False},
]


def _gen_password(n: int = 10) -> str:
    import secrets
    return "".join(secrets.choice(PASSWORD_ALPHABET) for _ in range(n)) + "@1Aa"


def build_applications_excel(job, applications: list[Application]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Applications"

    header_fill = PatternFill(start_color="2A546D", end_color="2A546D", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    ws.append([
        "App ID", "Job Title", "Candidate", "Email", "Phone", "Stage",
        "Current CTC", "Expected CTC", "Notice (days)", "Applied At",
        "Interviews", "Offer Status", "Rejected Reason",
    ])
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for a in applications:
        offer_status = a.offers[0].status if a.offers else ""
        ws.append([
            f"APP-{a.id:04d}", job.title, a.candidate.name, a.candidate.email,
            a.candidate.phone or "", a.stage,
            float(a.candidate.current_ctc) if a.candidate.current_ctc else "",
            float(a.candidate.expected_ctc) if a.candidate.expected_ctc else "",
            a.candidate.notice_period_days or "",
            a.applied_at.strftime("%Y-%m-%d %H:%M"),
            len(a.interviews), offer_status, a.rejected_reason or "",
        ])

    for col, w in zip("ABCDEFGHIJKLM", [10, 25, 22, 28, 16, 14, 14, 14, 14, 18, 12, 14, 30]):
        ws.column_dimensions[col].width = w

    ws.freeze_panes = "A2"
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


async def _company_hr_ids(session, company_id: int) -> list[int]:
    """HR / Admin user IDs in a specific company."""
    res = await session.execute(
        select(User.id).where(
            User.company_id == company_id,
            User.is_active == True,  # noqa: E712
            User.role.in_([UserRole.hr_admin, UserRole.admin]),
        )
    )
    return [row[0] for row in res.all()]


async def convert_to_employee(session, application: Application) -> User:
    cand = application.candidate
    job = application.job
    offer = application.offers[0] if application.offers else None
    company_id = application.company_id  # ✅

    # Globally unique email check (a user can only belong to one company)
    existing = (
        await session.execute(
            select(User).where(User.email == cand.email.lower().strip())
        )
    ).scalar_one_or_none()
    if existing:
        raise ValueError("A user with this email already exists")

    # ✅ Get company prefix from its slug
    company = await session.get(Company, company_id)
    company_prefix = (
        company.slug[:3].upper() if company and company.slug else "GEN"
    )

    password = _gen_password()
    user = User(
        name=cand.name,
        email=cand.email.lower().strip(),
        hashed_password=hash_password(password),
        role=UserRole.employee,
        company_id=company_id,  # ✅
        date_of_joining=offer.start_date if offer else None,
        contact_no=cand.phone,
        designation=offer.designation if offer else job.title,
        is_active=True,
    )
    session.add(user)
    await session.flush()

    # ✅ Company-scoped employee ID
    count_res = await session.execute(
        select(func.count()).select_from(User).where(
            User.company_id == company_id,
            User.role == UserRole.employee,
        )
    )
    count = count_res.scalar_one()
    if not user.employee_id:
        user.employee_id = f"{company_prefix}-EMP{count + 1:05d}"
        await session.flush()

    from app.services.n8n_automation import queue_onboarding
    await queue_onboarding(session, user)

    onboarding = Onboarding(
        application_id=application.id,
        user_id=user.id,
        company_id=company_id,  # ✅
        checklist_json=json.dumps(DEFAULT_ONBOARDING_TASKS),
        status="pending",
        started_at=datetime.utcnow(),
    )
    session.add(onboarding)

    await notify_user(
        session, user_id=user.id, type_=NotificationType.system,
        title="Welcome to the team!",
        body=f"Your account is ready. Email: {user.email} · Password: {password}",
        link="/employee", related_id=user.id,
    )

    # ✅ Notify only this company's HR
    hr_ids = await _company_hr_ids(session, company_id)
    if hr_ids:
        await notify_many(
            session,
            user_ids=hr_ids,
            type_=NotificationType.system,
            title=f"New hire: {user.name}",
            body=f"{job.title} · {user.employee_id}",
            link="/hr",
            related_id=user.id,
        )
    return user


# ---------------------------------------------------------------------------
# Social auto-post
# ---------------------------------------------------------------------------
async def autopost_job(session, job) -> dict:
    posts = await generate_social_posts(job)
    results = await publish_posts(posts)
    job.auto_posted_at = datetime.utcnow()
    job.auto_post_results_json = json.dumps(
        {"posts": posts, "results": results}, ensure_ascii=False
    )
    await session.commit()
    return {"posts": posts, "results": results}


# ---------------------------------------------------------------------------
# Gated auto orchestrators (per-company automation toggle)
# ---------------------------------------------------------------------------
async def run_application_automations_async(session, application_id: int) -> None:
    res = await session.execute(
        select(Application)
        .where(Application.id == application_id)
        .options(selectinload(Application.candidate), selectinload(Application.job))
    )
    app_obj = res.scalar_one_or_none()
    if not app_obj:
        return

    # ✅ Check automation toggle for THIS company
    if not await is_auto_enabled(session, app_obj.company_id):
        import logging
        logging.getLogger(__name__).info(
            "[automation] paused for company %s — skipping application %s",
            app_obj.company_id, application_id,
        )
        return

    email_res = await send_application_received(app_obj.candidate, app_obj.job)
    if email_res.get("sent"):
        app_obj.auto_email_sent_at = datetime.utcnow()
        await session.commit()


async def run_interview_automations_async(session, interview_id: int) -> None:
    res = await session.execute(
        select(Interview).where(Interview.id == interview_id).options(
            selectinload(Interview.application).selectinload(Application.candidate),
            selectinload(Interview.application).selectinload(Application.job),
            selectinload(Interview.interviewer),
        )
    )
    iv = res.scalar_one_or_none()
    if not iv or not iv.application:
        return

    if not await is_auto_enabled(session, iv.company_id):
        import logging
        logging.getLogger(__name__).info(
            "[automation] paused for company %s — skipping interview %s",
            iv.company_id, interview_id,
        )
        return

    await send_interview_scheduled(
        iv.application.candidate, iv.application.job, iv,
        iv.interviewer.name if iv.interviewer else None,
    )


async def run_offer_automations_async(session, offer_id: int) -> None:
    res = await session.execute(
        select(Offer).where(Offer.id == offer_id).options(
            selectinload(Offer.application).selectinload(Application.candidate),
            selectinload(Offer.application).selectinload(Application.job),
        )
    )
    o = res.scalar_one_or_none()
    if not o or not o.application:
        return

    if not await is_auto_enabled(session, o.company_id):
        import logging
        logging.getLogger(__name__).info(
            "[automation] paused for company %s — skipping offer %s",
            o.company_id, offer_id,
        )
        return

    await send_offer(o.application.candidate, o.application.job, o)


# ---------------------------------------------------------------------------
# Manual senders (bypass toggle — always run)
# ---------------------------------------------------------------------------
async def send_application_email_now(session, application_id: int) -> dict:
    res = await session.execute(
        select(Application).where(Application.id == application_id)
        .options(selectinload(Application.candidate), selectinload(Application.job))
    )
    app_obj = res.scalar_one_or_none()
    if not app_obj:
        return {"sent": False, "reason": "application not found"}

    result = await send_application_received(app_obj.candidate, app_obj.job)
    if result.get("sent"):
        app_obj.auto_email_sent_at = datetime.utcnow()
        await session.commit()
    return result


async def send_interview_email_now(session, interview_id: int) -> dict:
    res = await session.execute(
        select(Interview).where(Interview.id == interview_id).options(
            selectinload(Interview.application).selectinload(Application.candidate),
            selectinload(Interview.application).selectinload(Application.job),
            selectinload(Interview.interviewer),
        )
    )
    iv = res.scalar_one_or_none()
    if not iv or not iv.application:
        return {"sent": False, "reason": "interview not found"}
    return await send_interview_scheduled(
        iv.application.candidate, iv.application.job, iv,
        iv.interviewer.name if iv.interviewer else None,
    )


async def send_offer_email_now(session, offer_id: int) -> dict:
    res = await session.execute(
        select(Offer).where(Offer.id == offer_id).options(
            selectinload(Offer.application).selectinload(Application.candidate),
            selectinload(Offer.application).selectinload(Application.job),
        )
    )
    o = res.scalar_one_or_none()
    if not o or not o.application:
        return {"sent": False, "reason": "offer not found"}
    return await send_offer(o.application.candidate, o.application.job, o)