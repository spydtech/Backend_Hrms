# # app/api/v1/endpoints/tickets.py
# from datetime import datetime

# from fastapi import APIRouter, Query, status
# from sqlalchemy import case, func, or_, select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.notification import NotificationType
# from app.models.ticket import Ticket, TicketMessage
# from app.models.user import User, UserRole
# from app.schemas.ticket import (
#     TicketCreate,
#     TicketListResponse,
#     TicketMessageCreate,
#     TicketMessageRead,
#     TicketRead,
#     TicketStats,
#     TicketUpdate,
# )
# from app.services.notification_service import notify_many, notify_role, notify_user

# router = APIRouter(prefix="/tickets", tags=["tickets"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_staff(u) -> bool:
#     return u.role in HR_ROLES


# def _is_admin_role(u) -> bool:
#     return u.role in (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# async def _next_ticket_no(session) -> str:
#     """TIC-001, TIC-002, ..."""
#     result = await session.scalar(select(func.count()).select_from(Ticket))
#     return f"TIC-{(result or 0) + 1:03d}"


# async def _message_stats(session, ticket_ids: list[int], current_user_id: int) -> dict:
#     """Bulk-fetch message_count and unread_count for a batch of tickets."""
#     if not ticket_ids:
#         return {}
#     rows = (
#         await session.execute(
#             select(
#                 TicketMessage.ticket_id,
#                 func.count().label("total"),
#                 func.sum(
#                     case(
#                         (
#                             (TicketMessage.is_read == False)  # noqa: E712
#                             & (TicketMessage.sender_id != current_user_id),
#                             1,
#                         ),
#                         else_=0,
#                     )
#                 ).label("unread"),
#             )
#             .where(TicketMessage.ticket_id.in_(ticket_ids))
#             .group_by(TicketMessage.ticket_id)
#         )
#     ).all()
#     return {
#         tid: {"total": int(total or 0), "unread": int(unread or 0)}
#         for tid, total, unread in rows
#     }


# def _serialize_ticket(t: Ticket, stats: dict | None = None) -> dict:
#     stats = stats or {"total": 0, "unread": 0}
#     return {
#         "id": t.id,
#         "ticket_no": t.ticket_no,
#         "subject": t.subject,
#         "description": t.description,
#         "category": t.category,
#         "priority": t.priority,
#         "status": t.status,
#         "created_by_id": t.created_by_id,
#         "created_by_name": t.created_by.name if t.created_by else None,
#         "created_by_email": t.created_by.email if t.created_by else None,
#         "created_by_image": t.created_by.profile_image if t.created_by else None,
#         "assigned_to_id": t.assigned_to_id,
#         "assigned_to_name": t.assigned_to.name if t.assigned_to else None,
#         "assigned_to_image": t.assigned_to.profile_image if t.assigned_to else None,
#         "assigned_by_id": t.assigned_by_id,
#         "assigned_by_name": t.assigned_by.name if t.assigned_by else None,
#         "message_count": stats["total"],
#         "unread_count": stats["unread"],
#         "created_at": t.created_at,
#         "updated_at": t.updated_at,
#         "resolved_at": t.resolved_at,
#     }


# async def _assert_can_view(session, ticket: Ticket, current_user: CurrentUser):
#     """Employees can only see tickets they created."""
#     if _is_staff(current_user):
#         return
#     if ticket.created_by_id != current_user.id:
#         raise ForbiddenError("You don't have access to this ticket")


# # ---------------------------------------------------------------------------
# # LIST
# # ---------------------------------------------------------------------------
# @router.get("", response_model=TicketListResponse)
# async def list_tickets(
#     session: DbSession,
#     current_user: CurrentUser,
#     status_filter: str | None = Query(None, alias="status"),
#     priority_filter: str | None = Query(None, alias="priority"),
#     search: str | None = None,
#     limit: int = Query(200, ge=1, le=500),
# ):
#     stmt = select(Ticket)

#     # Visibility
#     if not _is_staff(current_user):
#         stmt = stmt.where(Ticket.created_by_id == current_user.id)

#     if status_filter and status_filter != "All":
#         stmt = stmt.where(Ticket.status == status_filter)
#     if priority_filter and priority_filter != "All":
#         stmt = stmt.where(Ticket.priority == priority_filter)
#     if search:
#         q = f"%{search.strip()}%"
#         stmt = stmt.where(or_(Ticket.subject.like(q), Ticket.ticket_no.like(q)))

