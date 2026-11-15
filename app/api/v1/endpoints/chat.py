# # app/api/v1/endpoints/chat.py
# import os
# import shutil
# import uuid
# from pathlib import Path

# from fastapi import (
#     APIRouter,
#     File,
#     Form,
#     HTTPException,
#     Request,
#     UploadFile,
#     status,
# )
# from sqlalchemy import and_, func, or_, select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.chat import ChatMessage
# from app.models.user import User
# from app.schemas.chat import (
#     ChatConversationRead,
#     ChatMessageRead,
#     ChatUserRead,
#     UnreadCountRead,
# )

# router = APIRouter(prefix="/chat", tags=["chat"])

# UPLOAD_DIR = Path("uploads/chat")
# UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB
# BLOCKED_EXTENSIONS = {".exe", ".bat", ".cmd", ".msi", ".dll", ".so", ".scr"}


# # ---------------------------------------------------------------------------
# # Contacts — everyone except me
# # ---------------------------------------------------------------------------
# @router.get("/contacts", response_model=list[ChatUserRead])
# async def get_chat_contacts(session: DbSession, current_user: CurrentUser):
#     """All other users I can DM. Any role ↔ any role."""
#     result = await session.execute(
#         select(User)
#         .where(User.id != current_user.id, User.is_active == True)  # noqa: E712
#         .order_by(User.name)
#     )
#     users = result.scalars().all()
#     return [
#         {
#             "id": u.id,
#             "name": u.name,
#             "role": u.role.value if hasattr(u.role, "value") else str(u.role),
#             "employee_id": u.employee_id,
#             "profile_image": u.profile_image,
#             "online": False,  # TODO: presence tracking later
#         }
#         for u in users
#     ]


# # ---------------------------------------------------------------------------
# # History between me and another user
# # ---------------------------------------------------------------------------
# @router.get("/history/{other_user_id}", response_model=list[ChatMessageRead])
# async def get_chat_history(
#     other_user_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     limit: int = 200,
#     before_id: int | None = None,
# ):
#     """
#     Messages between current user and other_user_id, oldest-first.
#     Marks inbound messages as read as a side effect.
#     `before_id` enables pagination (fetch older messages).
#     """
#     if other_user_id == current_user.id:
#         raise ForbiddenError("Cannot open a chat with yourself")

#     other = await session.get(User, other_user_id)
#     if not other:
#         raise NotFoundError("User not found")

#     stmt = (
#         select(ChatMessage)
#         .where(
#             or_(
#                 and_(
#                     ChatMessage.sender_id == current_user.id,
#                     ChatMessage.receiver_id == other_user_id,
#                 ),
#                 and_(
#                     ChatMessage.sender_id == other_user_id,
#                     ChatMessage.receiver_id == current_user.id,
#                 ),
#             )
#         )
#         .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
#     )
#     if before_id is not None:
#         stmt = stmt.where(ChatMessage.id < before_id)
#     stmt = stmt.limit(max(1, min(limit, 500)))

#     rows = (await session.execute(stmt)).scalars().all()
#     # Reverse so UI gets chronological order
#     rows = list(reversed(rows))

#     # Mark inbound unread messages as read
#     dirty = False
#     for msg in rows:
#         if msg.receiver_id == current_user.id and not msg.is_read:
#             msg.is_read = True
#             dirty = True
#     if dirty:
#         await session.commit()

#     return rows


# # ---------------------------------------------------------------------------
# # Explicit mark-as-read (frontend may call this when tab gains focus)
# # ---------------------------------------------------------------------------
# @router.post("/mark-read/{other_user_id}")
# async def mark_conversation_read(
#     other_user_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     result = await session.execute(
#         select(ChatMessage).where(
#             ChatMessage.sender_id == other_user_id,
#             ChatMessage.receiver_id == current_user.id,
#             ChatMessage.is_read == False,  # noqa: E712
#         )
#     )
#     rows = result.scalars().all()
#     for msg in rows:
#         msg.is_read = True
#     await session.commit()
#     return {"success": True, "marked": len(rows)}


# # ---------------------------------------------------------------------------
# # Send a message (text and/or file)
# # ---------------------------------------------------------------------------
# @router.post(
#     "/send",
#     response_model=ChatMessageRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def send_message(
#     request: Request,
#     session: DbSession,
#     current_user: CurrentUser,
#     receiver_id: int = Form(...),
#     content: str | None = Form(None),
#     file: UploadFile | None = File(None),
# ):
#     if receiver_id == current_user.id:
#         raise ForbiddenError("Cannot send a message to yourself")

#     receiver = await session.get(User, receiver_id)
#     if not receiver:
#         raise NotFoundError("Receiver not found")

#     text = (content or "").strip() or None
#     if not text and not file:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Message must have either text or a file",
#         )

#     file_url = file_name = file_type = None

#     if file:
#         ext = Path(file.filename or "").suffix.lower()
#         if ext in BLOCKED_EXTENSIONS:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail=f"File type '{ext}' is not allowed",
#             )

#         unique_filename = f"{uuid.uuid4().hex}{ext}"
#         dest = UPLOAD_DIR / unique_filename

#         # Stream to disk while counting bytes so we can enforce the cap
#         size = 0
#         try:
#             with dest.open("wb") as buffer:
#                 while chunk := await file.read(1024 * 1024):  # 1 MB chunks
#                     size += len(chunk)
#                     if size > MAX_FILE_SIZE:
#                         buffer.close()
#                         dest.unlink(missing_ok=True)
#                         raise HTTPException(
#                             status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
#                             detail=f"File exceeds {MAX_FILE_SIZE // (1024 * 1024)} MB limit",
#                         )
#                     buffer.write(chunk)
#         except HTTPException:
#             raise
#         except Exception as exc:
#             dest.unlink(missing_ok=True)
#             raise HTTPException(
#                 status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#                 detail=f"File upload failed: {exc}",
#             )
#         finally:
#             await file.close()

#         # Absolute URL so the frontend doesn't need to know the backend host
#         base = str(request.base_url).rstrip("/")
#         file_url = f"{base}/uploads/chat/{unique_filename}"
#         file_name = file.filename
#         file_type = file.content_type

#     msg = ChatMessage(
#         sender_id=current_user.id,
#         receiver_id=receiver_id,
#         content=text,
#         file_url=file_url,
#         file_name=file_name,
#         file_type=file_type,
#         is_read=False,
#     )
#     session.add(msg)
#     await session.commit()
#     await session.refresh(msg)
#     return msg


# # ---------------------------------------------------------------------------
# # Unread total (badge in the sidebar)
# # ---------------------------------------------------------------------------
# @router.get("/unread-count", response_model=UnreadCountRead)
# async def get_unread_count(session: DbSession, current_user: CurrentUser):
#     result = await session.execute(
#         select(ChatMessage.sender_id, func.count())
#         .where(
#             ChatMessage.receiver_id == current_user.id,
#             ChatMessage.is_read == False,  # noqa: E712
#         )
#         .group_by(ChatMessage.sender_id)
#     )
#     by_sender = {sender_id: int(cnt) for sender_id, cnt in result.all()}
#     return {"total": sum(by_sender.values()), "by_sender": by_sender}


# # ---------------------------------------------------------------------------
# # Conversations — one row per contact, newest first
# # ---------------------------------------------------------------------------
# @router.get("/conversations", response_model=list[ChatConversationRead])
# async def list_conversations(session: DbSession, current_user: CurrentUser):
#     me = current_user.id

#     # Latest message per counterparty (in-memory reduce — fine for HRMS volume)
#     result = await session.execute(
#         select(ChatMessage)
#         .where(or_(ChatMessage.sender_id == me, ChatMessage.receiver_id == me))
#         .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
#     )
#     latest: dict[int, ChatMessage] = {}
#     for m in result.scalars().all():
#         other = m.receiver_id if m.sender_id == me else m.sender_id
#         latest.setdefault(other, m)

#     if not latest:
#         return []

#     users = {
#         u.id: u
#         for u in (
#             await session.execute(
#                 select(User).where(User.id.in_(list(latest.keys())))
#             )
#         )
#         .scalars()
#         .all()
#     }

#     unread = await session.execute(
#         select(ChatMessage.sender_id, func.count())
#         .where(
#             ChatMessage.receiver_id == me,
#             ChatMessage.is_read == False,  # noqa: E712
#         )
#         .group_by(ChatMessage.sender_id)
#     )
#     unread_map = {sid: int(cnt) for sid, cnt in unread.all()}

#     out = []
#     for other_id, msg in latest.items():
#         u = users.get(other_id)
#         if not u:
#             continue
#         preview = msg.content or (
#             f"📎 {msg.file_name}" if msg.file_name else "(no content)"
#         )
#         out.append(
#             {
#                 "user_id": u.id,
#                 "name": u.name,
#                 "role": u.role.value if hasattr(u.role, "value") else str(u.role),
#                 "profile_image": u.profile_image,
#                 "last_message": preview,
#                 "last_message_at": msg.created_at,
#                 "last_message_sender_id": msg.sender_id,
#                 "unread_count": unread_map.get(other_id, 0),
#             }
#         )

