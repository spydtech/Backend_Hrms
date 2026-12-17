import json

import pytest

from app.api.v1.endpoints.chat_ws import ConnectionManager


class Socket:
    def __init__(self):
        self.messages = []

    async def accept(self):
        pass

    async def send_text(self, message):
        self.messages.append(json.loads(message))


@pytest.mark.asyncio
async def test_busy_tab_does_not_reject_call_answered_in_another_tab():
    manager = ConnectionManager()
    caller, busy, available = Socket(), Socket(), Socket()
    await manager.connect(1, caller)
    await manager.connect(2, busy)
    await manager.connect(2, available)
    assert await manager.send_offer(2, 1, {"type": "offer", "from": 1})

    await manager.respond_to_offer(2, 1, busy, {"type": "reject", "from": 2, "reason": "busy"})
    assert caller.messages == []
    await manager.respond_to_offer(2, 1, available, {"type": "answer", "from": 2})
    assert caller.messages == [{"type": "answer", "from": 2}]
    await manager.respond_to_offer(2, 1, busy, {"type": "reject", "from": 2})
    assert len(caller.messages) == 1


@pytest.mark.asyncio
async def test_answer_dismisses_other_ringing_sessions():
    manager = ConnectionManager()
    caller, first, second = Socket(), Socket(), Socket()
    await manager.connect(1, caller)
    await manager.connect(2, first)
    await manager.connect(2, second)
    await manager.send_offer(2, 1, {"type": "offer", "from": 1})

    await manager.respond_to_offer(2, 1, first, {"type": "answer", "from": 2})
    assert caller.messages == [{"type": "answer", "from": 2}]
    assert second.messages[-1] == {"type": "end", "from": 1, "reason": "answered-elsewhere"}
    assert not manager.pending_offers
    assert not manager.pending_sockets


@pytest.mark.asyncio
async def test_explicit_decline_notifies_caller_and_other_sessions():
    manager = ConnectionManager()
    caller, first, second = Socket(), Socket(), Socket()
    await manager.connect(1, caller)
    await manager.connect(2, first)
    await manager.connect(2, second)
    await manager.send_offer(2, 1, {"type": "offer", "from": 1})

    await manager.respond_to_offer(2, 1, first, {"type": "reject", "from": 2})
    assert caller.messages == [{"type": "reject", "from": 2}]
    assert second.messages[-1]["reason"] == "declined-elsewhere"


@pytest.mark.asyncio
async def test_disconnected_session_does_not_cancel_other_ringing_session():
    manager = ConnectionManager()
    caller, first, second = Socket(), Socket(), Socket()
    await manager.connect(1, caller)
    await manager.connect(2, first)
    await manager.connect(2, second)
    await manager.send_offer(2, 1, {"type": "offer", "from": 1})

    await manager.handle_disconnect(2, first)
    assert caller.messages == []
    await manager.respond_to_offer(2, 1, second, {"type": "answer", "from": 2})
    assert caller.messages == [{"type": "answer", "from": 2}]


@pytest.mark.asyncio
async def test_caller_disconnect_clears_outstanding_offers():
    manager = ConnectionManager()
    caller, callee = Socket(), Socket()
    await manager.connect(1, caller)
    await manager.connect(2, callee)
    await manager.send_offer(2, 1, {"type": "offer", "from": 1})

    await manager.handle_disconnect(1, caller)
    assert callee.messages[-1]["reason"] == "caller-disconnected"
    assert not manager.pending_offers
    assert not manager.pending_sockets