#     stmt = stmt.order_by(Ticket.created_at.desc()).limit(limit)
#     rows = (await session.execute(stmt)).scalars().all()

#     stats = await _message_stats(session, [t.id for t in rows], current_user.id)
#     items = [_serialize_ticket(t, stats.get(t.id)) for t in rows]

#     total = await session.scalar(
#         select(func.count())
#         .select_from(Ticket)
#         .where(
#             Ticket.created_by_id == current_user.id
#             if not _is_staff(current_user)
#             else True
#         )
#     )
#     return {"total": int(total or len(items)), "items": items}


# # ---------------------------------------------------------------------------
# # STATS (dashboard cards)
# # ---------------------------------------------------------------------------
# @router.get("/stats", response_model=TicketStats)
# async def get_stats(session: DbSession, current_user: CurrentUser):
#     base_filter = [] if _is_staff(current_user) else [Ticket.created_by_id == current_user.id]

#     total = await session.scalar(
#         select(func.count()).select_from(Ticket).where(*base_filter)
#     )
#     rows = (
#         await session.execute(
#             select(Ticket.status, func.count())
#             .where(*base_filter)
#             .group_by(Ticket.status)
#         )
#     ).all()
#     by_status = {s: int(c) for s, c in rows}
#     return {
#         "total": int(total or 0),
#         "pending": by_status.get("Pending", 0),
#         "in_progress": by_status.get("In Progress", 0),
#         "resolved": by_status.get("Resolved", 0),
#         "rejected": by_status.get("Rejected", 0),
#         "closed": by_status.get("Closed", 0),
#     }


# # ---------------------------------------------------------------------------
# # GET ONE
# # ---------------------------------------------------------------------------
# @router.get("/{ticket_id}", response_model=TicketRead)
# async def get_ticket(ticket_id: int, session: DbSession, current_user: CurrentUser):
#     t = await session.get(Ticket, ticket_id)
#     if not t:
#         raise NotFoundError("Ticket not found")
#     await _assert_can_view(session, t, current_user)
#     stats = await _message_stats(session, [t.id], current_user.id)
#     return _serialize_ticket(t, stats.get(t.id))


# # ---------------------------------------------------------------------------
# # CREATE (employee or staff on behalf)
# # ---------------------------------------------------------------------------
# @router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
# async def create_ticket(
#     payload: TicketCreate, session: DbSession, current_user: CurrentUser
# ):
#     creator = current_user
#     # Staff can create on behalf of an employee via `employee_email`
#     if _is_staff(current_user) and payload.employee_email:
#         result = await session.execute(
#             select(User).where(User.email == payload.employee_email.lower().strip())
#         )
#         target = result.scalar_one_or_none()
#         if target:
#             creator = target

#     ticket = Ticket(
#         ticket_no=await _next_ticket_no(session),
#         subject=payload.subject.strip(),
#         description=payload.description.strip(),
#         category=payload.category.strip(),
#         priority=payload.priority,
#         status="Pending",
#         created_by_id=creator.id,
#         assigned_to_id=payload.assigned_to_id,
#     )
#     if payload.assigned_to_id:
#         ticket.assigned_by_id = current_user.id

#     session.add(ticket)
#     await session.flush()

#     # Notify HR/admins that a new ticket arrived
#     await notify_role(
#         session,
#         roles=[UserRole.super_admin, UserRole.hr_admin, UserRole.admin],
#         type_=NotificationType.broadcast,  # reuse generic type; UI shows title
#         title=f"New ticket: {ticket.ticket_no}",
#         body=f"{creator.name}: {ticket.subject}",
#         link="/admin",
#         related_id=ticket.id,
#         actor_id=creator.id,
#     )

#     await session.commit()
#     await session.refresh(ticket)
#     return _serialize_ticket(ticket)


# # ---------------------------------------------------------------------------
# # UPDATE (HR/admin only — status, priority, assignee)
# # ---------------------------------------------------------------------------
# @router.patch("/{ticket_id}", response_model=TicketRead)
# async def update_ticket(
#     ticket_id: int,
#     payload: TicketUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_staff(current_user):
#         raise ForbiddenError("Only HR/Admin can update tickets")

#     t = await session.get(Ticket, ticket_id)
#     if not t:
#         raise NotFoundError("Ticket not found")

