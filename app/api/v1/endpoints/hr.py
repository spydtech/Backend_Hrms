# app/api/v1/hr.py
from datetime import date, datetime
from fastapi import APIRouter, Depends, status
from app.api.deps import CurrentCompany, CurrentUser, DbSession, require_permission
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.attendance import Attendance
from app.models.hr_request import HrRequest, HrRequestStatus
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository

router = APIRouter(prefix="/hr", tags=["hr"])
HR_ROLES = (UserRole.hr_admin, UserRole.admin, UserRole.super_admin)


def _assert_hr(user: User):
    if user.role not in HR_ROLES:
        raise ForbiddenError("HR access required")


@router.get("/employees", dependencies=[Depends(require_permission("employees.list"))])
async def list_employees(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany,
    q: str | None = None, active_only: bool = False,
):
    _assert_hr(current_user)
    repo = UserRepository(session)
    users = await repo.list_by_company(company.id)
    if q:
        needle = q.lower()
        users = [u for u in users if needle in (u.name or "").lower() or needle in (u.email or "").lower()]
    if active_only:
        users = [u for u in users if u.is_active]
    return [
        {"id": u.id, "name": u.name, "email": u.email, "employee_id": u.employee_id,
         "role": u.role.value if u.role else None, "designation": u.designation,
         "is_active": u.is_active, "date_of_joining": u.date_of_joining, "contact_no": u.contact_no}
        for u in users
    ]


@router.post("/employees", status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_permission("employees.create"))])
async def create_employee(payload: dict, session: DbSession,
                          current_user: CurrentUser, company: CurrentCompany):
    _assert_hr(current_user)
    if not payload.get("name") or not payload.get("email"):
        raise ConflictError("name and email are required")
    repo = UserRepository(session)
    if await repo.get_by_email(payload["email"]):
        raise ConflictError("Email already exists")
    user = await repo.create(
        name=payload["name"], email=payload["email"],
        hashed_password=payload.get("password", "Welcome@123"),
        role=UserRole(payload.get("role", "employee")),
        is_active=True, company_id=company.id,
    )
    if payload.get("designation"): user.designation = payload["designation"]
    if payload.get("contact_no"): user.contact_no = payload["contact_no"]
    user.employee_id = user.employee_id or f"E{user.id:05d}"
    await session.commit()
    await session.refresh(user)
    return {"id": user.id, "employee_id": user.employee_id}


@router.get("/attendance/report", dependencies=[Depends(require_permission("attendance.report"))])
async def attendance_report(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany,
    from_date: date | None = None, to_date: date | None = None, user_id: int | None = None,
):
    _assert_hr(current_user)
    from sqlalchemy import select
    stmt = select(Attendance).where(Attendance.company_id == company.id)
    if from_date: stmt = stmt.where(Attendance.date >= from_date)
    if to_date:   stmt = stmt.where(Attendance.date <= to_date)
    if user_id:   stmt = stmt.where(Attendance.user_id == user_id)
    rows = (await session.execute(stmt.order_by(Attendance.date.desc()))).scalars().all()
    return [{"id": r.id, "user_id": r.user_id, "date": r.date,
             "check_in": r.check_in, "check_out": r.check_out,
             "status": r.status.value if hasattr(r.status, "value") else r.status}
            for r in rows]


@router.post("/attendance/import", dependencies=[Depends(require_permission("attendance.import"))])
async def import_attendance(payload: list[dict], session: DbSession,
                            current_user: CurrentUser, company: CurrentCompany):
    _assert_hr(current_user)
    inserted = 0
    for row in payload:
        if not row.get("user_id") or not row.get("date"): continue
        session.add(Attendance(
            company_id=company.id, user_id=row["user_id"], date=row["date"],
            check_in=row.get("check_in"), check_out=row.get("check_out"),
            status=row.get("status", "present"),
        ))
        inserted += 1
    await session.commit()
    return {"inserted": inserted}


