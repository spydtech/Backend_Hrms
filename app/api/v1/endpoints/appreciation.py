from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.exceptions import ForbiddenError, NotFoundError
from app.models.appreciation import Appreciation
from app.models.user import User, UserRole

router = APIRouter(prefix="/appreciation", tags=["Appreciation"])

HR_ROLES = {UserRole.super_admin, UserRole.company_admin, UserRole.admin, UserRole.hr, UserRole.hr_admin}
APPRECIATION_ROLES = HR_ROLES | {UserRole.manager}


class AppreciationCreate(BaseModel):
    recipient_id: int
    title: str = Field(default="Appreciation", max_length=150)
    message: str = Field(min_length=2, max_length=2000)
    is_employee_of_month: bool = False


async def _serialize(session, rows: list[Appreciation]) -> list[dict]:
    ids = {r.recipient_id for r in rows} | {r.given_by for r in rows}
    names = {}
    if ids:
        names = {
            u.id: u.name for u in (await session.execute(select(User).where(User.id.in_(ids)))).scalars().all()
        }
    return [
        {
            "id": r.id,
            "recipient_id": r.recipient_id,
            "recipient_name": names.get(r.recipient_id),
            "given_by": r.given_by,
            "given_by_name": names.get(r.given_by),
            "title": r.title,
            "message": r.message,
            "is_employee_of_month": bool(r.is_employee_of_month),
            "month": r.month,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]


def _require_company(user: User) -> int:
    if not user.company_id:
        raise ForbiddenError("No company associated with this user")
    return user.company_id


@router.get("/people")
async def people(session: DbSession, user: CurrentUser):
    cid = _require_company(user)
    rows = (await session.execute(
        select(User).where(User.company_id == cid, User.id != user.id).order_by(User.name)
    )).scalars().all()
    return [{"id": u.id, "name": u.name} for u in rows]


@router.get("")
async def feed(session: DbSession, user: CurrentUser, mine: bool = False):
    cid = _require_company(user)
    stmt = select(Appreciation).where(Appreciation.company_id == cid)
    if mine:
        stmt = stmt.where(Appreciation.recipient_id == user.id)
    rows = (await session.execute(stmt.order_by(Appreciation.id.desc()).limit(100))).scalars().all()
    return await _serialize(session, rows)


@router.get("/current")
async def current_employee_of_month(session: DbSession, user: CurrentUser):
    cid = _require_company(user)
    row = (await session.execute(
        select(Appreciation)
        .where(Appreciation.company_id == cid, Appreciation.is_employee_of_month.is_(True))
        .order_by(Appreciation.month.desc(), Appreciation.id.desc())
        .limit(1)
    )).scalars().first()
    return (await _serialize(session, [row]))[0] if row else None


@router.post("", status_code=201)
async def give(payload: AppreciationCreate, session: DbSession, user: CurrentUser):
    cid = _require_company(user)
    if user.role not in APPRECIATION_ROLES:
        raise ForbiddenError("Only HR, administrators and managers can give appreciation")
    recipient = await session.get(User, payload.recipient_id)
    if not recipient or recipient.company_id != cid:
        raise NotFoundError("Employee not found")
    if recipient.id == user.id:
        raise ForbiddenError("You cannot appreciate yourself")
    if payload.is_employee_of_month and user.role not in HR_ROLES:
        raise ForbiddenError("Only HR can award Employee of the Month")
    row = Appreciation(
        company_id=cid, recipient_id=recipient.id, given_by=user.id,
        title=payload.title.strip() or "Appreciation", message=payload.message.strip(),
        is_employee_of_month=payload.is_employee_of_month, month=datetime.utcnow().strftime("%Y-%m"),
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return (await _serialize(session, [row]))[0]


@router.delete("/{appreciation_id}", status_code=204)
async def remove(appreciation_id: int, session: DbSession, user: CurrentUser):
    if user.role not in APPRECIATION_ROLES:
        raise ForbiddenError("Only HR, administrators and managers can manage appreciation")
    row = await session.get(Appreciation, appreciation_id)
    if not row or row.company_id != user.company_id:
        raise NotFoundError("Appreciation not found")
    if user.role not in HR_ROLES and row.given_by != user.id:
        raise ForbiddenError("Not allowed")
    await session.delete(row)
    await session.commit()