#     data = payload.model_dump(exclude_unset=True)

#     if "status" in data and data["status"]:
#         t.status = data["status"]
#         if data["status"] in ("Resolved", "Closed"):
#             t.resolved_at = datetime.utcnow()
#         # Notify the employee
#         await notify_user(
#             session,
#             user_id=t.created_by_id,
#             type_=NotificationType.broadcast,
#             title=f"Ticket {t.ticket_no} marked {data['status']}",
#             body=t.subject,
#             link="/employee",
#             related_id=t.id,
#             actor_id=current_user.id,
#         )
#     if "priority" in data and data["priority"]:
#         t.priority = data["priority"]
#     if "category" in data and data["category"]:
#         t.category = data["category"]
#     if "assigned_to_id" in data:
#         t.assigned_to_id = data["assigned_to_id"]
#         t.assigned_by_id = current_user.id
#         if data["assigned_to_id"]:
#             await notify_user(
#                 session,
#                 user_id=data["assigned_to_id"],
#                 type_=NotificationType.broadcast,
#                 title=f"You were assigned ticket {t.ticket_no}",
#                 body=t.subject,
#                 link="/admin",
#                 related_id=t.id,
#                 actor_id=current_user.id,
#             )

#     await session.commit()
#     await session.refresh(t)
#     stats = await _message_stats(session, [t.id], current_user.id)
#     return _serialize_ticket(t, stats.get(t.id))


# # ---------------------------------------------------------------------------
# # MESSAGES — list + send
# # ---------------------------------------------------------------------------
# @router.get("/{ticket_id}/messages", response_model=list[TicketMessageRead])
# async def list_messages(
#     ticket_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     limit: int = Query(300, ge=1, le=1000),
# ):
#     t = await session.get(Ticket, ticket_id)
#     if not t:
#         raise NotFoundError("Ticket not found")
#     await _assert_can_view(session, t, current_user)

#     rows = (
#         await session.execute(
#             select(TicketMessage)
#             .where(TicketMessage.ticket_id == ticket_id)
#             .order_by(TicketMessage.created_at.asc())
#             .limit(limit)
#         )
#     ).scalars().all()

#     # Mark inbound messages read
#     dirty = False
#     for m in rows:
#         if m.sender_id != current_user.id and not m.is_read:
#             m.is_read = True
#             dirty = True
#     if dirty:
#         await session.commit()

#     return [
#         {
#             "id": m.id,
#             "ticket_id": m.ticket_id,
#             "sender_id": m.sender_id,
#             "sender_name": m.sender.name if m.sender else None,
#             "sender_role": (
#                 m.sender.role.value
#                 if (m.sender and hasattr(m.sender.role, "value"))
#                 else (str(m.sender.role) if m.sender else None)
#             ),
#             "sender_image": m.sender.profile_image if m.sender else None,
#             "content": m.content,
#             "is_read": m.is_read,
#             "created_at": m.created_at,
#         }
#         for m in rows
#     ]


# @router.post(
#     "/{ticket_id}/messages",
#     response_model=TicketMessageRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def send_message(
#     ticket_id: int,
#     payload: TicketMessageCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     t = await session.get(Ticket, ticket_id)
#     if not t:
#         raise NotFoundError("Ticket not found")
#     await _assert_can_view(session, t, current_user)

#     text = payload.content.strip()
#     if not text:
#         raise ForbiddenError("Message cannot be empty")

#     msg = TicketMessage(
#         ticket_id=ticket_id,
#         sender_id=current_user.id,
#         content=text,
#         is_read=False,
#     )
#     session.add(msg)
#     await session.flush()

#     # Notify the other side of the conversation
#     if current_user.id == t.created_by_id:
#         # Employee → staff side
#         recipients = set()
#         if t.assigned_to_id:
#             recipients.add(t.assigned_to_id)
#         else:
#             rows = (
#                 await session.execute(
#                     select(User.id).where(
#                         User.role.in_(
#                             [UserRole.super_admin, UserRole.hr_admin, UserRole.admin]
#                         ),
#                         User.is_active == True,  # noqa: E712
#                     )
#                 )
#             ).all()
#             recipients.update(row[0] for row in rows)
#         await notify_many(
#             session,
#             user_ids=list(recipients),
#             type_=NotificationType.broadcast,
#             title=f"New message on {t.ticket_no}",
#             body=text[:120],
#             link="/admin",
#             related_id=t.id,
#             actor_id=current_user.id,
#         )
#     else:
#         # Staff → employee
#         await notify_user(
#             session,
#             user_id=t.created_by_id,
#             type_=NotificationType.broadcast,
#             title=f"Reply on ticket {t.ticket_no}",
#             body=text[:120],
#             link="/employee",
#             related_id=t.id,
#             actor_id=current_user.id,
#         )