@router.get("/requests/mine", dependencies=[Depends(require_permission("hr.my_requests"))])
async def my_hr_requests(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    _assert_hr(current_user)
    from sqlalchemy import select
    rows = (await session.execute(
        select(HrRequest)
        .where(HrRequest.company_id == company.id, HrRequest.user_id == current_user.id)
        .order_by(HrRequest.created_at.desc())
    )).scalars().all()
    return [_hr_req(r) for r in rows]


@router.get("/requests/company", dependencies=[Depends(require_permission("hr.company_requests"))])
async def company_hr_requests(session: DbSession, current_user: CurrentUser,
                              company: CurrentCompany, status_filter: str | None = None):
    _assert_hr(current_user)
    from sqlalchemy import select
    stmt = select(HrRequest).where(HrRequest.company_id == company.id)
    if status_filter: stmt = stmt.where(HrRequest.status == status_filter)
    rows = (await session.execute(stmt.order_by(HrRequest.created_at.desc()))).scalars().all()
    return [_hr_req(r) for r in rows]


@router.post("/requests", dependencies=[Depends(require_permission("hr.create_request"))])
async def create_hr_request(payload: dict, session: DbSession,
                            current_user: CurrentUser, company: CurrentCompany):
    _assert_hr(current_user)
    if not payload.get("title"):
        raise ConflictError("title is required")
    req = HrRequest(company_id=company.id, user_id=current_user.id,
                    title=payload["title"], description=payload.get("description"),
                    status=HrRequestStatus.pending)
    session.add(req)
    await session.commit()
    await session.refresh(req)
    return _hr_req(req)


@router.post("/requests/{req_id}/approve", dependencies=[Depends(require_permission("hr.company_requests"))])
async def approve_hr_request(req_id: int, session: DbSession,
                             current_user: CurrentUser, company: CurrentCompany):
    _assert_hr(current_user)
    req = await session.get(HrRequest, req_id)
    if not req or req.company_id != company.id: raise NotFoundError("Request not found")
    if req.status != HrRequestStatus.pending: raise ConflictError(f"Cannot approve a {req.status.value}")
    req.status = HrRequestStatus.approved
    req.reviewed_by_id = current_user.id
    req.reviewed_at = datetime.utcnow()
    await session.commit()
    return _hr_req(req)


@router.post("/requests/{req_id}/reject", dependencies=[Depends(require_permission("hr.company_requests"))])
async def reject_hr_request(req_id: int, payload: dict, session: DbSession,
                            current_user: CurrentUser, company: CurrentCompany):
    _assert_hr(current_user)
    req = await session.get(HrRequest, req_id)
    if not req or req.company_id != company.id: raise NotFoundError("Request not found")
    if req.status != HrRequestStatus.pending: raise ConflictError(f"Cannot reject a {req.status.value}")
    req.status = HrRequestStatus.rejected
    req.reviewed_by_id = current_user.id
    req.reviewed_at = datetime.utcnow()
    req.review_note = payload.get("note")
    await session.commit()
    return _hr_req(req)


def _hr_req(r: HrRequest):
    return {"id": r.id, "title": r.title, "description": r.description,
            "status": r.status.value if hasattr(r.status, "value") else r.status,
            "user_id": r.user_id, "created_at": r.created_at, "reviewed_at": r.reviewed_at}


@router.get("/payslips", dependencies=[Depends(require_permission("payroll.payslips"))])
async def hr_payslips(session: DbSession, current_user: CurrentUser,
                      company: CurrentCompany, user_id: int | None = None,
                      month: str | None = None):
    _assert_hr(current_user)
    from app.models.payroll import Payslip
    from sqlalchemy import select
    stmt = select(Payslip).where(Payslip.company_id == company.id)
    if user_id: stmt = stmt.where(Payslip.user_id == user_id)
    if month:   stmt = stmt.where(Payslip.month == month)
    rows = (await session.execute(stmt.order_by(Payslip.id.desc()))).scalars().all()
    return [{"id": r.id, "user_id": r.user_id, "month": r.month,
             "gross": r.gross, "net": r.net, "status": getattr(r, "status", None)}
            for r in rows]


@router.get("/settlements", dependencies=[Depends(require_permission("payroll.settlements"))])
async def hr_settlements(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    _assert_hr(current_user)
    from app.models.payroll import Settlement
    from sqlalchemy import select
    rows = (await session.execute(
        select(Settlement).where(Settlement.company_id == company.id).order_by(Settlement.id.desc())
    )).scalars().all()
    return [{"id": r.id, "user_id": r.user_id, "amount": r.amount,
             "status": getattr(r, "status", None)} for r in rows]