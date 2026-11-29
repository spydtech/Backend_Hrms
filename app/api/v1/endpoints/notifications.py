# # app/api/v1/endpoints/notifications.py
# from datetime import datetime

# from fastapi import APIRouter, Query, status
# from sqlalchemy import delete, func, select, update

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.notification import Notification, NotificationType
# from app.models.user import UserRole
# from app.schemas.notification import (
#     BroadcastRequest,
#     BroadcastResponse,
#     NotificationListResponse,
#     NotificationRead,
#     NotificationStats,
#     UnreadCountResponse,
# )
# from app.services.notification_service import (
#     notify_all_except,
#     notify_many,
#     notify_role,
# )

# router = APIRouter(prefix="/notifications", tags=["notifications"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _actor_payload(n: Notification) -> dict | None:
#     if not n.actor:
#         return None
#     return {
#         "id": n.actor.id,
#         "name": n.actor.name,
#         "profile_image": n.actor.profile_image,
#     }


# def _serialize(n: Notification) -> dict:
#     return {
#         "id": n.id,
#         "user_id": n.user_id,
#         "actor_id": n.actor_id,
#         "type": n.type,
#         "title": n.title,
#         "body": n.body,
#         "link": n.link,
#         "related_id": n.related_id,
#         "is_read": n.is_read,
#         "read_at": n.read_at,
#         "created_at": n.created_at,
#         "actor": _actor_payload(n),
#     }


# # ---------------------------------------------------------------------------
# # LIST (paginated, filterable)
# # ---------------------------------------------------------------------------
# @router.get("", response_model=NotificationListResponse)
# async def list_my_notifications(
#     session: DbSession,
#     current_user: CurrentUser,
#     limit: int = Query(30, ge=1, le=100),
#     offset: int = Query(0, ge=0),
#     unread_only: bool = False,
#     type_filter: str | None = None,
# ):
#     base = [Notification.user_id == current_user.id]
#     if unread_only:
#         base.append(Notification.is_read == False)  # noqa: E712
#     if type_filter:
#         base.append(Notification.type == type_filter)

#     total = await session.scalar(
#         select(func.count()).select_from(Notification).where(*base)
#     )
#     unread = await session.scalar(
#         select(func.count())
#         .select_from(Notification)
#         .where(
#             Notification.user_id == current_user.id,
#             Notification.is_read == False,  # noqa: E712
#         )
#     )

#     result = await session.execute(
#         select(Notification)
#         .where(*base)
#         .order_by(Notification.created_at.desc(), Notification.id.desc())
#         .limit(limit)
#         .offset(offset)
#     )
#     rows = result.scalars().all()
#     return {
#         "total": int(total or 0),
#         "unread": int(unread or 0),
#         "items": [_serialize(n) for n in rows],
#     }


# # ---------------------------------------------------------------------------
# # UNREAD COUNT (badge)
# # ---------------------------------------------------------------------------
# @router.get("/unread-count", response_model=UnreadCountResponse)
# async def get_unread_count(session: DbSession, current_user: CurrentUser):
#     result = await session.execute(
#         select(Notification.type, func.count())
#         .where(
#             Notification.user_id == current_user.id,
#             Notification.is_read == False,  # noqa: E712
#         )
#         .group_by(Notification.type)
#     )
#     by_type = {t: int(c) for t, c in result.all()}
#     return {"total": sum(by_type.values()), "by_type": by_type}


# # ---------------------------------------------------------------------------
# # STATS (dashboard card)
# # ---------------------------------------------------------------------------
# @router.get("/stats", response_model=NotificationStats)
# async def get_stats(session: DbSession, current_user: CurrentUser):
#     total = await session.scalar(
#         select(func.count())
#         .select_from(Notification)
#         .where(Notification.user_id == current_user.id)
#     )
#     unread = await session.scalar(
#         select(func.count())
#         .select_from(Notification)
#         .where(
#             Notification.user_id == current_user.id,
#             Notification.is_read == False,  # noqa: E712
#         )
#     )
#     by_type_res = await session.execute(
#         select(Notification.type, func.count())
#         .where(Notification.user_id == current_user.id)
#         .group_by(Notification.type)
#     )
#     by_type = {t: int(c) for t, c in by_type_res.all()}
#     return {
#         "total": int(total or 0),
#         "unread": int(unread or 0),
#         "by_type": by_type,
#     }