#     await session.commit()
#     await session.refresh(msg)

#     return {
#         "id": msg.id,
#         "ticket_id": msg.ticket_id,
#         "sender_id": msg.sender_id,
#         "sender_name": current_user.name,
#         "sender_role": (
#             current_user.role.value
#             if hasattr(current_user.role, "value")
#             else str(current_user.role)
#         ),
#         "sender_image": current_user.profile_image,
#         "content": msg.content,
#         "is_read": False,
#         "created_at": msg.created_at,
#     }


# # ---------------------------------------------------------------------------
# # MARK MESSAGES AS READ
# # ---------------------------------------------------------------------------
# @router.post("/{ticket_id}/messages/mark-read")
# async def mark_messages_read(
#     ticket_id: int, session: DbSession, current_user: CurrentUser
# ):
#     t = await session.get(Ticket, ticket_id)
#     if not t:
#         raise NotFoundError("Ticket not found")
#     await _assert_can_view(session, t, current_user)

#     rows = (
#         await session.execute(
#             select(TicketMessage).where(
#                 TicketMessage.ticket_id == ticket_id,
#                 TicketMessage.sender_id != current_user.id,
#                 TicketMessage.is_read == False,  # noqa: E712
#             )
#         )
#     ).scalars().all()

#     for m in rows:
#         m.is_read = True
#     await session.commit()
#     return {"success": True, "marked": len(rows)}






# app/api/v1/endpoints/tickets.py
from datetime import datetime

from fastapi import APIRouter, Query, status
from sqlalchemy import case, func, or_, select

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅
from app.exceptions import ForbiddenError, NotFoundError
from app.models.notification import NotificationType
from app.models.ticket import Ticket, TicketMessage
from app.models.user import User, UserRole
from app.schemas.ticket import (
    TicketCreate,
    TicketListResponse,
    TicketMessageCreate,
    TicketMessageRead,
    TicketRead,
    TicketStats,
    TicketUpdate,
)
from app.services.notification_service import notify_many, notify_role, notify_user

router = APIRouter(prefix="/tickets", tags=["tickets"])

HR_ROLES = (
    UserRole.super_admin,
    UserRole.company_admin,
    UserRole.hr,
    UserRole.hr_admin,
    UserRole.admin,
)


def _is_staff(u) -> bool:
    return u.role in HR_ROLES


async def _next_ticket_no(session, company) -> str:
    """TIC-001, TIC-002, ... scoped per company with company prefix."""
    company_prefix = (company.slug[:3].upper() if company.slug else "GEN")
    count = await session.scalar(
        select(func.count())
        .select_from(Ticket)
        .where(Ticket.company_id == company.id)  # ✅ per-company count
    )
    return f"{company_prefix}-TIC-{(count or 0) + 1:03d}"


async def _message_stats(session, ticket_ids: list[int], current_user_id: int) -> dict:
    """Bulk-fetch message_count and unread_count for a batch of tickets."""
    if not ticket_ids:
        return {}
    rows = (
        await session.execute(
            select(
                TicketMessage.ticket_id,
                func.count().label("total"),
                func.sum(
                    case(
                        (
                            (TicketMessage.is_read == False)  # noqa: E712
                            & (TicketMessage.sender_id != current_user_id),
                            1,
                        ),
                        else_=0,
                    )
                ).label("unread"),
            )
            .where(TicketMessage.ticket_id.in_(ticket_ids))
            .group_by(TicketMessage.ticket_id)
        )
    ).all()
    return {
        tid: {"total": int(total or 0), "unread": int(unread or 0)}
        for tid, total, unread in rows
    }


