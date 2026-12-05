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





# # app/api/v1/endpoints/chat.py
# import uuid
# from datetime import datetime, timedelta
# from pathlib import Path
# from app.models.notification import NotificationType
# from app.services.notification_service import notify_user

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
# from app.models.chat import ChatMessage, ChatPresence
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
# ONLINE_THRESHOLD_SECONDS = 120


# async def _touch_presence(session, user_id: int) -> None:
#     now = datetime.utcnow()
#     presence = await session.get(ChatPresence, user_id)
#     if presence:
#         presence.last_seen_at = now
#     else:
#         session.add(ChatPresence(user_id=user_id, last_seen_at=now))
#     await session.commit()


# @router.get("/contacts", response_model=list[ChatUserRead])
# async def get_chat_contacts(session: DbSession, current_user: CurrentUser):
#     result = await session.execute(
#         select(User)
#         .where(User.id != current_user.id, User.is_active == True)  # noqa: E712
#         .order_by(User.name)
#     )
#     users = result.scalars().all()
#     if not users:
#         return []

#     user_ids = [u.id for u in users]
#     presence_res = await session.execute(
#         select(ChatPresence).where(ChatPresence.user_id.in_(user_ids))
#     )
#     presence_map = {
#         p.user_id: p.last_seen_at for p in presence_res.scalars().all()
#     }

#     threshold = datetime.utcnow() - timedelta(seconds=ONLINE_THRESHOLD_SECONDS)

#     return [
#         {
#             "id": u.id,
#             "name": u.name,
#             "role": u.role.value if hasattr(u.role, "value") else str(u.role),
#             "employee_id": u.employee_id,
#             "profile_image": u.profile_image,
#             "online": bool(
#                 presence_map.get(u.id) and presence_map[u.id] >= threshold
#             ),
#         }
#         for u in users
#     ]


# @router.post("/heartbeat")
# async def heartbeat(session: DbSession, current_user: CurrentUser):
#     await _touch_presence(session, current_user.id)
#     return {"success": True}


# @router.get("/history/{other_user_id}", response_model=list[ChatMessageRead])
# async def get_chat_history(
#     other_user_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     limit: int = 200,
#     before_id: int | None = None,
# ):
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
#     rows = list(reversed(rows))

#     dirty = False
#     for msg in rows:
#         if msg.receiver_id == current_user.id and not msg.is_read:
#             msg.is_read = True
#             dirty = True
#     if dirty:
#         await session.commit()

#     return rows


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

#         size = 0
#         try:
#             with dest.open("wb") as buffer:
#                 while chunk := await file.read(1024 * 1024):
#                     size += len(chunk)
#                     if size > MAX_FILE_SIZE:
#                         buffer.close()
#                         dest.unlink(missing_ok=True)
#                         raise HTTPException(
#                             status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
#                             detail=(
#                                 f"File exceeds "
#                                 f"{MAX_FILE_SIZE // (1024 * 1024)} MB limit"
#                             ),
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

#         base = str(request.base_url).rstrip("/")
#         file_url = f"{base}/uploads/chat/{unique_filename}"
#         file_name = file.filename
#         file_type = file.content_type

#     # msg = ChatMessage(
#     #     sender_id=current_user.id,
#     #     receiver_id=receiver_id,
#     #     content=text,
#     #     file_url=file_url,
#     #     file_name=file_name,
#     #     file_type=file_type,
#     #     is_read=False,
#     # )
#     # session.add(msg)
#     # await session.commit()
#     # await session.refresh(msg)
#     # return msg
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
#     await session.flush()

#     await notify_user(
#         session,
#         user_id=receiver_id,
#         type_=NotificationType.chat_message,
#         title=f"New message from {current_user.name}",
#         body=(text[:120] if text else f"📎 {file.filename if file else 'Attachment'}"),
#         link=f"/chat/{current_user.id}",
#         related_id=msg.id,
#         actor_id=current_user.id,
#     )

#     await session.commit()
#     await session.refresh(msg)
#     return msg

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


# @router.get("/conversations", response_model=list[ChatConversationRead])
# async def list_conversations(session: DbSession, current_user: CurrentUser):
#     me = current_user.id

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
#                 "role": (
#                     u.role.value if hasattr(u.role, "value") else str(u.role)
#                 ),
#                 "profile_image": u.profile_image,
#                 "last_message": preview,
#                 "last_message_at": msg.created_at,
#                 "last_message_sender_id": msg.sender_id,
#                 "unread_count": unread_map.get(other_id, 0),
#             }
#         )

