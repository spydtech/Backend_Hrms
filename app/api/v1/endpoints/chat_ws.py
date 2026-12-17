# # app/api/v1/endpoints/chat_ws.py
# """
# WebRTC signaling over WebSocket with pending-offer tracking.

# Client connects to: ws://<host>/api/v1/chat/ws/{user_id}?token=<jwt>

# Messages are JSON:
#     { "type": "offer" | "answer" | "ice" | "reject" | "end",
#       "to": <int>, "from": <int> (server-injected), ... }
# """
# import json
# import logging

# import jwt  # PyJWT — matches app.core.security
# from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

# from app.core.config import settings

# logger = logging.getLogger(__name__)

# router = APIRouter(prefix="/chat", tags=["chat"])


# def _verify_token(token: str) -> int | None:
#     try:
#         payload = jwt.decode(
#             token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
#         )
#         sub = payload.get("sub")
#         return int(sub) if sub is not None else None
#     except (jwt.PyJWTError, ValueError, TypeError):
#         return None


# class ConnectionManager:
#     """Maps user_id → list of live WebSockets + tracks pending offers."""

#     def __init__(self) -> None:
#         # user_id → list of sockets
#         self.active: dict[int, list[WebSocket]] = {}
#         # target_user_id → set of caller_ids waiting for an answer
#         self.pending_offers: dict[int, set[int]] = {}

#     async def connect(self, user_id: int, ws: WebSocket) -> None:
#         await ws.accept()
#         self.active.setdefault(user_id, []).append(ws)
#         logger.info(
#             "WS connected user=%s sockets=%s",
#             user_id,
#             len(self.active[user_id]),
#         )

#     def disconnect(self, user_id: int, ws: WebSocket) -> None:
#         conns = self.active.get(user_id, [])
#         if ws in conns:
#             conns.remove(ws)
#         if not conns:
#             self.active.pop(user_id, None)
#         logger.info("WS disconnected user=%s", user_id)

#     def is_online(self, user_id: int) -> bool:
#         return bool(self.active.get(user_id))

#     async def send_to(self, user_id: int, message: dict) -> bool:
#         conns = self.active.get(user_id, [])
#         if not conns:
#             return False
#         ok = False
#         for ws in list(conns):
#             try:
#                 await ws.send_text(json.dumps(message))
#                 ok = True
#             except Exception as exc:
#                 logger.warning("WS send to %s failed: %s", user_id, exc)
#         return ok

#     # ---- pending offer tracking ----

#     def add_pending(self, target_id: int, caller_id: int) -> None:
#         self.pending_offers.setdefault(target_id, set()).add(caller_id)

#     def clear_pending_both(self, a: int, b: int) -> None:
#         """Clear pending in both directions between a and b."""
#         s = self.pending_offers.get(a)
#         if s:
#             s.discard(b)
#             if not s:
#                 self.pending_offers.pop(a, None)
#         s = self.pending_offers.get(b)
#         if s:
#             s.discard(a)
#             if not s:
#                 self.pending_offers.pop(b, None)

#     def pop_pending_for_target(self, target_id: int) -> list[int]:
#         return list(self.pending_offers.pop(target_id, set()))

#     async def handle_disconnect(self, user_id: int, ws: WebSocket) -> None:
#         """Called when a socket closes. Notifies callers if user is fully offline."""
#         self.disconnect(user_id, ws)
#         if user_id in self.active:
#             # User still has other live sockets — stay online
#             return
#         # User is fully offline — notify any callers waiting for an answer
#         callers = self.pop_pending_for_target(user_id)
#         if callers:
#             logger.info(
#                 "User %s went offline; notifying %d pending caller(s)",
#                 user_id,
#                 len(callers),
#             )
#         for caller_id in callers:
#             await self.send_to(
#                 caller_id,
#                 {
#                     "type": "end",
#                     "from": user_id,
#                     "reason": "peer-disconnected",
#                 },
#             )


# manager = ConnectionManager()


# @router.websocket("/ws/{user_id}")
# async def chat_signaling_ws(
#     websocket: WebSocket,
#     user_id: int,
#     token: str = Query(...),
# ):
#     authed_id = _verify_token(token)
#     if authed_id is None or authed_id != user_id:
#         await websocket.close(code=1008)
#         return

#     await manager.connect(user_id, websocket)
#     try:
#         while True:
#             raw = await websocket.receive_text()
#             try:
#                 data = json.loads(raw)
#             except json.JSONDecodeError:
#                 continue

#             target = data.get("to")
#             msg_type = data.get("type")
#             if not target or not msg_type:
#                 continue

#             target_id = int(target)
#             data["from"] = user_id
#             logger.debug(
#                 "WS relay from=%s to=%s type=%s",
#                 user_id,
#                 target_id,
#                 msg_type,
#             )

#             delivered = await manager.send_to(target_id, data)

#             if msg_type == "offer":
#                 if delivered:
#                     manager.add_pending(target_id, user_id)
#                 else:
#                     # Peer offline — caller gets explicit rejection
#                     await manager.send_to(
#                         user_id,
#                         {"type": "unavailable", "from": target_id},
#                     )
#             elif msg_type in ("answer", "reject", "end"):
#                 manager.clear_pending_both(user_id, target_id)

#     except WebSocketDisconnect:
#         pass
#     except Exception as exc:
#         logger.exception("WS error user=%s: %s", user_id, exc)
#     finally:
#         await manager.handle_disconnect(user_id, websocket)





# # app/api/v1/endpoints/chat_ws.py
# """
# WebRTC signaling over WebSocket with pending-offer tracking.
# """
# import json
# import logging

# import jwt  # PyJWT — matches app.core.security
# from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect
# from sqlalchemy import select

# from app.core.config import settings
# from app.db.session import SessionLocal
# from app.models.user import User

# logger = logging.getLogger(__name__)

# router = APIRouter(prefix="/chat", tags=["chat"])


# def _verify_token(token: str) -> int | None:
#     try:
#         payload = jwt.decode(
#             token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
#         )
#         sub = payload.get("sub")
#         return int(sub) if sub is not None else None
#     except (jwt.PyJWTError, ValueError, TypeError):
#         return None


# class ConnectionManager:
#     """Maps user_id → list of live WebSockets + tracks pending offers."""

#     def __init__(self) -> None:
#         self.active: dict[int, list[WebSocket]] = {}
#         self.pending_offers: dict[int, set[int]] = {}

#     async def connect(self, user_id: int, ws: WebSocket) -> None:
#         await ws.accept()
#         self.active.setdefault(user_id, []).append(ws)
#         logger.info("WS connected user=%s sockets=%s", user_id, len(self.active[user_id]))

#     def disconnect(self, user_id: int, ws: WebSocket) -> None:
#         conns = self.active.get(user_id, [])
#         if ws in conns:
#             conns.remove(ws)
#         if not conns:
#             self.active.pop(user_id, None)
#         logger.info("WS disconnected user=%s", user_id)

#     async def send_to(self, user_id: int, message: dict) -> bool:
#         conns = self.active.get(user_id, [])
#         if not conns:
#             return False
#         ok = False
#         for ws in list(conns):
#             try:
#                 await ws.send_text(json.dumps(message))
#                 ok = True
#             except Exception as exc:
#                 logger.warning("WS send to %s failed: %s", user_id, exc)
#         return ok

#     def add_pending(self, target_id: int, caller_id: int) -> None:
#         self.pending_offers.setdefault(target_id, set()).add(caller_id)

#     def clear_pending_both(self, a: int, b: int) -> None:
#         s = self.pending_offers.get(a)
#         if s:
#             s.discard(b)
#             if not s:
#                 self.pending_offers.pop(a, None)
#         s = self.pending_offers.get(b)
#         if s:
#             s.discard(a)
#             if not s:
#                 self.pending_offers.pop(b, None)

#     def pop_pending_for_target(self, target_id: int) -> list[int]:
#         return list(self.pending_offers.pop(target_id, set()))

#     async def handle_disconnect(self, user_id: int, ws: WebSocket) -> None:
#         self.disconnect(user_id, ws)
#         if user_id in self.active:
#             return
#         callers = self.pop_pending_for_target(user_id)
#         for caller_id in callers:
#             await self.send_to(
#                 caller_id,
#                 {"type": "end", "from": user_id, "reason": "peer-disconnected"},
#             )


# manager = ConnectionManager()


# @router.websocket("/ws/{user_id}")
# async def chat_signaling_ws(
#     websocket: WebSocket,
#     user_id: int,
#     token: str = Query(...),
# ):
#     authed_id = _verify_token(token)
#     if authed_id is None or authed_id != user_id:
#         await websocket.close(code=1008)
#         return

#     # ✅ Fetch user details to verify company context during the call
#     async with SessionLocal() as session:
#         stmt = select(User).where(User.id == user_id)
#         current_user = (await session.execute(stmt)).scalar_one_or_none()
        
#         # ✅ Super Admins and users without a company cannot use WebRTC chat
#         if not current_user or not current_user.company_id:
#             await websocket.close(code=1008)
#             return