def _serialize_ticket(t: Ticket, stats: dict | None = None) -> dict:
    stats = stats or {"total": 0, "unread": 0}
    return {
        "id": t.id,
        "company_id": t.company_id,  # ✅
        "ticket_no": t.ticket_no,
        "subject": t.subject,
        "description": t.description,
        "category": t.category,
        "priority": t.priority,
        "status": t.status,
        "created_by_id": t.created_by_id,
        "created_by_name": t.created_by.name if t.created_by else None,
        "created_by_email": t.created_by.email if t.created_by else None,
        "created_by_image": t.created_by.profile_image if t.created_by else None,
        "assigned_to_id": t.assigned_to_id,
        "assigned_to_name": t.assigned_to.name if t.assigned_to else None,
        "assigned_to_image": t.assigned_to.profile_image if t.assigned_to else None,
        "assigned_by_id": t.assigned_by_id,
        "assigned_by_name": t.assigned_by.name if t.assigned_by else None,
        "message_count": stats["total"],
        "unread_count": stats["unread"],
        "created_at": t.created_at,
        "updated_at": t.updated_at,
        "resolved_at": t.resolved_at,
    }


async def _resolve_ticket(session, ticket_id: int, company_id: int) -> Ticket:
    """Fetch ticket scoped to the current company or 404."""
    result = await session.execute(
        select(Ticket).where(
            Ticket.id == ticket_id,
            Ticket.company_id == company_id,  # ✅
        )
    )
    t = result.scalar_one_or_none()
    if not t:
        raise NotFoundError("Ticket not found in your company")
    return t


# ---------------------------------------------------------------------------
# LIST
# ---------------------------------------------------------------------------
@router.get("", response_model=TicketListResponse)
async def list_tickets(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
    status_filter: str | None = Query(None, alias="status"),
    priority_filter: str | None = Query(None, alias="priority"),
    category_filter: str | None = Query(None, alias="category"),
    search: str | None = None,
    limit: int = Query(200, ge=1, le=500),
):
    # ✅ Always filter by company first
    stmt = select(Ticket).where(Ticket.company_id == company.id)

    # Employees can only see their own tickets within the company
    if not _is_staff(current_user):
        stmt = stmt.where(Ticket.created_by_id == current_user.id)

    if status_filter and status_filter != "All":
        stmt = stmt.where(Ticket.status == status_filter)
    if priority_filter and priority_filter != "All":
        stmt = stmt.where(Ticket.priority == priority_filter)
    if category_filter and category_filter != "All":
        stmt = stmt.where(Ticket.category == category_filter)
    if search:
        q = f"%{search.strip()}%"
        stmt = stmt.where(or_(Ticket.subject.like(q), Ticket.ticket_no.like(q)))

    stmt = stmt.order_by(Ticket.created_at.desc()).limit(limit)
    rows = (await session.execute(stmt)).scalars().all()

    stats = await _message_stats(session, [t.id for t in rows], current_user.id)
    items = [_serialize_ticket(t, stats.get(t.id)) for t in rows]

    # ✅ Count with the same filters
    count_stmt = select(func.count()).select_from(Ticket).where(
        Ticket.company_id == company.id
    )
    if not _is_staff(current_user):
        count_stmt = count_stmt.where(Ticket.created_by_id == current_user.id)

    total = await session.scalar(count_stmt)
    return {"total": int(total or len(items)), "items": items}