#     out.sort(key=lambda r: r["last_message_at"], reverse=True)
#     return out





# # app/api/v1/endpoints/chat.py
# import uuid
# from datetime import datetime, timedelta
# from pathlib import Path
# from app.models.notification import NotificationType
# from app.services.notification_service import notify_user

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

# from app.api.deps import CurrentUser, DbSession, CurrentCompany
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.chat import ChatMessage, ChatPresence
# from app.models.user import User, UserRole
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
# ONLINE_THRESHOLD_SECONDS = 120


# async def _touch_presence(session, user_id: int) -> None:
#     now = datetime.utcnow()
#     presence = await session.get(ChatPresence, user_id)
#     if presence:
#         presence.last_seen_at = now
#     else:
#         session.add(ChatPresence(user_id=user_id, last_seen_at=now))
#     await session.commit()


# @router.get("/contacts", response_model=list[ChatUserRead])
# async def get_chat_contacts(
#     session: DbSession, 
#     current_user: CurrentUser,
#     company: CurrentCompany  # 👈 Force active company context
# ):
#     # ✅ Strictly filter by company_id and ensure they are actual employees
#     stmt = select(User).where(
#         User.id != current_user.id, 
#         User.is_active == True,
#         User.company_id == company.id,
#         User.employee_id.isnot(None) # Only show users with an employee ID
#     ).order_by(User.name)
    
#     result = await session.execute(stmt)
#     users = result.scalars().all()
#     if not users:
#         return []

#     user_ids = [u.id for u in users]
#     presence_res = await session.execute(
#         select(ChatPresence).where(ChatPresence.user_id.in_(user_ids))
#     )
#     presence_map = {
#         p.user_id: p.last_seen_at for p in presence_res.scalars().all()
#     }

#     threshold = datetime.utcnow() - timedelta(seconds=ONLINE_THRESHOLD_SECONDS)

#     return [
#         {
#             "id": u.id,
#             "name": u.name,
#             "role": u.role.value if hasattr(u.role, "value") else str(u.role),
#             "employee_id": u.employee_id,
#             "profile_image": u.profile_image,
#             "online": bool(
#                 presence_map.get(u.id) and presence_map[u.id] >= threshold
#             ),
#         }
#         for u in users
#     ]


# @router.post("/heartbeat")
# async def heartbeat(session: DbSession, current_user: CurrentUser):
#     await _touch_presence(session, current_user.id)
#     return {"success": True}


# @router.get("/history/{other_user_id}", response_model=list[ChatMessageRead])
# async def get_chat_history(
#     other_user_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # 👈 Force active company context
#     limit: int = 200,
#     before_id: int | None = None,
# ):
#     if other_user_id == current_user.id:
#         raise ForbiddenError("Cannot open a chat with yourself")

#     other = await session.get(User, other_user_id)
#     if not other:
#         raise NotFoundError("User not found")
        
#     # ✅ Strict check
#     if other.company_id != company.id:
#         raise ForbiddenError("Cannot chat with users outside your company")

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
#     rows = list(reversed(rows))

#     dirty = False
#     for msg in rows:
#         if msg.receiver_id == current_user.id and not msg.is_read:
#             msg.is_read = True
#             dirty = True
#     if dirty:
#         await session.commit()

#     return rows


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


# @router.post(
#     "/send",
#     response_model=ChatMessageRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def send_message(
#     request: Request,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # 👈 Force active company context
#     receiver_id: int = Form(...),
#     content: str | None = Form(None),
#     file: UploadFile | None = File(None),
# ):
#     if receiver_id == current_user.id:
#         raise ForbiddenError("Cannot send a message to yourself")

#     receiver = await session.get(User, receiver_id)
#     if not receiver:
#         raise NotFoundError("Receiver not found")
        
#     # ✅ Strict check
#     if receiver.company_id != company.id:
#         raise ForbiddenError("Cannot send messages to users outside your company")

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