#     out.sort(key=lambda r: r["last_message_at"], reverse=True)
#     return out





# app/api/v1/endpoints/chat.py
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from app.models.notification import NotificationType
from app.services.notification_service import notify_user

from fastapi import (
    APIRouter,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from sqlalchemy import and_, func, or_, select

from app.api.deps import CurrentUser, DbSession
from app.exceptions import ForbiddenError, NotFoundError
from app.models.chat import ChatMessage, ChatPresence
from app.models.user import User
from app.schemas.chat import (
    ChatConversationRead,
    ChatMessageRead,
    ChatUserRead,
    UnreadCountRead,
)

router = APIRouter(prefix="/chat", tags=["chat"])

UPLOAD_DIR = Path("uploads/chat")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB
BLOCKED_EXTENSIONS = {".exe", ".bat", ".cmd", ".msi", ".dll", ".so", ".scr"}
ONLINE_THRESHOLD_SECONDS = 120


async def _touch_presence(session, user_id: int) -> None:
    now = datetime.utcnow()
    presence = await session.get(ChatPresence, user_id)
    if presence:
        presence.last_seen_at = now
    else:
        session.add(ChatPresence(user_id=user_id, last_seen_at=now))
    await session.commit()


@router.get("/contacts", response_model=list[ChatUserRead])
async def get_chat_contacts(session: DbSession, current_user: CurrentUser):
    result = await session.execute(
        select(User)
        .where(User.id != current_user.id, User.is_active == True)  # noqa: E712
        .order_by(User.name)
    )
    users = result.scalars().all()
    if not users:
        return []

    user_ids = [u.id for u in users]
    presence_res = await session.execute(
        select(ChatPresence).where(ChatPresence.user_id.in_(user_ids))
    )
    presence_map = {
        p.user_id: p.last_seen_at for p in presence_res.scalars().all()
    }

    threshold = datetime.utcnow() - timedelta(seconds=ONLINE_THRESHOLD_SECONDS)

    return [
        {
            "id": u.id,
            "name": u.name,
            "role": u.role.value if hasattr(u.role, "value") else str(u.role),
            "employee_id": u.employee_id,
            "profile_image": u.profile_image,
            "online": bool(
                presence_map.get(u.id) and presence_map[u.id] >= threshold
            ),
        }
        for u in users
    ]


@router.post("/heartbeat")
async def heartbeat(session: DbSession, current_user: CurrentUser):
    await _touch_presence(session, current_user.id)
    return {"success": True}


@router.get("/history/{other_user_id}", response_model=list[ChatMessageRead])
async def get_chat_history(
    other_user_id: int,
    session: DbSession,
    current_user: CurrentUser,
    limit: int = 200,
    before_id: int | None = None,
):
    if other_user_id == current_user.id:
        raise ForbiddenError("Cannot open a chat with yourself")

    other = await session.get(User, other_user_id)
    if not other:
        raise NotFoundError("User not found")

    stmt = (
        select(ChatMessage)
        .where(
            or_(
                and_(
                    ChatMessage.sender_id == current_user.id,
                    ChatMessage.receiver_id == other_user_id,
                ),
                and_(
                    ChatMessage.sender_id == other_user_id,
                    ChatMessage.receiver_id == current_user.id,
                ),
            )
        )
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
    )
    if before_id is not None:
        stmt = stmt.where(ChatMessage.id < before_id)
    stmt = stmt.limit(max(1, min(limit, 500)))

    rows = (await session.execute(stmt)).scalars().all()
    rows = list(reversed(rows))

    dirty = False
    for msg in rows:
        if msg.receiver_id == current_user.id and not msg.is_read:
            msg.is_read = True
            dirty = True
    if dirty:
        await session.commit()

    return rows


@router.post("/mark-read/{other_user_id}")
async def mark_conversation_read(
    other_user_id: int,
    session: DbSession,
    current_user: CurrentUser,
):
    result = await session.execute(
        select(ChatMessage).where(
            ChatMessage.sender_id == other_user_id,
            ChatMessage.receiver_id == current_user.id,
            ChatMessage.is_read == False,  # noqa: E712
        )
    )
    rows = result.scalars().all()
    for msg in rows:
        msg.is_read = True
    await session.commit()
    return {"success": True, "marked": len(rows)}


@router.post(
    "/send",
    response_model=ChatMessageRead,
    status_code=status.HTTP_201_CREATED,
)
async def send_message(
    request: Request,
    session: DbSession,
    current_user: CurrentUser,
    receiver_id: int = Form(...),
    content: str | None = Form(None),
    file: UploadFile | None = File(None),
):
    if receiver_id == current_user.id:
        raise ForbiddenError("Cannot send a message to yourself")

    receiver = await session.get(User, receiver_id)
    if not receiver:
        raise NotFoundError("Receiver not found")

    text = (content or "").strip() or None
    if not text and not file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message must have either text or a file",
        )

    file_url = file_name = file_type = None

    if file:
        ext = Path(file.filename or "").suffix.lower()
        if ext in BLOCKED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type '{ext}' is not allowed",
            )

        unique_filename = f"{uuid.uuid4().hex}{ext}"
        dest = UPLOAD_DIR / unique_filename

        size = 0
        try:
            with dest.open("wb") as buffer:
                while chunk := await file.read(1024 * 1024):
                    size += len(chunk)
                    if size > MAX_FILE_SIZE:
                        buffer.close()
                        dest.unlink(missing_ok=True)
                        raise HTTPException(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail=(
                                f"File exceeds "
                                f"{MAX_FILE_SIZE // (1024 * 1024)} MB limit"
                            ),
                        )
                    buffer.write(chunk)
        except HTTPException:
            raise
        except Exception as exc:
            dest.unlink(missing_ok=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"File upload failed: {exc}",
            )
        finally:
            await file.close()

        base = str(request.base_url).rstrip("/")
        file_url = f"{base}/uploads/chat/{unique_filename}"
        file_name = file.filename
        file_type = file.content_type

    # msg = ChatMessage(
    #     sender_id=current_user.id,
    #     receiver_id=receiver_id,
    #     content=text,
    #     file_url=file_url,
    #     file_name=file_name,
    #     file_type=file_type,
    #     is_read=False,
    # )
    # session.add(msg)
    # await session.commit()
    # await session.refresh(msg)
    # return msg
    msg = ChatMessage(
        sender_id=current_user.id,
        receiver_id=receiver_id,
        content=text,
        file_url=file_url,
        file_name=file_name,
        file_type=file_type,
        is_read=False,
    )
    session.add(msg)
    await session.flush()

    await notify_user(
        session,
        user_id=receiver_id,
        type_=NotificationType.chat_message,
        title=f"New message from {current_user.name}",
        body=(text[:120] if text else f"📎 {file.filename if file else 'Attachment'}"),
        link=f"/chat/{current_user.id}",
        related_id=msg.id,
        actor_id=current_user.id,
    )

    await session.commit()
    await session.refresh(msg)
    return msg