# ---------------------------------------------------------------------------
# STATS
# ---------------------------------------------------------------------------
@router.get("/stats", response_model=TicketStats)
async def get_stats(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    base_filter = [Ticket.company_id == company.id]  # ✅
    if not _is_staff(current_user):
        base_filter.append(Ticket.created_by_id == current_user.id)

    total = await session.scalar(
        select(func.count()).select_from(Ticket).where(*base_filter)
    )
    rows = (
        await session.execute(
            select(Ticket.status, func.count())
            .where(*base_filter)
            .group_by(Ticket.status)
        )
    ).all()
    by_status = {s: int(c) for s, c in rows}
    return {
        "total": int(total or 0),
        "pending": by_status.get("Pending", 0),
        "in_progress": by_status.get("In Progress", 0),
        "resolved": by_status.get("Resolved", 0),
        "rejected": by_status.get("Rejected", 0),
        "closed": by_status.get("Closed", 0),
    }


# ---------------------------------------------------------------------------
# GET ONE
# ---------------------------------------------------------------------------
@router.get("/{ticket_id}", response_model=TicketRead)
async def get_ticket(
    ticket_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    t = await _resolve_ticket(session, ticket_id, company.id)
    if not _is_staff(current_user) and t.created_by_id != current_user.id:
        raise ForbiddenError("You don't have access to this ticket")
    stats = await _message_stats(session, [t.id], current_user.id)
    return _serialize_ticket(t, stats.get(t.id))


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------
@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    payload: TicketCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    creator = current_user

    # Staff can create on behalf of an employee — but ONLY if that employee
    # belongs to the same company.
    if _is_staff(current_user) and payload.employee_email:
        target_res = await session.execute(
            select(User).where(
                User.email == payload.employee_email.lower().strip(),
                User.company_id == company.id,  # ✅
            )
        )
        target = target_res.scalar_one_or_none()
        if not target:
            raise NotFoundError(
                "Employee not found in your company"
            )
        creator = target

    # Validate assignee belongs to the same company
    if payload.assigned_to_id:
        assignee_res = await session.execute(
            select(User).where(
                User.id == payload.assigned_to_id,
                User.company_id == company.id,  # ✅
            )
        )
        if not assignee_res.scalar_one_or_none():
            raise NotFoundError("Assignee not found in your company")

    ticket = Ticket(
        ticket_no=await _next_ticket_no(session, company),
        subject=payload.subject.strip(),
        description=payload.description.strip(),
        category=payload.category.strip(),
        priority=payload.priority,
        status="Pending",
        created_by_id=creator.id,
        assigned_to_id=payload.assigned_to_id,
        assigned_by_id=current_user.id if payload.assigned_to_id else None,
        company_id=company.id,  # ✅
    )

    session.add(ticket)
    await session.flush()

    # ✅ Notify only HR of THIS company
    await notify_role(
        session,
        roles=[UserRole.hr_admin, UserRole.admin],
        company_id=company.id,  # ✅
        type_=NotificationType.broadcast,
        title=f"New ticket: {ticket.ticket_no}",
        body=f"{creator.name}: {ticket.subject}",
        link="/admin",
        related_id=ticket.id,
        actor_id=creator.id,
    )

    await session.commit()
    await session.refresh(ticket)
    return _serialize_ticket(ticket)


# ---------------------------------------------------------------------------
# UPDATE
# ---------------------------------------------------------------------------
@router.patch("/{ticket_id}", response_model=TicketRead)
async def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    if not _is_staff(current_user):
        raise ForbiddenError("Only HR/Admin can update tickets")

    t = await _resolve_ticket(session, ticket_id, company.id)

    data = payload.model_dump(exclude_unset=True)

    if "status" in data and data["status"]:
        t.status = data["status"]
        if data["status"] in ("Resolved", "Closed"):
            t.resolved_at = datetime.utcnow()
        await notify_user(
            session,
            user_id=t.created_by_id,
            company_id=company.id,  # ✅
            type_=NotificationType.broadcast,
            title=f"Ticket {t.ticket_no} marked {data['status']}",
            body=t.subject,
            link="/employee",
            related_id=t.id,
            actor_id=current_user.id,
        )

    if "priority" in data and data["priority"]:
        t.priority = data["priority"]
    if "category" in data and data["category"]:
        t.category = data["category"]

    if "assigned_to_id" in data:
        # ✅ Validate new assignee is in the same company
        if data["assigned_to_id"]:
            assignee_res = await session.execute(
                select(User).where(
                    User.id == data["assigned_to_id"],
                    User.company_id == company.id,
                )
            )
            if not assignee_res.scalar_one_or_none():
                raise NotFoundError("Assignee not found in your company")

        t.assigned_to_id = data["assigned_to_id"]
        t.assigned_by_id = current_user.id

        if data["assigned_to_id"]:
            await notify_user(
                session,
                user_id=data["assigned_to_id"],
                company_id=company.id,  # ✅
                type_=NotificationType.broadcast,
                title=f"You were assigned ticket {t.ticket_no}",
                body=t.subject,
                link="/admin",
                related_id=t.id,
                actor_id=current_user.id,
            )

    await session.commit()
    await session.refresh(t)
    stats = await _message_stats(session, [t.id], current_user.id)
    return _serialize_ticket(t, stats.get(t.id))


# ---------------------------------------------------------------------------
# MESSAGES — list + send
# ---------------------------------------------------------------------------
@router.get("/{ticket_id}/messages", response_model=list[TicketMessageRead])
async def list_messages(
    ticket_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
    limit: int = Query(300, ge=1, le=1000),
):
    t = await _resolve_ticket(session, ticket_id, company.id)
    if not _is_staff(current_user) and t.created_by_id != current_user.id:
        raise ForbiddenError("You don't have access to this ticket")

    rows = (
        await session.execute(
            select(TicketMessage)
            .where(
                TicketMessage.ticket_id == ticket_id,
                TicketMessage.company_id == company.id,  # ✅
            )
            .order_by(TicketMessage.created_at.asc())
            .limit(limit)
        )
    ).scalars().all()

    # Mark inbound messages read
    dirty = False
    for m in rows:
        if m.sender_id != current_user.id and not m.is_read:
            m.is_read = True
            dirty = True
    if dirty:
        await session.commit()

    return [
        {
            "id": m.id,
            "ticket_id": m.ticket_id,
            "sender_id": m.sender_id,
            "sender_name": m.sender.name if m.sender else None,
            "sender_role": (
                m.sender.role.value
                if (m.sender and hasattr(m.sender.role, "value"))
                else (str(m.sender.role) if m.sender else None)
            ),
            "sender_image": m.sender.profile_image if m.sender else None,
            "content": m.content,
            "is_read": m.is_read,
            "created_at": m.created_at,
        }
        for m in rows
    ]


@router.post(
    "/{ticket_id}/messages",
    response_model=TicketMessageRead,
    status_code=status.HTTP_201_CREATED,
)
async def send_message(
    ticket_id: int,
    payload: TicketMessageCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    t = await _resolve_ticket(session, ticket_id, company.id)
    if not _is_staff(current_user) and t.created_by_id != current_user.id:
        raise ForbiddenError("You don't have access to this ticket")

    text = payload.content.strip()
    if not text:
        raise ForbiddenError("Message cannot be empty")

    msg = TicketMessage(
        ticket_id=ticket_id,
        sender_id=current_user.id,
        content=text,
        is_read=False,
        company_id=company.id,  # ✅
    )
    session.add(msg)
    await session.flush()

    # Notify the other side of the conversation
    if current_user.id == t.created_by_id:
        # Employee → staff side. Only HR/admin of THIS company.
        recipients = set()
        if t.assigned_to_id:
            recipients.add(t.assigned_to_id)
        else:
            rows = (
                await session.execute(
                    select(User.id).where(
                        User.role.in_([UserRole.hr_admin, UserRole.admin]),
                        User.is_active == True,  # noqa: E712
                        User.company_id == company.id,  # ✅
                    )
                )
            ).all()
            recipients.update(row[0] for row in rows)

        await notify_many(
            session,
            user_ids=list(recipients),
            company_id=company.id,  # ✅
            type_=NotificationType.broadcast,
            title=f"New message on {t.ticket_no}",
            body=text[:120],
            link="/admin",
            related_id=t.id,
            actor_id=current_user.id,
        )
    else:
        # Staff → employee
        await notify_user(
            session,
            user_id=t.created_by_id,
            company_id=company.id,  # ✅
            type_=NotificationType.broadcast,
            title=f"Reply on ticket {t.ticket_no}",
            body=text[:120],
            link="/employee",
            related_id=t.id,
            actor_id=current_user.id,
        )

    await session.commit()
    await session.refresh(msg)

    return {
        "id": msg.id,
        "ticket_id": msg.ticket_id,
        "sender_id": msg.sender_id,
        "sender_name": current_user.name,
        "sender_role": (
            current_user.role.value
            if hasattr(current_user.role, "value")
            else str(current_user.role)
        ),
        "sender_image": current_user.profile_image,
        "content": msg.content,
        "is_read": False,
        "created_at": msg.created_at,
    }


# ---------------------------------------------------------------------------
# MARK MESSAGES AS READ
# ---------------------------------------------------------------------------
@router.post("/{ticket_id}/messages/mark-read")
async def mark_messages_read(
    ticket_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    t = await _resolve_ticket(session, ticket_id, company.id)
    if not _is_staff(current_user) and t.created_by_id != current_user.id:
        raise ForbiddenError("You don't have access to this ticket")

    rows = (
        await session.execute(
            select(TicketMessage).where(
                TicketMessage.ticket_id == ticket_id,
                TicketMessage.company_id == company.id,  # ✅
                TicketMessage.sender_id != current_user.id,
                TicketMessage.is_read == False,  # noqa: E712
            )
        )
    ).scalars().all()

    for m in rows:
        m.is_read = True
    await session.commit()
    return {"success": True, "marked": len(rows)}