# app/api/v1/endpoints/chat_ws.py
"""
WebRTC signaling over WebSocket with pending-offer tracking.

Client connects to: ws://<host>/api/v1/chat/ws/{user_id}?token=<jwt>

Messages are JSON:
    { "type": "offer" | "answer" | "ice" | "reject" | "end",
      "to": <int>, "from": <int> (server-injected), ... }
"""
import json
import logging

import jwt  # PyJWT — matches app.core.security
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


def _verify_token(token: str) -> int | None:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        sub = payload.get("sub")
        return int(sub) if sub is not None else None
    except (jwt.PyJWTError, ValueError, TypeError):
        return None


class ConnectionManager:
    """Maps user_id → list of live WebSockets + tracks pending offers."""

    def __init__(self) -> None:
        # user_id → list of sockets
        self.active: dict[int, list[WebSocket]] = {}
        # target_user_id → set of caller_ids waiting for an answer
        self.pending_offers: dict[int, set[int]] = {}

    async def connect(self, user_id: int, ws: WebSocket) -> None:
        await ws.accept()
        self.active.setdefault(user_id, []).append(ws)
        logger.info(
            "WS connected user=%s sockets=%s",
            user_id,
            len(self.active[user_id]),
        )

    def disconnect(self, user_id: int, ws: WebSocket) -> None:
        conns = self.active.get(user_id, [])
        if ws in conns:
            conns.remove(ws)
        if not conns:
            self.active.pop(user_id, None)
        logger.info("WS disconnected user=%s", user_id)

    def is_online(self, user_id: int) -> bool:
        return bool(self.active.get(user_id))

    async def send_to(self, user_id: int, message: dict) -> bool:
        conns = self.active.get(user_id, [])
        if not conns:
            return False
        ok = False
        for ws in list(conns):
            try:
                await ws.send_text(json.dumps(message))
                ok = True
            except Exception as exc:
                logger.warning("WS send to %s failed: %s", user_id, exc)
        return ok

    # ---- pending offer tracking ----

    def add_pending(self, target_id: int, caller_id: int) -> None:
        self.pending_offers.setdefault(target_id, set()).add(caller_id)

    def clear_pending_both(self, a: int, b: int) -> None:
        """Clear pending in both directions between a and b."""
        s = self.pending_offers.get(a)
        if s:
            s.discard(b)
            if not s:
                self.pending_offers.pop(a, None)
        s = self.pending_offers.get(b)
        if s:
            s.discard(a)
            if not s:
                self.pending_offers.pop(b, None)

    def pop_pending_for_target(self, target_id: int) -> list[int]:
        return list(self.pending_offers.pop(target_id, set()))

    async def handle_disconnect(self, user_id: int, ws: WebSocket) -> None:
        """Called when a socket closes. Notifies callers if user is fully offline."""
        self.disconnect(user_id, ws)
        if user_id in self.active:
            # User still has other live sockets — stay online
            return
        # User is fully offline — notify any callers waiting for an answer
        callers = self.pop_pending_for_target(user_id)
        if callers:
            logger.info(
                "User %s went offline; notifying %d pending caller(s)",
                user_id,
                len(callers),
            )
        for caller_id in callers:
            await self.send_to(
                caller_id,
                {
                    "type": "end",
                    "from": user_id,
                    "reason": "peer-disconnected",
                },
            )


manager = ConnectionManager()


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

    await manager.connect(user_id, websocket)
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            target = data.get("to")
            msg_type = data.get("type")
            if not target or not msg_type:
                continue

            target_id = int(target)
            data["from"] = user_id
            logger.debug(
                "WS relay from=%s to=%s type=%s",
                user_id,
                target_id,
                msg_type,
            )

            delivered = await manager.send_to(target_id, data)

            if msg_type == "offer":
                if delivered:
                    manager.add_pending(target_id, user_id)
                else:
                    # Peer offline — caller gets explicit rejection
                    await manager.send_to(
                        user_id,
                        {"type": "unavailable", "from": target_id},
                    )
            elif msg_type in ("answer", "reject", "end"):
                manager.clear_pending_both(user_id, target_id)

    except WebSocketDisconnect:
        pass
    except Exception as exc:
        logger.exception("WS error user=%s: %s", user_id, exc)
    finally:
        await manager.handle_disconnect(user_id, websocket)