# # ---------------------------------------------------------------------------
# # MARK ONE AS READ
# # ---------------------------------------------------------------------------
# @router.post("/{notification_id}/read", response_model=NotificationRead)
# async def mark_one_read(
#     notification_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     n = await session.get(Notification, notification_id)
#     if not n or n.user_id != current_user.id:
#         raise NotFoundError("Notification not found")
#     if not n.is_read:
#         n.is_read = True
#         n.read_at = datetime.utcnow()
#         await session.commit()
#         await session.refresh(n)
#     return _serialize(n)


# # ---------------------------------------------------------------------------
# # MARK ALL AS READ
# # ---------------------------------------------------------------------------
# @router.post("/read-all")
# async def mark_all_read(session: DbSession, current_user: CurrentUser):
#     result = await session.execute(
#         update(Notification)
#         .where(
#             Notification.user_id == current_user.id,
#             Notification.is_read == False,  # noqa: E712
#         )
#         .values(is_read=True, read_at=datetime.utcnow())
#     )
#     await session.commit()
#     return {"success": True, "marked": result.rowcount or 0}


# # ---------------------------------------------------------------------------
# # DELETE ONE
# # ---------------------------------------------------------------------------
# @router.delete("/{notification_id}")
# async def delete_notification(
#     notification_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     n = await session.get(Notification, notification_id)
#     if not n or n.user_id != current_user.id:
#         raise NotFoundError("Notification not found")
#     await session.delete(n)
#     await session.commit()
#     return {"success": True}


# # ---------------------------------------------------------------------------
# # CLEAR ALL READ
# # ---------------------------------------------------------------------------
# @router.delete("/clear-read")
# async def clear_read(session: DbSession, current_user: CurrentUser):
#     result = await session.execute(
#         delete(Notification).where(
#             Notification.user_id == current_user.id,
#             Notification.is_read == True,  # noqa: E712
#         )
#     )
#     await session.commit()
#     return {"success": True, "deleted": result.rowcount or 0}


# # ---------------------------------------------------------------------------
# # BROADCAST (HR only)
# # ---------------------------------------------------------------------------
# @router.post(
#     "/broadcast",
#     response_model=BroadcastResponse,
#     status_code=status.HTTP_201_CREATED,
# )
# async def broadcast_notification(
#     payload: BroadcastRequest,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if current_user.role not in HR_ROLES:
#         raise ForbiddenError("Only HR/Admin can send broadcasts")

#     if payload.audience == "all":
#         sent = await notify_all_except(
#             session,
#             exclude_user_id=current_user.id,
#             type_=NotificationType.broadcast,
#             title=payload.title,
#             body=payload.body,
#             link=payload.link,
#             actor_id=current_user.id,
#         )
#     elif payload.audience == "role":
#         if not payload.roles:
#             raise ForbiddenError("`roles` is required when audience='role'")
#         sent = await notify_role(
#             session,
#             roles=payload.roles,
#             type_=NotificationType.broadcast,
#             title=payload.title,
#             body=payload.body,
#             link=payload.link,
#             actor_id=current_user.id,
#         )
#     elif payload.audience == "users":
#         if not payload.user_ids:
#             raise ForbiddenError("`user_ids` is required when audience='users'")
#         sent = await notify_many(
#             session,
#             user_ids=payload.user_ids,
#             type_=NotificationType.broadcast,
#             title=payload.title,
#             body=payload.body,
#             link=payload.link,
#             actor_id=current_user.id,
#         )
#     else:
#         raise ForbiddenError(f"Unknown audience '{payload.audience}'")

#     await session.commit()
#     return {"success": True, "sent_to": sent}






# app/api/v1/endpoints/notifications.py
from datetime import datetime

