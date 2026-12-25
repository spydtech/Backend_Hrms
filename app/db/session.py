# from collections.abc import AsyncGenerator

# from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# from app.core.config import settings

# engine = create_async_engine(
#     settings.database_url,
#     echo=settings.DEBUG,
#     pool_pre_ping=True,
#     pool_size=10,
#     max_overflow=20,
#     pool_recycle=3600,   # MySQL closes idle conns after wait_timeout (default 8h); recycle sooner
# )

# SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


# async def get_db() -> AsyncGenerator[AsyncSession, None]:
#     async with SessionLocal() as session:
#         try:
#             yield session
#         except Exception:
#             await session.rollback()
#             raise




from collections.abc import AsyncGenerator
import logging

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.exc import DBAPIError, DisconnectionError

from app.core.config import settings

logger = logging.getLogger(__name__)

engine = create_async_engine(
    settings.database_url,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    pool_recycle=300,
)


def _closed_transport(exc: BaseException) -> bool:
    if isinstance(exc, DisconnectionError):
        return True
    if isinstance(exc, DBAPIError) and exc.connection_invalidated:
        return True
    message = str(exc).lower()
    return any(text in message for text in (
        "handler is closed", "transport closed", "transport is closing", "connection lost",
        "server has gone away", "lost connection to mysql", "not connected",
    ))


def _driver_connection(dbapi_connection):
    return getattr(dbapi_connection, "_connection", dbapi_connection)


def _transport_is_closed(dbapi_connection) -> bool:
    connection = _driver_connection(dbapi_connection)
    writer = getattr(connection, "_writer", None)
    if writer is None:
        return False
    transport = getattr(writer, "transport", None)
    if transport is None:
        return False
    is_closing = getattr(transport, "is_closing", None)
    return bool(is_closing() if callable(is_closing) else is_closing)


@event.listens_for(engine.sync_engine, "checkout")
def _reject_closed_transport(dbapi_connection, connection_record, connection_proxy):
    if _transport_is_closed(dbapi_connection):
        raise DisconnectionError("MySQL transport is already closed")


@event.listens_for(engine.sync_engine, "handle_error")
def _invalidate_closed_transport(context):
    if _closed_transport(context.original_exception):
        context.is_disconnect = True
        context.invalidate_pool_on_disconnect = False


@event.listens_for(engine.sync_engine, "connect")
def _set_mysql_collation(dbapi_connection, connection_record):
    """
    aiomysql's connect() does not accept a `collation` kwarg, so we set it
    on every new connection via SET NAMES.
    """
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute(
            f"SET NAMES {settings.MYSQL_CHARSET} COLLATE {settings.MYSQL_COLLATION}"
        )
    finally:
        cursor.close()


class ResilientAsyncSession(AsyncSession):
    async def _retry_read(self, operation):
        for attempt in range(2):
            try:
                return await operation()
            except Exception as exc:
                if attempt or not _closed_transport(exc) or self.new or self.dirty or self.deleted:
                    raise
                await self.rollback()
                logger.warning("Retrying a MySQL read after a closed transport")
        raise RuntimeError("Database read retry exhausted")

    async def execute(self, statement, *args, **kwargs):
        if getattr(statement, "is_select", False) or getattr(statement, "is_text", False):
            return await self._retry_read(lambda: super(ResilientAsyncSession, self).execute(statement, *args, **kwargs))
        return await super().execute(statement, *args, **kwargs)

    async def get(self, *args, **kwargs):
        return await self._retry_read(lambda: super(ResilientAsyncSession, self).get(*args, **kwargs))


SessionLocal = async_sessionmaker(engine, class_=ResilientAsyncSession, expire_on_commit=False)


async def retry_closed_transport(operation):
    """Retry only a connection failure, never a failed commit that may have succeeded."""
    for attempt in range(2):
        try:
            return await operation()
        except Exception as exc:
            if attempt or not _closed_transport(exc):
                raise
            logger.warning("MySQL transport closed; retrying the operation on a fresh connection")
            await engine.dispose()
    raise RuntimeError("Database transport retry exhausted")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise