from __future__ import annotations

from datetime import datetime
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from app.api.deps import CurrentUser, DbSession, SuperAdmin
from app.exceptions import ForbiddenError, NotFoundError
from app.models.company import Company
from app.models.support import SupportMessage, SupportTicket
from app.models.user import User, UserRole

router = APIRouter(prefix="/support", tags=["Support"])

STATUSES = ("open", "in_progress", "resolved", "closed")
PRIORITIES = ("low", "medium", "high", "urgent")
CATEGORIES = ("service_issue", "billing", "bug", "feature_request", "account", "other")
COMPANY_SUPPORT_ROLES = {UserRole.admin, UserRole.company_admin, UserRole.hr_admin}


class TicketCreate(BaseModel):
    subject: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=5000)
    category: Literal["service_issue", "billing", "bug", "feature_request", "account", "other"] = "service_issue"
    priority: Literal["low", "medium", "high", "urgent"] = "medium"


class MessageCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)


class TicketAdminUpdate(BaseModel):
    status: Literal["open", "in_progress", "resolved", "closed"] | None = None
    priority: Literal["low", "medium", "high", "urgent"] | None = None


def _is_super(user: User) -> bool:
    return user.role == UserRole.super_admin


def _require_company_support(user: User) -> None:
    if user.role not in COMPANY_SUPPORT_ROLES or not user.company_id:
        raise ForbiddenError("Only company administrators and HR administrators can access support")


def _iso(value: datetime | None):
    return value.isoformat() if value else None


def _ticket_out(t: SupportTicket, company_name: str | None, creator: User | None, replies: int = 0) -> dict:
    return {
        "id": t.id,
        "company_id": t.company_id,
        "company_name": company_name,
        "created_by": t.created_by,
        "created_by_name": creator.name if creator else None,
        "subject": t.subject,
        "category": t.category,
        "priority": t.priority,
        "status": t.status,
        "description": t.description,
        "reply_count": replies,
        "created_at": _iso(t.created_at),
        "updated_at": _iso(t.updated_at),
        "resolved_at": _iso(t.resolved_at),
    }


async def _serialize(session, tickets: list[SupportTicket]) -> list[dict]:
    if not tickets:
        return []
    company_ids = {t.company_id for t in tickets}
    user_ids = {t.created_by for t in tickets}
    ticket_ids = [t.id for t in tickets]
    companies = {
        c.id: c.name for c in (await session.execute(
            select(Company).where(Company.id.in_(company_ids))
        )).scalars().all()
    }
    users = {
        u.id: u for u in (await session.execute(
            select(User).where(User.id.in_(user_ids))
        )).scalars().all()
    }
    counts = dict((await session.execute(
        select(SupportMessage.ticket_id, func.count(SupportMessage.id))
        .where(SupportMessage.ticket_id.in_(ticket_ids))
        .group_by(SupportMessage.ticket_id)
    )).all())
    return [
        _ticket_out(t, companies.get(t.company_id), users.get(t.created_by), counts.get(t.id, 0))
        for t in tickets
    ]


async def _load_ticket(session, ticket_id: int, user: User) -> SupportTicket:
    if not _is_super(user):
        _require_company_support(user)
    t = await session.get(SupportTicket, ticket_id)
    if not t:
        raise NotFoundError("Support ticket not found")
    if not _is_super(user) and t.company_id != user.company_id:
        raise ForbiddenError("Not allowed")
    return t


async def _messages(session, ticket_id: int) -> list[dict]:
    rows = (await session.execute(
        select(SupportMessage).where(SupportMessage.ticket_id == ticket_id).order_by(SupportMessage.id)
    )).scalars().all()
    author_ids = {m.author_id for m in rows}
    authors = {}
    if author_ids:
        authors = {
            u.id: u.name for u in (await session.execute(
                select(User).where(User.id.in_(author_ids))
            )).scalars().all()
        }
    return [
        {
            "id": m.id,
            "author_id": m.author_id,
            "author_name": authors.get(m.author_id) or "User",
            "is_staff": bool(m.is_staff),
            "body": m.body,
            "created_at": _iso(m.created_at),
        }
        for m in rows
    ]