#         size = 0
#         try:
#             with dest.open("wb") as buffer:
#                 while chunk := await file.read(1024 * 1024):
#                     size += len(chunk)
#                     if size > MAX_FILE_SIZE:
#                         buffer.close()
#                         dest.unlink(missing_ok=True)
#                         raise HTTPException(
#                             status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
#                             detail=(
#                                 f"File exceeds "
#                                 f"{MAX_FILE_SIZE // (1024 * 1024)} MB limit"
#                             ),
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
#     await session.flush()

#     await notify_user(
#         session,
#         user_id=receiver_id,
#         type_=NotificationType.chat_message,
#         title=f"New message from {current_user.name}",
#         body=(text[:120] if text else f"📎 {file.filename if file else 'Attachment'}"),
#         link=f"/chat/{current_user.id}",
#         related_id=msg.id,
#         actor_id=current_user.id,
#     )

#     await session.commit()
#     await session.refresh(msg)
#     return msg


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


# @router.get("/conversations", response_model=list[ChatConversationRead])
# async def list_conversations(
#     session: DbSession, 
#     current_user: CurrentUser,
#     company: CurrentCompany  # 👈 Force active company context
# ):
#     me = current_user.id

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

#     # ✅ Strict check
#     user_stmt = select(User).where(
#         User.id.in_(list(latest.keys())),
#         User.company_id == company.id
#     )
        
#     users = {
#         u.id: u
#         for u in (await session.execute(user_stmt)).scalars().all()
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
#                 "role": (
#                     u.role.value if hasattr(u.role, "value") else str(u.role)
#                 ),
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
from typing import List

from app.models.notification import NotificationType
from app.services.notification_service import notify_user

from fastapi import (
    APIRouter, File, Form, HTTPException, Request, UploadFile, status,
)
from sqlalchemy import and_, func, or_, select, delete

from app.api.deps import CurrentUser, DbSession, CurrentCompany
from app.exceptions import ForbiddenError, NotFoundError
from app.models.chat import (
    CallLog, ChatGroup, ChatGroupMember, ChatMessage, ChatPresence,
)
from app.models.user import User
from app.schemas.chat import (
    CallLogCreate, CallLogRead,
    ChatConversationRead, ChatGroupCreate, ChatGroupRead,
    ChatGroupUpdateMembers, ChatMessageRead, ChatUserRead, UnreadCountRead,
)

router = APIRouter(prefix="/chat", tags=["chat"])

UPLOAD_DIR = Path("uploads/chat")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 20 * 1024 * 1024
BLOCKED_EXTENSIONS = {".exe", ".bat", ".cmd", ".msi", ".dll", ".so", ".scr"}
ONLINE_THRESHOLD_SECONDS = 120


# ── helpers ────────────────────────────────────────────
async def _touch_presence(session, user_id: int) -> None:
    now = datetime.utcnow()
    presence = await session.get(ChatPresence, user_id)
    if presence:
        presence.last_seen_at = now
    else:
        session.add(ChatPresence(user_id=user_id, last_seen_at=now))
    await session.commit()


async def _user_in_company(session, user_id: int, company_id: int) -> User | None:
    stmt = select(User).where(User.id == user_id, User.company_id == company_id)
    return (await session.execute(stmt)).scalar_one_or_none()