from fastapi import APIRouter, Query, status
from sqlalchemy import delete, func, select, update

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅ Added
from app.exceptions import ForbiddenError, NotFoundError
from app.models.notification import Notification, NotificationType
from app.models.user import User, UserRole
from app.schemas.notification import (
    BroadcastRequest,
    BroadcastResponse,
    NotificationListResponse,
    NotificationRead,
    NotificationStats,
    UnreadCountResponse,
)
from app.services.notification_service import notify_many, notify_role

router = APIRouter(prefix="/notifications", tags=["notifications"])

HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


def _actor_payload(n: Notification) -> dict | None:
    if not n.actor:
        return None
    return {
        "id": n.actor.id,
        "name": n.actor.name,
        "profile_image": n.actor.profile_image,
    }


def _serialize(n: Notification) -> dict:
    return {
        "id": n.id,
        "company_id": n.company_id,  # ✅
        "user_id": n.user_id,
        "actor_id": n.actor_id,
        "type": n.type,
        "title": n.title,
        "body": n.body,
        "link": n.link,
        "related_id": n.related_id,
        "is_read": n.is_read,
        "read_at": n.read_at,
        "created_at": n.created_at,
        "actor": _actor_payload(n),
    }


# ---------------------------------------------------------------------------
# LIST (paginated, filterable) — user-scoped (each user only sees their own)
# ---------------------------------------------------------------------------
@router.get("", response_model=NotificationListResponse)
async def list_my_notifications(
    session: DbSession,
    current_user: CurrentUser,
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0),
    unread_only: bool = False,
    type_filter: str | None = None,
):
    base = [Notification.user_id == current_user.id]
    if unread_only:
        base.append(Notification.is_read == False)  # noqa: E712
    if type_filter:
        base.append(Notification.type == type_filter)

    total = await session.scalar(
        select(func.count()).select_from(Notification).where(*base)
    )
    unread = await session.scalar(
        select(func.count())
        .select_from(Notification)
        .where(
            Notification.user_id == current_user.id,
            Notification.is_read == False,  # noqa: E712
        )
    )

    result = await session.execute(
        select(Notification)
        .where(*base)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .limit(limit)
        .offset(offset)
    )
    rows = result.scalars().all()
    return {
        "total": int(total or 0),
        "unread": int(unread or 0),
        "items": [_serialize(n) for n in rows],
    }


# ---------------------------------------------------------------------------
# UNREAD COUNT (badge)
# ---------------------------------------------------------------------------
@router.get("/unread-count", response_model=UnreadCountResponse)
async def get_unread_count(session: DbSession, current_user: CurrentUser):
    result = await session.execute(
        select(Notification.type, func.count())
        .where(
            Notification.user_id == current_user.id,
            Notification.is_read == False,  # noqa: E712
        )
        .group_by(Notification.type)
    )
    by_type = {t: int(c) for t, c in result.all()}
    return {"total": sum(by_type.values()), "by_type": by_type}


# ---------------------------------------------------------------------------
# STATS (dashboard card)
# ---------------------------------------------------------------------------
@router.get("/stats", response_model=NotificationStats)
async def get_stats(session: DbSession, current_user: CurrentUser):
    total = await session.scalar(
        select(func.count())
        .select_from(Notification)
        .where(Notification.user_id == current_user.id)
    )
    unread = await session.scalar(
        select(func.count())
        .select_from(Notification)
        .where(
            Notification.user_id == current_user.id,
            Notification.is_read == False,  # noqa: E712
        )
    )
    by_type_res = await session.execute(
        select(Notification.type, func.count())
        .where(Notification.user_id == current_user.id)
        .group_by(Notification.type)
    )
    by_type = {t: int(c) for t, c in by_type_res.all()}
    return {
        "total": int(total or 0),
        "unread": int(unread or 0),
        "by_type": by_type,
    }


# ---------------------------------------------------------------------------
# MARK ONE AS READ
# ---------------------------------------------------------------------------
@router.post("/{notification_id}/read", response_model=NotificationRead)
async def mark_one_read(
    notification_id: int,
    session: DbSession,
    current_user: CurrentUser,
):
    n = await session.get(Notification, notification_id)
    if not n or n.user_id != current_user.id:
        raise NotFoundError("Notification not found")
    if not n.is_read:
        n.is_read = True
        n.read_at = datetime.utcnow()
        await session.commit()
        await session.refresh(n)
    return _serialize(n)


# ---------------------------------------------------------------------------
# MARK ALL AS READ
# ---------------------------------------------------------------------------
@router.post("/read-all")
async def mark_all_read(session: DbSession, current_user: CurrentUser):
    result = await session.execute(
        update(Notification)
        .where(
            Notification.user_id == current_user.id,
            Notification.is_read == False,  # noqa: E712
        )
        .values(is_read=True, read_at=datetime.utcnow())
    )
    await session.commit()
    return {"success": True, "marked": result.rowcount or 0}


# ---------------------------------------------------------------------------
# DELETE ONE
# ---------------------------------------------------------------------------
@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: int,
    session: DbSession,
    current_user: CurrentUser,
):
    n = await session.get(Notification, notification_id)
    if not n or n.user_id != current_user.id:
        raise NotFoundError("Notification not found")
    await session.delete(n)
    await session.commit()
    return {"success": True}


# ---------------------------------------------------------------------------
# CLEAR ALL READ
# ---------------------------------------------------------------------------
@router.delete("/clear-read")
async def clear_read(session: DbSession, current_user: CurrentUser):
    result = await session.execute(
        delete(Notification).where(
            Notification.user_id == current_user.id,
            Notification.is_read == True,  # noqa: E712
        )
    )
    await session.commit()
    return {"success": True, "deleted": result.rowcount or 0}


# ---------------------------------------------------------------------------
# BROADCAST (HR only) — scoped to active company
# ---------------------------------------------------------------------------
@router.post(
    "/broadcast",
    response_model=BroadcastResponse,
    status_code=status.HTTP_201_CREATED,
)
async def broadcast_notification(
    payload: BroadcastRequest,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅ Enforces active company
):
    if current_user.role not in HR_ROLES:
        raise ForbiddenError("Only HR/Admin can send broadcasts")

    if payload.audience == "all":
        # ✅ Only send to users in the current company
        result = await session.execute(
            select(User.id).where(
                User.is_active == True,  # noqa: E712
                User.company_id == company.id,
            )
        )
        user_ids = [r[0] for r in result.all()]
        sent = await notify_many(
            session,
            user_ids=user_ids,
            company_id=company.id,
            type_=NotificationType.broadcast,
            title=payload.title,
            body=payload.body,
            link=payload.link,
            actor_id=current_user.id,
        )

    elif payload.audience == "role":
        if not payload.roles:
            raise ForbiddenError("`roles` is required when audience='role'")
        sent = await notify_role(
            session,
            roles=payload.roles,
            company_id=company.id,  # ✅
            type_=NotificationType.broadcast,
            title=payload.title,
            body=payload.body,
            link=payload.link,
            actor_id=current_user.id,
        )

    elif payload.audience == "users":
        if not payload.user_ids:
            raise ForbiddenError("`user_ids` is required when audience='users'")

        # ✅ Validate every target user is in the current company
        valid_res = await session.execute(
            select(User.id).where(
                User.id.in_(payload.user_ids),
                User.company_id == company.id,
            )
        )
        valid_ids = {r[0] for r in valid_res.all()}
        rejected = [uid for uid in payload.user_ids if uid not in valid_ids]
        if rejected:
            raise ForbiddenError(
                f"Users {rejected} do not belong to your company"
            )

        sent = await notify_many(
            session,
            user_ids=list(valid_ids),
            company_id=company.id,  # ✅
            type_=NotificationType.broadcast,
            title=payload.title,
            body=payload.body,
            link=payload.link,
            actor_id=current_user.id,
        )

    else:
        raise ForbiddenError(f"Unknown audience '{payload.audience}'")

    await session.commit()
    return {"success": True, "sent_to": sent}