#     await manager.connect(user_id, websocket)
    
#     try:
#         while True:
#             raw = await websocket.receive_text()
#             try:
#                 data = json.loads(raw)
#             except json.JSONDecodeError:
#                 continue

#             target = data.get("to")
#             msg_type = data.get("type")
#             if not target or not msg_type:
#                 continue

#             target_id = int(target)
            
#             # ✅ STRICT MULTI-TENANT CHECK: Ensure target is in the same company
#             async with SessionLocal() as session:
#                 target_stmt = select(User).where(User.id == target_id)
#                 target_user = (await session.execute(target_stmt)).scalar_one_or_none()
                
#                 if not target_user or target_user.company_id != current_user.company_id:
#                     await manager.send_to(
#                         user_id, {"type": "unavailable", "from": target_id}
#                     )
#                     continue

#             data["from"] = user_id
#             delivered = await manager.send_to(target_id, data)

#             if msg_type == "offer":
#                 if delivered:
#                     manager.add_pending(target_id, user_id)
#                 else:
#                     await manager.send_to(
#                         user_id, {"type": "unavailable", "from": target_id}
#                     )
#             elif msg_type in ("answer", "reject", "end"):
#                 manager.clear_pending_both(user_id, target_id)

#     except WebSocketDisconnect:
#         pass
#     except Exception as exc:
#         logger.exception("WS error user=%s: %s", user_id, exc)
#     finally:
#         await manager.handle_disconnect(user_id, websocket)




# app/api/v1/endpoints/chat_ws.py
"""Mesh WebRTC signaling (1:1 + group) over WebSocket."""
import json
import logging

import jwt
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from app.api.deps import company_has_active_service
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.chat import ChatGroupMember
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


def _verify_token(token: str) -> int | None:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        sub = payload.get("sub")
        return int(sub) if sub is not None else None
    except (jwt.PyJWTError, ValueError, TypeError):
        return None


class ConnectionManager:
    def __init__(self) -> None:
        self.active: dict[int, list[WebSocket]] = {}
        # callee_id -> {caller_ids with OUTSTANDING (unanswered) offers}
        self.pending_offers: dict[int, set[int]] = {}
        self.pending_sockets: dict[tuple[int, int], set[WebSocket]] = {}

    async def connect(self, user_id: int, ws: WebSocket) -> None:
        await ws.accept()
        self.active.setdefault(user_id, []).append(ws)

    def disconnect(self, user_id: int, ws: WebSocket) -> None:
        conns = self.active.get(user_id, [])
        if ws in conns:
            conns.remove(ws)
        if not conns:
            self.active.pop(user_id, None)

    async def send_to(self, user_id: int, message: dict) -> bool:
        conns = self.active.get(user_id, [])
        if not conns:
            return False
        ok = False
        for ws in list(conns):
            try:
                await ws.send_text(json.dumps(message))
                ok = True
            except Exception:
                pass
        return ok

    def add_pending(self, callee_id: int, caller_id: int) -> None:
        self.pending_offers.setdefault(callee_id, set()).add(caller_id)

    def clear_pending_both(self, a: int, b: int) -> None:
        for k, other in ((a, b), (b, a)):
            self.pending_sockets.pop((k, other), None)
            s = self.pending_offers.get(k)
            if s:
                s.discard(other)
                if not s:
                    self.pending_offers.pop(k, None)

    def pop_pending_for_target(self, target_id: int) -> list[int]:
        callers = list(self.pending_offers.pop(target_id, set()))
        for caller in callers:
            self.pending_sockets.pop((target_id, caller), None)
        return callers

    async def send_offer(self, callee_id: int, caller_id: int, message: dict) -> bool:
        sockets = set(self.active.get(callee_id, []))
        if not sockets:
            return False
        self.add_pending(callee_id, caller_id)
        self.pending_sockets[(callee_id, caller_id)] = sockets.copy()
        delivered = False
        for ws in sockets:
            try:
                await ws.send_text(json.dumps(message))
                delivered = True
            except Exception:
                logger.warning("Failed to deliver call offer to user %s", callee_id)
                pending = self.pending_sockets.get((callee_id, caller_id))
                if pending is not None:
                    pending.discard(ws)
        pending = self.pending_sockets.get((callee_id, caller_id))
        if pending is not None and not pending:
            self.clear_pending_both(callee_id, caller_id)
        return delivered

    async def respond_to_offer(self, callee_id: int, caller_id: int, ws: WebSocket, message: dict) -> None:
        pending = self.pending_sockets.get((callee_id, caller_id))
        if pending is None or ws not in pending:
            return
        pending.remove(ws)
        if message["type"] == "reject" and message.get("reason") in ("busy", "accept-failed") and pending:
            return
        other_sockets = list(pending)
        self.clear_pending_both(callee_id, caller_id)
        reason = "answered-elsewhere" if message["type"] == "answer" else "declined-elsewhere"
        notice = json.dumps({"type": "end", "from": caller_id, "reason": reason})
        for other in other_sockets:
            try:
                await other.send_text(notice)
            except Exception:
                logger.warning("Failed to dismiss another call window for user %s", callee_id)
        await self.send_to(caller_id, message)

    async def handle_disconnect(self, user_id: int, ws: WebSocket) -> None:
        self.disconnect(user_id, ws)
        for (callee_id, caller_id), sockets in list(self.pending_sockets.items()):
            if callee_id != user_id or ws not in sockets:
                continue
            sockets.remove(ws)
            if not sockets:
                self.clear_pending_both(callee_id, caller_id)
                await self.send_to(caller_id, {"type": "end", "from": user_id, "reason": "peer-disconnected"})
        if user_id in self.active:
            return

        # Notify callers whose offer was NEVER answered (still ringing)
        for caller_id in self.pop_pending_for_target(user_id):
            await self.send_to(caller_id, {"type": "end", "from": user_id, "reason": "peer-disconnected"})

        # If we were a caller with outstanding offers, tell callees
        for callee_id, callers in list(self.pending_offers.items()):
            if user_id in callers:
                self.clear_pending_both(callee_id, user_id)
                await self.send_to(callee_id, {"type": "end", "from": user_id, "reason": "caller-disconnected"})