# ── Contacts / heartbeat / unread ─────────────────────
@router.get("/contacts", response_model=list[ChatUserRead])
async def get_chat_contacts(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    stmt = select(User).where(
        User.id != current_user.id,
        User.is_active == True,  # noqa: E712
        User.company_id == company.id,
        User.employee_id.isnot(None),
    ).order_by(User.name)

    users = (await session.execute(stmt)).scalars().all()
    if not users:
        return []

    user_ids = [u.id for u in users]
    presence_res = await session.execute(
        select(ChatPresence).where(ChatPresence.user_id.in_(user_ids))
    )
    presence_map = {p.user_id: p.last_seen_at for p in presence_res.scalars().all()}
    threshold = datetime.utcnow() - timedelta(seconds=ONLINE_THRESHOLD_SECONDS)

    return [
        {
            "id": u.id,
            "name": u.name,
            "role": u.role.value if hasattr(u.role, "value") else str(u.role),
            "employee_id": u.employee_id,
            "profile_image": u.profile_image,
            "online": bool(presence_map.get(u.id) and presence_map[u.id] >= threshold),
        }
        for u in users
    ]


@router.post("/heartbeat")
async def heartbeat(session: DbSession, current_user: CurrentUser):
    await _touch_presence(session, current_user.id)
    return {"success": True}


@router.get("/unread-count", response_model=UnreadCountRead)
async def get_unread_count(session: DbSession, current_user: CurrentUser):
    dm = await session.execute(
        select(ChatMessage.sender_id, func.count())
        .where(
            ChatMessage.receiver_id == current_user.id,
            ChatMessage.is_read == False,  # noqa: E712
            ChatMessage.group_id.is_(None),
        )
        .group_by(ChatMessage.sender_id)
    )
    by_sender = {sid: int(c) for sid, c in dm.all()}

    group_unread = await session.execute(
        select(ChatMessage.group_id, func.count())
        .join(ChatGroupMember, ChatGroupMember.group_id == ChatMessage.group_id)
        .where(
            ChatGroupMember.user_id == current_user.id,
            ChatMessage.is_read == False,  # noqa: E712
            ChatMessage.sender_id != current_user.id,
        )
        .group_by(ChatMessage.group_id)
    )
    for gid, cnt in group_unread.all():
        # store group unread under negative gid so the client can tell them apart
        by_sender[-(gid or 0)] = int(cnt)

    return {"total": sum(by_sender.values()), "by_sender": by_sender}


# ── DM history / mark read / send ─────────────────────
@router.get("/history/{other_user_id}", response_model=list[ChatMessageRead])
async def get_chat_history(
    other_user_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
    limit: int = 200,
    before_id: int | None = None,
):
    if other_user_id == current_user.id:
        raise ForbiddenError("Cannot open a chat with yourself")
    other = await session.get(User, other_user_id)
    if not other:
        raise NotFoundError("User not found")
    if other.company_id != company.id:
        raise ForbiddenError("Cannot chat with users outside your company")

    stmt = (
        select(ChatMessage)
        .where(
            ChatMessage.group_id.is_(None),
            or_(
                and_(ChatMessage.sender_id == current_user.id,
                     ChatMessage.receiver_id == other_user_id),
                and_(ChatMessage.sender_id == other_user_id,
                     ChatMessage.receiver_id == current_user.id),
            ),
        )
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
    )
    if before_id is not None:
        stmt = stmt.where(ChatMessage.id < before_id)
    stmt = stmt.limit(max(1, min(limit, 500)))
    rows = list(reversed((await session.execute(stmt)).scalars().all()))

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
    other_user_id: int, session: DbSession, current_user: CurrentUser,
    company: CurrentCompany,
):
    if other_user_id == current_user.id:
        raise ForbiddenError("Cannot mark your own conversation as read")
    other = await _user_in_company(session, other_user_id, company.id)
    if not other:
        raise NotFoundError("User not found")

    result = await session.execute(
        select(ChatMessage).where(
            ChatMessage.sender_id == other_user_id,
            ChatMessage.receiver_id == current_user.id,
            ChatMessage.is_read == False,  # noqa: E712
            ChatMessage.group_id.is_(None),
        )
    )
    rows = result.scalars().all()
    for msg in rows:
        msg.is_read = True
    await session.commit()
    return {"success": True, "marked": len(rows)}


async def _save_upload(file: UploadFile, request: Request):
    ext = Path(file.filename or "").suffix.lower()
    if ext in BLOCKED_EXTENSIONS:
        raise HTTPException(400, f"File type '{ext}' is not allowed")
    unique = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_DIR / unique

    size = 0
    try:
        with dest.open("wb") as buffer:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_FILE_SIZE:
                    buffer.close()
                    dest.unlink(missing_ok=True)
                    raise HTTPException(413, "File exceeds 20 MB limit")
                buffer.write(chunk)
    except HTTPException:
        raise
    except Exception as exc:
        dest.unlink(missing_ok=True)
        raise HTTPException(500, f"File upload failed: {exc}")
    finally:
        await file.close()

    base = str(request.base_url).rstrip("/")
    return {
        "file_url": f"{base}/uploads/chat/{unique}",
        "file_name": file.filename,
        "file_type": file.content_type,
    }


