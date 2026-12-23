from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from sqlalchemy.exc import OperationalError

from app.db import session


@pytest.mark.asyncio
async def test_retries_closed_transport_once(monkeypatch):
    dispose = AsyncMock()
    monkeypatch.setattr(session, "engine", SimpleNamespace(dispose=dispose))
    operation = AsyncMock(side_effect=[
        RuntimeError("unable to perform operation on <TCPTransport closed=True>; the handler is closed"),
        "ok",
    ])
    assert await session.retry_closed_transport(operation) == "ok"
    assert operation.await_count == 2
    dispose.assert_awaited_once()


@pytest.mark.asyncio
async def test_does_not_retry_unrelated_database_errors(monkeypatch):
    dispose = AsyncMock()
    monkeypatch.setattr(session, "engine", SimpleNamespace(dispose=dispose))
    operation = AsyncMock(side_effect=OperationalError("SELECT", {}, Exception("syntax error")))
    with pytest.raises(OperationalError):
        await session.retry_closed_transport(operation)
    assert operation.await_count == 1
    dispose.assert_not_awaited()


def test_handle_error_invalidates_only_closed_transport():
    context = SimpleNamespace(original_exception=RuntimeError("the handler is closed"), is_disconnect=False)
    session._invalidate_closed_transport(context)
    assert context.is_disconnect is True
    assert context.invalidate_pool_on_disconnect is False
    other = SimpleNamespace(original_exception=RuntimeError("invalid input"), is_disconnect=False)
    session._invalidate_closed_transport(other)
    assert other.is_disconnect is False