# ── Company side ─────────────────────────────────────────────
@router.post("/tickets", status_code=201)
async def create_ticket(payload: TicketCreate, session: DbSession, user: CurrentUser):
    _require_company_support(user)
    t = SupportTicket(
        company_id=user.company_id, created_by=user.id,
        subject=payload.subject.strip(), description=payload.description.strip(),
        category=payload.category, priority=payload.priority, status="open",
    )
    session.add(t)
    await session.commit()
    await session.refresh(t)
    return (await _serialize(session, [t]))[0]


@router.get("/tickets")
async def my_company_tickets(session: DbSession, user: CurrentUser, status: str | None = None):
    _require_company_support(user)
    stmt = select(SupportTicket).where(SupportTicket.company_id == user.company_id)
    if status in STATUSES:
        stmt = stmt.where(SupportTicket.status == status)
    rows = (await session.execute(stmt.order_by(SupportTicket.id.desc()).limit(200))).scalars().all()
    return await _serialize(session, rows)


# ── Super admin ──────────────────────────────────────────────
@router.get("/admin/tickets")
async def admin_list_tickets(
    _: SuperAdmin, session: DbSession,
    status: str | None = None, priority: str | None = None,
    company_id: int | None = None, q: str | None = None,
):
    stmt = select(SupportTicket)
    if status in STATUSES:
        stmt = stmt.where(SupportTicket.status == status)
    if priority in PRIORITIES:
        stmt = stmt.where(SupportTicket.priority == priority)
    if company_id:
        stmt = stmt.where(SupportTicket.company_id == company_id)
    if q:
        stmt = stmt.where(SupportTicket.subject.ilike(f"%{q.strip()}%"))
    rows = (await session.execute(stmt.order_by(SupportTicket.id.desc()).limit(500))).scalars().all()
    return await _serialize(session, rows)


@router.get("/admin/summary")
async def admin_summary(_: SuperAdmin, session: DbSession):
    rows = (await session.execute(
        select(SupportTicket.status, func.count(SupportTicket.id)).group_by(SupportTicket.status)
    )).all()
    counts = {s: 0 for s in STATUSES}
    counts.update({status: n for status, n in rows})
    counts["total"] = sum(counts[s] for s in STATUSES)
    return counts


@router.patch("/admin/tickets/{ticket_id}")
async def admin_update_ticket(ticket_id: int, payload: TicketAdminUpdate, _: SuperAdmin, session: DbSession):
    t = await session.get(SupportTicket, ticket_id)
    if not t:
        raise NotFoundError("Support ticket not found")
    if payload.priority:
        t.priority = payload.priority
    if payload.status:
        t.status = payload.status
        t.resolved_at = datetime.utcnow() if payload.status in ("resolved", "closed") else None
    await session.commit()
    await session.refresh(t)
    return (await _serialize(session, [t]))[0]


# ── Shared thread ────────────────────────────────────────────
@router.get("/tickets/{ticket_id}")
async def get_ticket(ticket_id: int, session: DbSession, user: CurrentUser):
    t = await _load_ticket(session, ticket_id, user)
    data = (await _serialize(session, [t]))[0]
    data["messages"] = await _messages(session, t.id)
    return data


@router.post("/tickets/{ticket_id}/messages", status_code=201)
async def add_message(ticket_id: int, payload: MessageCreate, session: DbSession, user: CurrentUser):
    t = await _load_ticket(session, ticket_id, user)
    staff = _is_super(user)
    session.add(SupportMessage(ticket_id=t.id, author_id=user.id, is_staff=staff, body=payload.body.strip()))
    if staff and t.status == "open":
        t.status = "in_progress"
    elif not staff and t.status in ("resolved", "closed"):
        t.status = "open"
        t.resolved_at = None
    await session.commit()
    return {"messages": await _messages(session, t.id), "status": t.status}