@router.post("/send", response_model=ChatMessageRead, status_code=status.HTTP_201_CREATED)
async def send_message(
    request: Request,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
    receiver_id: int | None = Form(None),
    group_id: int | None = Form(None),
    content: str | None = Form(None),
    file: UploadFile | None = File(None),
):
    if not receiver_id and not group_id:
        raise HTTPException(400, "Must specify receiver_id or group_id")

    text = (content or "").strip() or None
    if not text and not file:
        raise HTTPException(400, "Message must have text or file")

    file_info = {"file_url": None, "file_name": None, "file_type": None}
    if file:
        file_info = await _save_upload(file, request)

    if group_id:
        member = (await session.execute(
            select(ChatGroupMember).where(
                ChatGroupMember.group_id == group_id,
                ChatGroupMember.user_id == current_user.id,
            )
        )).scalar_one_or_none()
        if not member:
            raise ForbiddenError("You are not a member of this group")

        msg = ChatMessage(
            sender_id=current_user.id,
            group_id=group_id,
            content=text,
            **file_info,
            is_read=False,
        )
        session.add(msg)
        await session.flush()

        members = (await session.execute(
            select(ChatGroupMember).where(
                ChatGroupMember.group_id == group_id,
                ChatGroupMember.user_id != current_user.id,
            )
        )).scalars().all()
        for m in members:
            await notify_user(
                session,
                user_id=m.user_id,
                type_=NotificationType.chat_message,
                title=f"New message in group from {current_user.name}",
                body=(text[:120] if text else f"📎 {file.filename if file else 'Attachment'}"),
                link=f"/chat/group/{group_id}",
                related_id=msg.id,
                actor_id=current_user.id,
            )
    else:
        if receiver_id == current_user.id:
            raise ForbiddenError("Cannot send a message to yourself")
        receiver = await session.get(User, receiver_id)
        if not receiver:
            raise NotFoundError("Receiver not found")
        if receiver.company_id != company.id:
            raise ForbiddenError("Cannot send messages to users outside your company")

        msg = ChatMessage(
            sender_id=current_user.id,
            receiver_id=receiver_id,
            content=text,
            **file_info,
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


# ── Unified conversations (DMs + groups) ──────────────
@router.get("/conversations", response_model=list[ChatConversationRead])
async def list_conversations(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    me = current_user.id

    # DMs
    dm_rows = (await session.execute(
        select(ChatMessage)
        .where(
            ChatMessage.group_id.is_(None),
            or_(ChatMessage.sender_id == me, ChatMessage.receiver_id == me),
        )
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
    )).scalars().all()

    latest_dm: dict[int, ChatMessage] = {}
    for m in dm_rows:
        other = m.receiver_id if m.sender_id == me else m.sender_id
        if other is None:
            continue
        latest_dm.setdefault(other, m)

    # Groups
    my_group_ids = [g for (g,) in (await session.execute(
        select(ChatGroupMember.group_id).where(ChatGroupMember.user_id == me)
    )).all()]

    group_rows = []
    if my_group_ids:
        group_rows = (await session.execute(
            select(ChatMessage)
            .where(ChatMessage.group_id.in_(my_group_ids))
            .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
        )).scalars().all()

    latest_group: dict[int, ChatMessage] = {}
    for m in group_rows:
        if m.group_id is None:
            continue
        latest_group.setdefault(m.group_id, m)

    if not latest_dm and not latest_group:
        return []

    # DM users
    users = {}
    if latest_dm:
        user_ids = list(latest_dm.keys())
        users = {
            u.id: u
            for u in (await session.execute(
                select(User).where(
                    User.id.in_(user_ids),
                    User.company_id == company.id,
                )
            )).scalars().all()
        }

    # Group details
    groups = {}
    group_member_count = {}
    if latest_group:
        gids = list(latest_group.keys())
        groups = {
            g.id: g
            for g in (await session.execute(
                select(ChatGroup).where(ChatGroup.id.in_(gids))
            )).scalars().all()
        }
        for gid, cnt in (await session.execute(
            select(ChatGroupMember.group_id, func.count())
            .where(ChatGroupMember.group_id.in_(gids))
            .group_by(ChatGroupMember.group_id)
        )).all():
            group_member_count[gid] = int(cnt)

    # Unread counts
    unread_dm = {sid: int(c) for sid, c in (await session.execute(
        select(ChatMessage.sender_id, func.count())
        .where(
            ChatMessage.receiver_id == me,
            ChatMessage.is_read == False,  # noqa: E712
            ChatMessage.group_id.is_(None),
        )
        .group_by(ChatMessage.sender_id)
    )).all()}

    unread_group = {gid: int(c) for gid, c in (await session.execute(
        select(ChatMessage.group_id, func.count())
        .where(
            ChatMessage.group_id.in_(my_group_ids or [0]),
            ChatMessage.is_read == False,  # noqa: E712
            ChatMessage.sender_id != me,
        )
        .group_by(ChatMessage.group_id)
    )).all()}

    out: list[ChatConversationRead] = []

    for other_id, msg in latest_dm.items():
        u = users.get(other_id)
        if not u:
            continue
        preview = msg.content or (f"📎 {msg.file_name}" if msg.file_name else "(no content)")
        out.append(ChatConversationRead(
            kind="dm",
            user_id=u.id,
            name=u.name,
            role=(u.role.value if hasattr(u.role, "value") else str(u.role)),
            profile_image=u.profile_image,
            last_message=preview,
            last_message_at=msg.created_at,
            last_message_sender_id=msg.sender_id,
            unread_count=unread_dm.get(other_id, 0),
        ))

    for gid, msg in latest_group.items():
        g = groups.get(gid)
        if not g:
            continue
        preview = msg.content or (f"📎 {msg.file_name}" if msg.file_name else "(no content)")
        out.append(ChatConversationRead(
            kind="group",
            group_id=g.id,
            name=g.name,
            role=f"{group_member_count.get(gid, 0)} members",
            profile_image=g.avatar_url,
            last_message=preview,
            last_message_at=msg.created_at,
            last_message_sender_id=msg.sender_id,
            unread_count=unread_group.get(gid, 0),
            member_count=group_member_count.get(gid, 0),
        ))

    out.sort(key=lambda r: r.last_message_at, reverse=True)
    return out


# ── Groups: CRUD ──────────────────────────────────────
def _to_group_read(group: ChatGroup) -> ChatGroupRead:
    members = []
    for m in group.members:
        if not m.user:
            continue
        members.append({
            "user_id": m.user.id,
            "name": m.user.name,
            "role": m.user.role.value if hasattr(m.user.role, "value") else str(m.user.role),
            "profile_image": m.user.profile_image,
            "is_admin": m.is_admin,
        })
    return ChatGroupRead(
        id=group.id,
        name=group.name,
        description=group.description,
        avatar_url=group.avatar_url,
        created_by=group.created_by,
        created_at=group.created_at,
        members=members,
    )


@router.post("/groups", response_model=ChatGroupRead, status_code=status.HTTP_201_CREATED)
async def create_group(
    payload: ChatGroupCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    # Verify every member belongs to the same company
    if payload.member_ids:
        rows = (await session.execute(
            select(User.id).where(
                User.id.in_(payload.member_ids),
                User.company_id == company.id,
            )
        )).scalars().all()
        if len(rows) != len(set(payload.member_ids)):
            raise ForbiddenError("One or more members are outside your company")

    group = ChatGroup(
        name=payload.name.strip(),
        description=(payload.description or "").strip() or None,
        created_by=current_user.id,
    )
    session.add(group)
    await session.flush()

    # creator + members (deduplicated)
    member_ids = list({current_user.id, *payload.member_ids})
    for uid in member_ids:
        session.add(ChatGroupMember(
            group_id=group.id,
            user_id=uid,
            is_admin=(uid == current_user.id),
        ))

    await session.commit()
    await session.refresh(group)
    return _to_group_read(group)


@router.get("/groups", response_model=list[ChatGroupRead])
async def list_my_groups(session: DbSession, current_user: CurrentUser):
    gids = [g for (g,) in (await session.execute(
        select(ChatGroupMember.group_id).where(ChatGroupMember.user_id == current_user.id)
    )).all()]
    if not gids:
        return []
    groups = (await session.execute(
        select(ChatGroup).where(ChatGroup.id.in_(gids))
    )).scalars().all()
    return [_to_group_read(g) for g in groups]


@router.get("/groups/{group_id}", response_model=ChatGroupRead)
async def get_group(group_id: int, session: DbSession, current_user: CurrentUser):
    member = (await session.execute(
        select(ChatGroupMember).where(
            ChatGroupMember.group_id == group_id,
            ChatGroupMember.user_id == current_user.id,
        )
    )).scalar_one_or_none()
    if not member:
        raise ForbiddenError("Not a member of this group")
    group = await session.get(ChatGroup, group_id)
    if not group:
        raise NotFoundError("Group not found")
    return _to_group_read(group)


@router.patch("/groups/{group_id}/members", response_model=ChatGroupRead)
async def update_group_members(
    group_id: int,
    payload: ChatGroupUpdateMembers,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    admin = (await session.execute(
        select(ChatGroupMember).where(
            ChatGroupMember.group_id == group_id,
            ChatGroupMember.user_id == current_user.id,
            ChatGroupMember.is_admin == True,  # noqa: E712
        )
    )).scalar_one_or_none()
    if not admin:
        raise ForbiddenError("Only group admins can update members")

    if payload.add_ids:
        rows = (await session.execute(
            select(User.id).where(
                User.id.in_(payload.add_ids),
                User.company_id == company.id,
            )
        )).scalars().all()
        if len(rows) != len(set(payload.add_ids)):
            raise ForbiddenError("One or more new members are outside your company")
        existing = {m.user_id for m in (await session.execute(
            select(ChatGroupMember).where(ChatGroupMember.group_id == group_id)
        )).scalars().all()}
        for uid in payload.add_ids:
            if uid in existing:
                continue
            session.add(ChatGroupMember(group_id=group_id, user_id=uid, is_admin=False))

    if payload.remove_ids:
        await session.execute(
            delete(ChatGroupMember).where(
                ChatGroupMember.group_id == group_id,
                ChatGroupMember.user_id.in_(payload.remove_ids),
                ChatGroupMember.user_id != current_user.id,  # can't remove self here
            )
        )

    await session.commit()
    group = await session.get(ChatGroup, group_id)
    return _to_group_read(group)


@router.get("/groups/{group_id}/history", response_model=list[ChatMessageRead])
async def get_group_history(
    group_id: int,
    session: DbSession,
    current_user: CurrentUser,
    limit: int = 200,
    before_id: int | None = None,
):
    member = (await session.execute(
        select(ChatGroupMember).where(
            ChatGroupMember.group_id == group_id,
            ChatGroupMember.user_id == current_user.id,
        )
    )).scalar_one_or_none()
    if not member:
        raise ForbiddenError("Not a member of this group")

    stmt = (
        select(ChatMessage)
        .where(ChatMessage.group_id == group_id)
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
    )
    if before_id is not None:
        stmt = stmt.where(ChatMessage.id < before_id)
    stmt = stmt.limit(max(1, min(limit, 500)))
    rows = list(reversed((await session.execute(stmt)).scalars().all()))

    # Mark as read
    dirty = False
    for msg in rows:
        if msg.sender_id != current_user.id and not msg.is_read:
            msg.is_read = True
            dirty = True
    if dirty:
        await session.commit()
    return rows


@router.delete("/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(group_id: int, session: DbSession, current_user: CurrentUser):
    group = await session.get(ChatGroup, group_id)
    if not group:
        raise NotFoundError("Group not found")
    if group.created_by != current_user.id:
        raise ForbiddenError("Only the creator can delete this group")
    await session.delete(group)
    await session.commit()
    return


# ── Call logs ─────────────────────────────────────────
@router.post("/calls", response_model=CallLogRead, status_code=status.HTTP_201_CREATED)
async def log_call(
    payload: CallLogCreate,
    session: DbSession,
    current_user: CurrentUser,
):
    now = datetime.utcnow()
    log = CallLog(
        owner_id=current_user.id,
        peer_user_id=payload.peer_user_id,
        group_id=payload.group_id,
        call_type=payload.call_type,
        direction=payload.direction,
        outcome=payload.outcome,
        duration_sec=payload.duration_sec,
        started_at=now,
        ended_at=now,
    )
    session.add(log)
    await session.commit()
    await session.refresh(log)
    return log


@router.get("/calls", response_model=list[CallLogRead])
async def list_call_logs(
    session: DbSession,
    current_user: CurrentUser,
    limit: int = 100,
):
    stmt = (
        select(CallLog)
        .where(CallLog.owner_id == current_user.id)
        .order_by(CallLog.started_at.desc())
        .limit(max(1, min(limit, 500)))
    )
    return (await session.execute(stmt)).scalars().all()