manager = ConnectionManager()


async def _group_members(group_id: int) -> list[int]:
    async with SessionLocal() as session:
        rows = (await session.execute(
            select(ChatGroupMember.user_id).where(ChatGroupMember.group_id == group_id)
        )).scalars().all()
        return list(rows)


@router.websocket("/ws/{user_id}")
async def chat_signaling_ws(
    websocket: WebSocket,
    user_id: int,
    token: str = Query(...),
):
    authed_id = _verify_token(token)
    if authed_id is None or authed_id != user_id:
        await websocket.close(code=1008)
        return

    async with SessionLocal() as session:
        stmt = select(User).where(User.id == user_id)
        current_user = (await session.execute(stmt)).scalar_one_or_none()
        if not current_user or not current_user.company_id:
            await websocket.close(code=1008)
            return
        if not await company_has_active_service(session, current_user.company_id, "social"):
            await websocket.close(code=1008)
            return

    await manager.connect(user_id, websocket)

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            msg_type = data.get("type")
            target = data.get("to")
            group_id = data.get("group")

            # ── Group call broadcast ──
            if group_id:
                gid = int(group_id)
                async with SessionLocal() as session:
                    member = (await session.execute(
                        select(ChatGroupMember).where(
                            ChatGroupMember.group_id == gid,
                            ChatGroupMember.user_id == user_id,
                        )
                    )).scalar_one_or_none()
                    if not member:
                        continue

                members = await _group_members(gid)
                data["from"] = user_id
                for m in members:
                    if m == user_id:
                        continue
                    if msg_type == "offer":
                        if not await manager.send_offer(m, user_id, data):
                            await manager.send_to(user_id, {"type": "unavailable", "from": m})
                    else:
                        await manager.send_to(m, data)
                continue

            # ── 1:1 (existing behaviour) ──
            if not target or not msg_type:
                continue
            target_id = int(target)

            async with SessionLocal() as session:
                t = (await session.execute(
                    select(User).where(User.id == target_id)
                )).scalar_one_or_none()
                if not t or t.company_id != current_user.company_id:
                    await manager.send_to(user_id, {"type": "unavailable", "from": target_id})
                    continue

            data["from"] = user_id
            if msg_type == "offer":
                if not await manager.send_offer(target_id, user_id, data):
                    await manager.send_to(user_id, {"type": "unavailable", "from": target_id})
            elif msg_type in ("answer", "reject"):
                await manager.respond_to_offer(user_id, target_id, websocket, data)
            else:
                await manager.send_to(target_id, data)
            if msg_type == "end":
                manager.clear_pending_both(user_id, target_id)

    except WebSocketDisconnect:
        pass
    except Exception as exc:
        logger.exception("WS error user=%s: %s", user_id, exc)
    finally:
        await manager.handle_disconnect(user_id, websocket)