@router.get("/unread-count", response_model=UnreadCountRead)
async def get_unread_count(session: DbSession, current_user: CurrentUser):
    result = await session.execute(
        select(ChatMessage.sender_id, func.count())
        .where(
            ChatMessage.receiver_id == current_user.id,
            ChatMessage.is_read == False,  # noqa: E712
        )
        .group_by(ChatMessage.sender_id)
    )
    by_sender = {sender_id: int(cnt) for sender_id, cnt in result.all()}
    return {"total": sum(by_sender.values()), "by_sender": by_sender}


@router.get("/conversations", response_model=list[ChatConversationRead])
async def list_conversations(session: DbSession, current_user: CurrentUser):
    me = current_user.id

    result = await session.execute(
        select(ChatMessage)
        .where(or_(ChatMessage.sender_id == me, ChatMessage.receiver_id == me))
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
    )
    latest: dict[int, ChatMessage] = {}
    for m in result.scalars().all():
        other = m.receiver_id if m.sender_id == me else m.sender_id
        latest.setdefault(other, m)

    if not latest:
        return []

    users = {
        u.id: u
        for u in (
            await session.execute(
                select(User).where(User.id.in_(list(latest.keys())))
            )
        )
        .scalars()
        .all()
    }

    unread = await session.execute(
        select(ChatMessage.sender_id, func.count())
        .where(
            ChatMessage.receiver_id == me,
            ChatMessage.is_read == False,  # noqa: E712
        )
        .group_by(ChatMessage.sender_id)
    )
    unread_map = {sid: int(cnt) for sid, cnt in unread.all()}

    out = []
    for other_id, msg in latest.items():
        u = users.get(other_id)
        if not u:
            continue
        preview = msg.content or (
            f"📎 {msg.file_name}" if msg.file_name else "(no content)"
        )
        out.append(
            {
                "user_id": u.id,
                "name": u.name,
                "role": (
                    u.role.value if hasattr(u.role, "value") else str(u.role)
                ),
                "profile_image": u.profile_image,
                "last_message": preview,
                "last_message_at": msg.created_at,
                "last_message_sender_id": msg.sender_id,
                "unread_count": unread_map.get(other_id, 0),
            }
        )

    out.sort(key=lambda r: r["last_message_at"], reverse=True)
    return out