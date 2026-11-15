# # app/main.py
# import logging
# from contextlib import asynccontextmanager

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from sqlalchemy import (
#     Boolean, Date, DateTime, Float, Integer, String, Text, text,
# )
# from sqlalchemy.dialects.mysql import BIGINT

# from app.api.v1.router import api_router
# from app.core.config import settings
# from app.core.seed import seed_leave_types, seed_super_admin
# from app.db.base import Base
# from app.db.session import engine
# from app.exceptions import register_exception_handlers
# import app.models  # noqa: F401 — registers all models

# logging.basicConfig(
#     level=logging.DEBUG if settings.DEBUG else logging.INFO,
#     format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
# )
# logger = logging.getLogger(__name__)


# def _column_ddl(col) -> str:
#     t = col.type
#     nullable = "" if col.nullable else " NOT NULL"

#     if isinstance(t, Boolean):
#         return f"TINYINT(1){nullable}"
#     if isinstance(t, Float):
#         return f"FLOAT{nullable}"
#     if isinstance(t, BIGINT):
#         return f"BIGINT UNSIGNED{nullable}"
#     if isinstance(t, Integer):
#         return f"INT{nullable}"
#     if isinstance(t, String):
#         return f"VARCHAR({t.length or 255}){nullable}"
#     if isinstance(t, Text):
#         return f"TEXT{nullable}"
#     if isinstance(t, Date):
#         return f"DATE{nullable}"
#     if isinstance(t, DateTime):
#         return f"DATETIME{nullable}"
#     return f"VARCHAR(255){nullable}"


# async def _ensure_columns() -> None:
#     async with engine.begin() as conn:
#         for table in Base.metadata.sorted_tables:
#             res = await conn.execute(
#                 text(
#                     "SELECT column_name FROM information_schema.columns "
#                     "WHERE table_schema = DATABASE() AND table_name = :t"
#                 ),
#                 {"t": table.name},
#             )
#             existing = {row[0] for row in res}

#             for col in table.columns:
#                 if col.name in existing:
#                     continue
#                 ddl = _column_ddl(col)
#                 logger.warning(
#                     "Adding missing column %s.%s [%s]",
#                     table.name, col.name, ddl,
#                 )
#                 await conn.execute(
#                     text(f"ALTER TABLE `{table.name}` ADD COLUMN `{col.name}` {ddl}")
#                 )
#                 logger.info("Added %s.%s", table.name, col.name)


# async def _ensure_tables() -> None:
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     await _ensure_columns()
#     logger.info("Ensured all tables and columns exist.")


# @asynccontextmanager
# async def lifespan(_: FastAPI):
#     logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
#     try:
#         await _ensure_tables()
#         await seed_super_admin()
#         await seed_leave_types()
#     except Exception as exc:
#         logger.exception("Startup task failed: %s", exc)
#     yield
#     await engine.dispose()
#     logger.info("Shutdown complete")


# def _add_cors(app: FastAPI) -> None:
#     if settings.is_production:
#         app.add_middleware(
#             CORSMiddleware,
#             allow_origins=settings.CORS_ORIGINS,
#             allow_credentials=True,
#             allow_methods=["*"],
#             allow_headers=["*"],
#         )
#     else:
#         app.add_middleware(
#             CORSMiddleware,
#             allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
#             allow_credentials=True,
#             allow_methods=["*"],
#             allow_headers=["*"],
#         )


# def create_app() -> FastAPI:
#     app = FastAPI(
#         title=settings.APP_NAME,
#         version="1.0.0",
#         lifespan=lifespan,
#         docs_url="/docs" if not settings.is_production else None,
#         redoc_url="/redoc" if not settings.is_production else None,
#     )
#     _add_cors(app)
#     register_exception_handlers(app)
#     app.include_router(api_router, prefix=settings.API_V1_PREFIX)
#     return app


# app = create_app()


# # app/main.py
# import logging
# import os  # 👈 Added for directory creation
# from contextlib import asynccontextmanager

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles  # 👈 Added for serving uploads
# from sqlalchemy import (
#     Boolean, Date, DateTime, Float, Integer, String, Text, text,
# )
# from sqlalchemy.dialects.mysql import BIGINT

# from app.api.v1.router import api_router
# from app.core.config import settings
# from app.core.seed import seed_leave_types, seed_super_admin
# from app.db.base import Base
# from app.db.session import engine
# from app.exceptions import register_exception_handlers
# import app.models  # noqa: F401 — registers all models

# logging.basicConfig(
#     level=logging.DEBUG if settings.DEBUG else logging.INFO,
#     format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
# )
# logger = logging.getLogger(__name__)


# def _column_ddl(col) -> str:
#     t = col.type
#     nullable = "" if col.nullable else " NOT NULL"

#     if isinstance(t, Boolean):
#         return f"TINYINT(1){nullable}"
#     if isinstance(t, Float):
#         return f"FLOAT{nullable}"
#     if isinstance(t, BIGINT):
#         return f"BIGINT UNSIGNED{nullable}"
#     if isinstance(t, Integer):
#         return f"INT{nullable}"
#     if isinstance(t, String):
#         return f"VARCHAR({t.length or 255}){nullable}"
#     if isinstance(t, Text):
#         return f"TEXT{nullable}"
#     if isinstance(t, Date):
#         return f"DATE{nullable}"
#     if isinstance(t, DateTime):
#         return f"DATETIME{nullable}"
#     return f"VARCHAR(255){nullable}"


# async def _ensure_columns() -> None:
#     async with engine.begin() as conn:
#         for table in Base.metadata.sorted_tables:
#             res = await conn.execute(
#                 text(
#                     "SELECT column_name FROM information_schema.columns "
#                     "WHERE table_schema = DATABASE() AND table_name = :t"
#                 ),
#                 {"t": table.name},
#             )
#             existing = {row[0] for row in res}

#             for col in table.columns:
#                 if col.name in existing:
#                     continue
#                 ddl = _column_ddl(col)
#                 logger.warning(
#                     "Adding missing column %s.%s [%s]",
#                     table.name, col.name, ddl,
#                 )
#                 await conn.execute(
#                     text(f"ALTER TABLE `{table.name}` ADD COLUMN `{col.name}` {ddl}")
#                 )
#                 logger.info("Added %s.%s", table.name, col.name)


# async def _ensure_tables() -> None:
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     await _ensure_columns()
#     logger.info("Ensured all tables and columns exist.")


# @asynccontextmanager
# async def lifespan(_: FastAPI):
#     logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
#     try:
#         await _ensure_tables()
#         await seed_super_admin()
#         await seed_leave_types()
#     except Exception as exc:
#         logger.exception("Startup task failed: %s", exc)
#     yield
#     await engine.dispose()
#     logger.info("Shutdown complete")


# def _add_cors(app: FastAPI) -> None:
#     if settings.is_production:
#         app.add_middleware(
#             CORSMiddleware,
#             allow_origins=settings.CORS_ORIGINS,
#             allow_credentials=True,
#             allow_methods=["*"],
#             allow_headers=["*"],
#         )
#     else:
#         app.add_middleware(
#             CORSMiddleware,
#             allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
#             allow_credentials=True,
#             allow_methods=["*"],
#             allow_headers=["*"],
#         )


# def create_app() -> FastAPI:
#     app = FastAPI(
#         title=settings.APP_NAME,
#         version="1.0.0",
#         lifespan=lifespan,
#         docs_url="/docs" if not settings.is_production else None,
#         redoc_url="/redoc" if not settings.is_production else None,
#     )
    
#     _add_cors(app)
#     register_exception_handlers(app)
    
#     # 👇 CRITICAL FIX: Ensure the upload folder exists and serve it
#     os.makedirs("uploads/chat", exist_ok=True)
#     app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
    
#     app.include_router(api_router, prefix=settings.API_V1_PREFIX)
#     return app


# app = create_app()



# # app/main.py
# import logging
# import os
# from contextlib import asynccontextmanager

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles
# from sqlalchemy import (
#     Boolean, Date, DateTime, Float, Integer, String, Text, text,
# )
# from sqlalchemy.dialects.mysql import BIGINT

# from app.api.v1.router import api_router
# from app.core.config import settings
# from app.core.seed import seed_leave_types, seed_super_admin
# from app.db.base import Base
# from app.db.session import engine
# from app.exceptions import register_exception_handlers
# import app.models  # noqa: F401

# logging.basicConfig(
#     level=logging.DEBUG if settings.DEBUG else logging.INFO,
#     format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
# )
# logger = logging.getLogger(__name__)


# def _column_ddl(col) -> str:
#     t = col.type
#     nullable = "" if col.nullable else " NOT NULL"

#     if isinstance(t, Boolean): return f"TINYINT(1){nullable}"
#     if isinstance(t, Float): return f"FLOAT{nullable}"
#     if isinstance(t, BIGINT): return f"BIGINT UNSIGNED{nullable}"
#     if isinstance(t, Integer): return f"INT{nullable}"
#     if isinstance(t, String): return f"VARCHAR({t.length or 255}){nullable}"
#     if isinstance(t, Text): return f"TEXT{nullable}"
#     if isinstance(t, Date): return f"DATE{nullable}"
#     if isinstance(t, DateTime): return f"DATETIME{nullable}"
#     return f"VARCHAR(255){nullable}"


# async def _ensure_columns() -> None:
#     async with engine.begin() as conn:
#         for table in Base.metadata.sorted_tables:
#             res = await conn.execute(
#                 text(
#                     "SELECT column_name FROM information_schema.columns "
#                     "WHERE table_schema = DATABASE() AND table_name = :t"
#                 ),
#                 {"t": table.name},
#             )
#             existing = {row[0] for row in res}

#             for col in table.columns:
#                 if col.name in existing: continue
#                 ddl = _column_ddl(col)
#                 logger.warning("Adding missing column %s.%s [%s]", table.name, col.name, ddl)
#                 await conn.execute(text(f"ALTER TABLE `{table.name}` ADD COLUMN `{col.name}` {ddl}"))
#                 logger.info("Added %s.%s", table.name, col.name)


# async def _ensure_tables() -> None:
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     await _ensure_columns()
#     logger.info("Ensured all tables and columns exist.")


# @asynccontextmanager
# async def lifespan(_: FastAPI):
#     logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
#     try:
#         await _ensure_tables()
#         await seed_super_admin()
#         await seed_leave_types()
#     except Exception as exc:
#         logger.exception("Startup task failed: %s", exc)
#     yield
#     await engine.dispose()
#     logger.info("Shutdown complete")


# def _add_cors(app: FastAPI) -> None:
#     if settings.is_production:
#         app.add_middleware(
#             CORSMiddleware,
#             allow_origins=settings.CORS_ORIGINS,
#             allow_credentials=True,
#             allow_methods=["*"],
#             allow_headers=["*"],
#         )
#     else:
#         app.add_middleware(
#             CORSMiddleware,
#             allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
#             allow_credentials=True,
#             allow_methods=["*"],
#             allow_headers=["*"],
#         )


# def create_app() -> FastAPI:
#     app = FastAPI(
#         title=settings.APP_NAME,
#         version="1.0.0",
#         lifespan=lifespan,
#         docs_url="/docs" if not settings.is_production else None,
#         redoc_url="/redoc" if not settings.is_production else None,
#     )
    
#     _add_cors(app)
#     register_exception_handlers(app)
    
#     # 👇 Serve the uploads folder
#     os.makedirs("uploads/chat", exist_ok=True)
#     app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
    
#     app.include_router(api_router, prefix=settings.API_V1_PREFIX)
#     return app


# app = create_app()




# # app/main.py
# import logging
# import os
# from contextlib import asynccontextmanager

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles
# from sqlalchemy import (
#     Boolean, Date, DateTime, Float, Integer, String, Text, text,
# )
# from sqlalchemy.dialects.mysql import BIGINT

# from app.api.v1.router import api_router
# from app.core.config import settings
# from app.core.seed import seed_leave_types, seed_super_admin
# from app.db.base import Base
# from app.db.session import engine
# from app.exceptions import register_exception_handlers
# import app.models  # noqa: F401

# logging.basicConfig(
#     level=logging.DEBUG if settings.DEBUG else logging.INFO,
#     format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
# )
# logger = logging.getLogger(__name__)


# def _column_ddl(col) -> str:
#     t = col.type
#     nullable = "" if col.nullable else " NOT NULL"

#     if isinstance(t, Boolean): return f"TINYINT(1){nullable}"
#     if isinstance(t, Float): return f"FLOAT{nullable}"
#     if isinstance(t, BIGINT): return f"BIGINT UNSIGNED{nullable}"
#     if isinstance(t, Integer): return f"INT{nullable}"
#     if isinstance(t, String): return f"VARCHAR({t.length or 255}){nullable}"
#     if isinstance(t, Text): return f"TEXT{nullable}"
#     if isinstance(t, Date): return f"DATE{nullable}"
#     if isinstance(t, DateTime): return f"DATETIME{nullable}"
#     return f"VARCHAR(255){nullable}"


# async def _ensure_columns() -> None:
#     async with engine.begin() as conn:
#         for table in Base.metadata.sorted_tables:
#             res = await conn.execute(
#                 text(
#                     "SELECT column_name FROM information_schema.columns "
#                     "WHERE table_schema = DATABASE() AND table_name = :t"
#                 ),
#                 {"t": table.name},
#             )
#             existing = {row[0] for row in res}

#             for col in table.columns:
#                 if col.name in existing: continue
#                 ddl = _column_ddl(col)
#                 logger.warning("Adding missing column %s.%s [%s]", table.name, col.name, ddl)
#                 await conn.execute(text(f"ALTER TABLE `{table.name}` ADD COLUMN `{col.name}` {ddl}"))
#                 logger.info("Added %s.%s", table.name, col.name)


# async def _ensure_tables() -> None:
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     await _ensure_columns()
#     logger.info("Ensured all tables and columns exist.")


# @asynccontextmanager
# async def lifespan(_: FastAPI):
#     logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
#     try:
#         await _ensure_tables()
#         await seed_super_admin()
#         await seed_leave_types()
#     except Exception as exc:
#         logger.exception("Startup task failed: %s", exc)
#     yield
#     await engine.dispose()
#     logger.info("Shutdown complete")


# def _add_cors(app: FastAPI) -> None:
#     # We explicitly use allow_origins here for production.
#     app.add_middleware(
#         CORSMiddleware,
#         allow_origins=settings.CORS_ORIGINS,
#         allow_credentials=True,
#         allow_methods=["*"],
#         allow_headers=["*"],
#     )


# def create_app() -> FastAPI:
#     app = FastAPI(
#         title=settings.APP_NAME,
#         version="1.0.0",
#         lifespan=lifespan,
#         docs_url="/docs" if not settings.is_production else None,
#         redoc_url="/redoc" if not settings.is_production else None,
#     )
    
#     _add_cors(app)
#     register_exception_handlers(app)
    
#     os.makedirs("uploads/chat", exist_ok=True)
#     app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
    
#     app.include_router(api_router, prefix=settings.API_V1_PREFIX)
#     return app

# app = create_app()


# app/main.py
import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.mysql import BIGINT

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.seed import seed_leave_types, seed_super_admin
from app.db.base import Base
from app.db.session import engine
from app.exceptions import register_exception_handlers
import app.models  # noqa: F401

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

BIRTHDAY_CHECK_INTERVAL_SECONDS = 3600  # 1 hour


def _column_ddl(col) -> str:
    t = col.type
    nullable = "" if col.nullable else " NOT NULL"

    if isinstance(t, Boolean):
        return f"TINYINT(1){nullable}"
    if isinstance(t, Float):
        return f"FLOAT{nullable}"
    if isinstance(t, BIGINT):
        return f"BIGINT UNSIGNED{nullable}"
    if isinstance(t, Integer):
        return f"INT{nullable}"
    if isinstance(t, String):
        return f"VARCHAR({t.length or 255}){nullable}"
    if isinstance(t, Text):
        return f"TEXT{nullable}"
    if isinstance(t, Date):
        return f"DATE{nullable}"
    if isinstance(t, DateTime):
        return f"DATETIME{nullable}"
    if isinstance(t, JSON):
        return f"JSON{nullable}"
    return f"VARCHAR(255){nullable}"


async def _ensure_columns() -> None:
    async with engine.begin() as conn:
        for table in Base.metadata.sorted_tables:
            res = await conn.execute(
                text(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_schema = DATABASE() AND table_name = :t"
                ),
                {"t": table.name},
            )
            existing = {row[0] for row in res}

            for col in table.columns:
                if col.name in existing:
                    continue
                ddl = _column_ddl(col)
                logger.warning(
                    "Adding missing column %s.%s [%s]", table.name, col.name, ddl
                )
                await conn.execute(
                    text(
                        f"ALTER TABLE `{table.name}` "
                        f"ADD COLUMN `{col.name}` {ddl}"
                    )
                )
                logger.info("Added %s.%s", table.name, col.name)


async def _ensure_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await _ensure_columns()
    logger.info("Ensured all tables and columns exist.")


async def _birthday_loop():
    """Runs once at startup, then every hour. Never raises."""
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

    from app.services.birthday_service import create_birthday_posts

    session_factory = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    while True:
        try:
            n = await create_birthday_posts(session_factory)
            if n:
                logger.info("Birthday check: %d post(s) created", n)
        except Exception as exc:
            logger.exception("Birthday check failed: %s", exc)

        await asyncio.sleep(BIRTHDAY_CHECK_INTERVAL_SECONDS)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
    birthday_task: asyncio.Task | None = None

    try:
        await _ensure_tables()
        await seed_super_admin()
        await seed_leave_types()

        birthday_task = asyncio.create_task(_birthday_loop())
        logger.info("Birthday auto-post scheduler started")
    except Exception as exc:
        logger.exception("Startup task failed: %s", exc)

    yield

    if birthday_task and not birthday_task.done():
        birthday_task.cancel()
        try:
            await birthday_task
        except asyncio.CancelledError:
            pass

    await engine.dispose()
    logger.info("Shutdown complete")


def _add_cors(app: FastAPI) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
    )

    _add_cors(app)
    register_exception_handlers(app)

    os.makedirs("uploads/chat", exist_ok=True)
    os.makedirs("uploads/posts", exist_ok=True)
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

    app.include_router(api_router, prefix=settings.API_V1_PREFIX)
    return app


app = create_app()