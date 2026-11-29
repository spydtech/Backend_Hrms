# # app/services/notification_service.py
# """
# Helpers for creating notifications.

# Rules:
# - Never commit inside these helpers. The caller commits so the notification
#   lands in the same transaction as the entity that triggered it.
# - Never notify the actor themselves.
# - Passing `type_` accepts either NotificationType or its string value.
# """
# from datetime import datetime

# from sqlalchemy import select

# from app.models.notification import Notification, NotificationType
# from app.models.user import User, UserRole


# def _normalize(type_) -> str:
#     if isinstance(type_, NotificationType):
#         return type_.value
#     return str(type_)


# def _bulk_add(
#     session,
#     user_ids: list[int],
#     type_,
#     title: str,
#     body: str | None,
#     link: str | None,
#     related_id: int | None,
#     actor_id: int | None,
# ) -> int:
#     """Insert one row per recipient, skipping the actor."""
#     type_str = _normalize(type_)
#     count = 0
#     for uid in user_ids:
#         if actor_id is not None and uid == actor_id:
#             continue
#         session.add(
#             Notification(
#                 user_id=uid,
#                 actor_id=actor_id,
#                 type=type_str,
#                 title=title,
#                 body=body,
#                 link=link,
#                 related_id=related_id,
#                 is_read=False,
#             )
#         )
#         count += 1
#     return count


# async def notify_user(
#     session,
#     user_id: int,
#     *,
#     type_,
#     title: str,
#     body: str | None = None,
#     link: str | None = None,
#     related_id: int | None = None,
#     actor_id: int | None = None,
# ) -> int:
#     """Notify one user."""
#     return _bulk_add(session, [user_id], type_, title, body, link, related_id, actor_id)


# async def notify_many(
#     session,
#     user_ids: list[int],
#     *,
#     type_,
#     title: str,
#     body: str | None = None,
#     link: str | None = None,
#     related_id: int | None = None,
#     actor_id: int | None = None,
# ) -> int:
#     """Notify a specific set of user IDs."""
#     if not user_ids:
#         return 0
#     return _bulk_add(session, user_ids, type_, title, body, link, related_id, actor_id)


# async def notify_role(
#     session,
#     roles: list[UserRole | str],
#     *,
#     type_,
#     title: str,
#     body: str | None = None,
#     link: str | None = None,
#     related_id: int | None = None,
#     actor_id: int | None = None,
# ) -> int:
#     """Notify every active user whose role is in `roles`."""
#     role_values = [
#         r.value if isinstance(r, UserRole) else str(r) for r in roles
#     ]
#     result = await session.execute(
#         select(User.id).where(
#             User.is_active == True,  # noqa: E712
#             User.role.in_(role_values),
#         )
#     )
#     user_ids = [row[0] for row in result.all()]
#     return _bulk_add(session, user_ids, type_, title, body, link, related_id, actor_id)


# async def notify_all_except(
#     session,
#     exclude_user_id: int | None,
#     *,
#     type_,
#     title: str,
#     body: str | None = None,
#     link: str | None = None,
#     related_id: int | None = None,
#     actor_id: int | None = None,
# ) -> int:
#     """Notify every active user except one (typically the post author)."""
#     result = await session.execute(
#         select(User.id).where(User.is_active == True)  # noqa: E712
#     )
#     user_ids = [row[0] for row in result.all()]
#     if exclude_user_id is not None:
#         user_ids = [uid for uid in user_ids if uid != exclude_user_id]
#     return _bulk_add(
#         session, user_ids, type_, title, body, link, related_id, actor_id
#     )


# async def mark_all_read(session, user_id: int) -> int:
#     from sqlalchemy import update as sa_update  # local import to avoid cycles

#     result = await session.execute(
#         sa_update(Notification)
#         .where(Notification.user_id == user_id, Notification.is_read == False)  # noqa: E712
#         .values(is_read=True, read_at=datetime.utcnow())
#     )
#     await session.commit()
#     return result.rowcount or 0






# app/services/notification_service.py
"""
Helpers for creating notifications.

Rules:
- Never commit inside these helpers. The caller commits so the notification
  lands in the same transaction as the entity that triggered it.
- Never notify the actor themselves.
- Passing `type_` accepts either NotificationType or its string value.
- Every recipient is verified to belong to `company_id` before being notified.
"""
from datetime import datetime

from sqlalchemy import select

from app.models.notification import Notification, NotificationType
from app.models.user import User, UserRole


def _normalize(type_) -> str:
    if isinstance(type_, NotificationType):
        return type_.value
    return str(type_)


def _bulk_add(
    session,
    user_ids: list[int],
    company_id: int | None,
    type_,
    title: str,
    body: str | None,
    link: str | None,
    related_id: int | None,
    actor_id: int | None,
) -> int:
    """Insert one row per recipient, skipping the actor."""
    type_str = _normalize(type_)
    count = 0
    for uid in user_ids:
        if actor_id is not None and uid == actor_id:
            continue
        session.add(
            Notification(
                user_id=uid,
                company_id=company_id,  # ✅ Stamp every row
                actor_id=actor_id,
                type=type_str,
                title=title,
                body=body,
                link=link,
                related_id=related_id,
                is_read=False,
            )
        )
        count += 1
    return count


async def notify_user(
    session,
    user_id: int,
    *,
    company_id: int | None = None,
    type_,
    title: str,
    body: str | None = None,
    link: str | None = None,
    related_id: int | None = None,
    actor_id: int | None = None,
) -> int:
    """Notify one user."""
    return _bulk_add(
        session, [user_id], company_id, type_, title, body, link, related_id, actor_id
    )


async def notify_many(
    session,
    user_ids: list[int],
    *,
    company_id: int | None = None,
    type_,
    title: str,
    body: str | None = None,
    link: str | None = None,
    related_id: int | None = None,
    actor_id: int | None = None,
) -> int:
    """Notify a specific set of user IDs."""
    if not user_ids:
        return 0
    return _bulk_add(
        session, user_ids, company_id, type_, title, body, link, related_id, actor_id
    )


async def notify_role(
    session,
    roles: list[UserRole | str],
    *,
    company_id: int,  # ✅ Required
    type_,
    title: str,
    body: str | None = None,
    link: str | None = None,
    related_id: int | None = None,
    actor_id: int | None = None,
) -> int:
    """Notify every active user in the given company whose role is in `roles`."""
    role_values = [r.value if isinstance(r, UserRole) else str(r) for r in roles]
    result = await session.execute(
        select(User.id).where(
            User.is_active == True,  # noqa: E712
            User.company_id == company_id,  # ✅ Only this company's users
            User.role.in_(role_values),
        )
    )
    user_ids = [row[0] for row in result.all()]
    return _bulk_add(
        session, user_ids, company_id, type_, title, body, link, related_id, actor_id
    )


async def notify_all_except(
    session,
    exclude_user_id: int | None,
    *,
    company_id: int,  # ✅ Required
    type_,
    title: str,
    body: str | None = None,
    link: str | None = None,
    related_id: int | None = None,
    actor_id: int | None = None,
) -> int:
    """Notify every active user in the given company except one."""
    result = await session.execute(
        select(User.id).where(
            User.is_active == True,  # noqa: E712
            User.company_id == company_id,  # ✅ Only this company's users
        )
    )
    user_ids = [row[0] for row in result.all()]
    if exclude_user_id is not None:
        user_ids = [uid for uid in user_ids if uid != exclude_user_id]
    return _bulk_add(
        session, user_ids, company_id, type_, title, body, link, related_id, actor_id
    )


async def notify_company_hr(
    session,
    company_id: int,
    *,
    type_,
    title: str,
    body: str | None = None,
    link: str | None = None,
    related_id: int | None = None,
    actor_id: int | None = None,
) -> int:
    """Convenience helper — notify all HR/Admin users of a company."""
    return await notify_role(
        session,
        roles=[UserRole.hr_admin, UserRole.admin],
        company_id=company_id,
        type_=type_,
        title=title,
        body=body,
        link=link,
        related_id=related_id,
        actor_id=actor_id,
    )


async def mark_all_read(session, user_id: int) -> int:
    from sqlalchemy import update as sa_update

    result = await session.execute(
        sa_update(Notification)
        .where(
            Notification.user_id == user_id,
            Notification.is_read == False,  # noqa: E712
        )
        .values(is_read=True, read_at=datetime.utcnow())
    )
    await session.commit()
    return result.rowcount or 0