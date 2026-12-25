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


# # app/main.py
# import asyncio
# import logging
# import os
# from contextlib import asynccontextmanager

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles
# from sqlalchemy import (
#     JSON,
#     Boolean,
#     Date,
#     DateTime,
#     Float,
#     Integer,
#     String,
#     Text,
#     text,
# )
# from sqlalchemy.dialects.mysql import BIGINT

# from app.api.v1.router import api_router
# from app.core.config import settings
# from app.core.seed import seed_leave_types, seed_super_admin, seed_plans
# from app.db.base import Base
# from app.db.session import engine
# from app.exceptions import register_exception_handlers
# import app.models  # noqa: F401


# logging.basicConfig(
#     level=logging.DEBUG if settings.DEBUG else logging.INFO,
#     format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
# )
# logger = logging.getLogger(__name__)

# BIRTHDAY_CHECK_INTERVAL_SECONDS = 3600  # 1 hour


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
#     if isinstance(t, JSON):
#         return f"JSON{nullable}"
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
#                     "Adding missing column %s.%s [%s]", table.name, col.name, ddl
#                 )
#                 await conn.execute(
#                     text(
#                         f"ALTER TABLE `{table.name}` "
#                         f"ADD COLUMN `{col.name}` {ddl}"
#                     )
#                 )
#                 logger.info("Added %s.%s", table.name, col.name)


# async def _ensure_tables() -> None:
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     await _ensure_columns()
#     logger.info("Ensured all tables and columns exist.")


# async def _birthday_loop():
#     """Runs once at startup, then every hour. Never raises."""
#     from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

#     from app.services.birthday_service import create_birthday_posts

#     session_factory = async_sessionmaker(
#         engine, class_=AsyncSession, expire_on_commit=False
#     )

#     while True:
#         try:
#             n = await create_birthday_posts(session_factory)
#             if n:
#                 logger.info("Birthday check: %d post(s) created", n)
#         except Exception as exc:
#             logger.exception("Birthday check failed: %s", exc)

#         await asyncio.sleep(BIRTHDAY_CHECK_INTERVAL_SECONDS)


# @asynccontextmanager
# async def lifespan(_: FastAPI):
#     logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
#     birthday_task: asyncio.Task | None = None

#     try:
#         await _ensure_tables()
#         await seed_super_admin()
#         await seed_leave_types()
#         await seed_plans()  # ← ADD THIS LINE

#         birthday_task = asyncio.create_task(_birthday_loop())
#         logger.info("Birthday auto-post scheduler started")
#     except Exception as exc:
#         logger.exception("Startup task failed: %s", exc)

#     yield

#     if birthday_task and not birthday_task.done():
#         birthday_task.cancel()
#         try:
#             await birthday_task
#         except asyncio.CancelledError:
#             pass

#     await engine.dispose()
#     logger.info("Shutdown complete")


# def _add_cors(app: FastAPI) -> None:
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
#     os.makedirs("uploads/posts", exist_ok=True)
#     app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

#     app.include_router(api_router, prefix=settings.API_V1_PREFIX)
#     return app


# app = create_app()



# # app/main.py
# import asyncio
# import logging
# import os
# from contextlib import asynccontextmanager

# from fastapi import FastAPI, Request
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse
# from fastapi.staticfiles import StaticFiles
# from sqlalchemy import (
#     JSON, Boolean, Date, DateTime, Float, Integer, String, Text, text,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from starlette.middleware.base import BaseHTTPMiddleware

# from app.api.v1.router import api_router
# from app.core.config import settings
# from app.core.seed import seed_leave_types, seed_super_admin, seed_plans
# from app.db.base import Base
# from app.db.session import engine
# from app.exceptions import register_exception_handlers
# import app.models  # noqa: F401

# logging.basicConfig(
#     level=logging.DEBUG if settings.DEBUG else logging.INFO,
#     format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
# )
# logger = logging.getLogger(__name__)

# BIRTHDAY_CHECK_INTERVAL_SECONDS = 3600


# def _column_ddl(col) -> str:
#     t = col.type
#     nullable = "" if col.nullable else " NOT NULL"
#     if isinstance(t, Boolean): return f"TINYINT(1){nullable}"
#     if isinstance(t, Float):   return f"FLOAT{nullable}"
#     if isinstance(t, BIGINT):  return f"BIGINT UNSIGNED{nullable}"
#     if isinstance(t, Integer): return f"INT{nullable}"
#     if isinstance(t, String):  return f"VARCHAR({t.length or 255}){nullable}"
#     if isinstance(t, Text):    return f"TEXT{nullable}"
#     if isinstance(t, Date):    return f"DATE{nullable}"
#     if isinstance(t, DateTime):return f"DATETIME{nullable}"
#     if isinstance(t, JSON):    return f"JSON{nullable}"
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
#                 await conn.execute(
#                     text(f"ALTER TABLE `{table.name}` ADD COLUMN `{col.name}` {ddl}")
#                 )


# async def _ensure_tables() -> None:
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     await _ensure_columns()


# async def _birthday_loop():
#     from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
#     from app.services.birthday_service import create_birthday_posts

#     session_factory = async_sessionmaker(
#         engine, class_=AsyncSession, expire_on_commit=False
#     )
#     while True:
#         try:
#             await create_birthday_posts(session_factory)
#         except Exception as exc:
#             logger.exception("Birthday check failed: %s", exc)
#         await asyncio.sleep(BIRTHDAY_CHECK_INTERVAL_SECONDS)


# @asynccontextmanager
# async def lifespan(_: FastAPI):
#     logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
#     birthday_task: asyncio.Task | None = None
#     try:
#         await _ensure_tables()
#         await seed_super_admin()
#         await seed_leave_types()
#         await seed_plans()
#         birthday_task = asyncio.create_task(_birthday_loop())
#     except Exception as exc:
#         logger.exception("Startup task failed: %s", exc)
#     yield
#     if birthday_task and not birthday_task.done():
#         birthday_task.cancel()
#         try:
#             await birthday_task
#         except asyncio.CancelledError:
#             pass
#     await engine.dispose()


# class CatchAllMiddleware(BaseHTTPMiddleware):
#     """Return JSON body + CORS headers even when an endpoint raises."""

#     async def dispatch(self, request: Request, call_next):
#         try:
#             return await call_next(request)
#         except Exception as exc:
#             import traceback
#             traceback.print_exc()
#             return JSONResponse(
#                 status_code=500,
#                 content={"detail": f"{type(exc).__name__}: {exc}"},
#             )


# def _add_cors(app: FastAPI) -> None:
#     origins = list(settings.CORS_ORIGINS or [])
#     for o in (
#         "http://localhost:5173",
#         "http://localhost:5174",
#         "http://127.0.0.1:5173",
#         "http://127.0.0.1:5174",
#     ):
#         if o not in origins:
#             origins.append(o)

#     app.add_middleware(
#         CORSMiddleware,
#         allow_origins=origins,
#         allow_credentials=True,
#         allow_methods=["*"],
#         allow_headers=["*"],
#     )
#     app.add_middleware(CatchAllMiddleware)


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
#     os.makedirs("uploads/posts", exist_ok=True)
#     app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

#     app.include_router(api_router, prefix=settings.API_V1_PREFIX)
#     return app


# app = create_app()



# app/main.py
import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import (
    JSON, Boolean, Date, DateTime, Float, Integer, Numeric, String, Text, text,
)
from sqlalchemy.dialects.mysql import BIGINT
from starlette.middleware.base import BaseHTTPMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.seed import (
    seed_leave_types,
    seed_plans,
    seed_roles,          # ✅ imported
    seed_super_admin,
)
from app.db.base import Base
from app.db.session import engine
from app.exceptions import register_exception_handlers
import app.models  # noqa: F401
import app.models.n8n_automation  # noqa: F401

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

BIRTHDAY_CHECK_INTERVAL_SECONDS = 3600
BILLING_RENEWAL_INTERVAL_SECONDS = 6 * 3600
LOCATION_EVENT_INTERVAL_SECONDS = 60


# ─────────────────────────────────────────────────────────────
# DDL helpers
# ─────────────────────────────────────────────────────────────
def _column_ddl(col) -> str:
    t = col.type
    nullable = "" if col.nullable else " NOT NULL"
    if isinstance(t, Boolean):  return f"TINYINT(1){nullable}"
    if isinstance(t, Float):    return f"FLOAT{nullable}"
    if isinstance(t, Numeric):  return f"DECIMAL({t.precision or 12},{t.scale or 2}){nullable}"
    if isinstance(t, BIGINT):   return f"BIGINT UNSIGNED{nullable}"
    if isinstance(t, Integer):  return f"INT{nullable}"
    if isinstance(t, String):   return f"VARCHAR({t.length or 255}){nullable}"
    if isinstance(t, Text):     return f"TEXT{nullable}"
    if isinstance(t, Date):     return f"DATE{nullable}"
    if isinstance(t, DateTime): return f"DATETIME{nullable}"
    if isinstance(t, JSON):     return f"JSON{nullable}"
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
                    if isinstance(col.type, Numeric):
                        await conn.execute(
                            text(
                                f"UPDATE `{table.name}` "
                                f"SET `{col.name}` = 0 "
                                f"WHERE TRIM(COALESCE(CAST(`{col.name}` AS CHAR), '')) = ''"
                            )
                        )
                    continue
                try:
                    ddl = _column_ddl(col)
                    if col.name in ("created_at", "updated_at") and isinstance(col.type, DateTime):
                        ddl += " DEFAULT CURRENT_TIMESTAMP"
                    if table.name == "todos" and col.name in {"priority", "task_status"}:
                        ddl += " DEFAULT 'medium'" if col.name == "priority" else " DEFAULT 'todo'"
                    await conn.execute(
                        text(
                            f"ALTER TABLE `{table.name}` "
                            f"ADD COLUMN `{col.name}` {ddl}"
                        )
                    )
                    logger.info("Added column %s.%s", table.name, col.name)
                except Exception as exc:
                    logger.warning(
                        "Skipped ADD COLUMN %s.%s: %s", table.name, col.name, exc,
                    )


async def _ensure_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await _ensure_columns()


# ─────────────────────────────────────────────────────────────
# Background loops
# ─────────────────────────────────────────────────────────────
async def _birthday_loop():
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
    from app.services.birthday_service import create_birthday_posts

    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    while True:
        try:
            await create_birthday_posts(factory)
        except asyncio.CancelledError:
            logger.info("Birthday loop cancelled")
            raise
        except Exception as exc:
            logger.exception("Birthday check failed: %s", exc)
        await asyncio.sleep(BIRTHDAY_CHECK_INTERVAL_SECONDS)


async def _billing_renewal_loop():
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
    from app.api.jobs.billing_renewal import renew_due_subscriptions

    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    while True:
        try:
            n = await renew_due_subscriptions(factory)
            if n:
                logger.info("Billing renewal loop processed %s subscription(s).", n)
        except asyncio.CancelledError:
            logger.info("Billing renewal loop cancelled")
            raise
        except Exception as exc:
            logger.exception("Billing renewal failed: %s", exc)
        await asyncio.sleep(BILLING_RENEWAL_INTERVAL_SECONDS)


async def _location_event_loop():
    from app.services.location_event_service import location_event_publisher

    try:
        while True:
            try:
                await location_event_publisher.cleanup_expired()
                published = await location_event_publisher.publish_pending()
                if published:
                    logger.info("Published %s employee location event(s) to Kafka", published)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Could not publish employee location events")
            await asyncio.sleep(LOCATION_EVENT_INTERVAL_SECONDS)
    finally:
        await location_event_publisher.close()


async def _social_promotion_loop():
    from app.db.session import SessionLocal
    from app.services import platform_social_service as social

    while True:
        try:
            if not settings.N8N_SOCIAL_SCHEDULER_ONLY:
                async with SessionLocal() as session:
                    await social.publish_due(session)
                    await social.run_auto_promotion(session)
                    await session.commit()
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Social promotion loop failed")
        await asyncio.sleep(60)


async def _n8n_onboarding_loop():
    import httpx
    from app.db.session import SessionLocal
    from app.services.n8n_automation import configured, deliver_one

    async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
        while True:
            if configured():
                try:
                    async with SessionLocal() as session:
                        if await deliver_one(session, client):
                            continue
                except asyncio.CancelledError:
                    raise
                except Exception:
                    logger.exception("n8n onboarding delivery failed")
            await asyncio.sleep(30)


def _build_scheduler():
    """Daily stale-project audit via APScheduler (optional dependency)."""
    try:
        from apscheduler.schedulers.asyncio import AsyncIOScheduler
    except ImportError:
        logger.warning(
            "APScheduler not installed — stale-project audit disabled. "
            "Run `pip install apscheduler` to enable."
        )
        return None

    scheduler = AsyncIOScheduler()

    @scheduler.scheduled_job("cron", hour=9, minute=0, id="daily_project_audit")
    async def daily_project_audit():
        from sqlalchemy import select
        from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
        from app.models.company import Company
        from app.services.project_staleness import log_stale_projects

        logger.info("Running daily project audit")
        factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with factory() as session:
            try:
                companies = (await session.execute(select(Company))).scalars().all()
                for c in companies:
                    try:
                        n = await log_stale_projects(session, c.id, days=14)
                        if n:
                            logger.info(
                                "Stale audit: logged %d warnings for company %d",
                                n, c.id,
                            )
                    except Exception as exc:
                        logger.exception(
                            "Stale audit failed for company %s: %s", c.id, exc,
                        )
            except Exception as exc:
                logger.exception("Daily project audit crashed: %s", exc)

    return scheduler


# ─────────────────────────────────────────────────────────────
# Lifespan — seeds + background tasks
# ─────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)

    tasks: list[asyncio.Task] = []      # ✅ defined BEFORE use
    scheduler = None

    # 1) DB bootstrap + seeds
    try:
        await _ensure_tables()
        await seed_super_admin()
        await seed_leave_types()
        await seed_plans()
        await seed_roles()              # ✅ now imported
    except Exception as exc:
        logger.exception("Startup DB / seed task failed: %s", exc)

    # 2) Background loops — start even if seeds failed
    try:
        tasks.append(asyncio.create_task(_birthday_loop()))
        logger.info("Birthday loop started")
    except Exception as exc:
        logger.exception("Could not start birthday loop: %s", exc)

    try:
        tasks.append(asyncio.create_task(_billing_renewal_loop()))
        logger.info("Billing renewal loop started (every 6h)")
    except Exception as exc:
        logger.exception("Could not start billing renewal loop: %s", exc)

    tasks.append(asyncio.create_task(_location_event_loop()))
    tasks.append(asyncio.create_task(_n8n_onboarding_loop()))
    tasks.append(asyncio.create_task(_social_promotion_loop()))
    if settings.KAFKA_BOOTSTRAP_SERVERS:
        logger.info("Employee location Kafka publisher started")
    else:
        logger.warning(
            "Employee location Kafka delivery is disabled; "
            "set KAFKA_BOOTSTRAP_SERVERS to enable event delivery"
        )

    # 3) APScheduler
    try:
        scheduler = _build_scheduler()
        if scheduler is not None:
            scheduler.start()
            logger.info("Project audit scheduler started (daily @ 09:00)")
    except Exception as exc:
        logger.exception("Could not start project audit scheduler: %s", exc)
        scheduler = None

    # ───── runtime ─────
    yield

    # ───── shutdown ─────
    for t in tasks:
        if not t.done():
            t.cancel()
            try:
                await t
            except asyncio.CancelledError:
                pass

    if scheduler is not None:
        try:
            scheduler.shutdown(wait=False)
        except Exception:
            pass

    await engine.dispose()
    logger.info("Shutdown complete")


# ─────────────────────────────────────────────────────────────
# Middleware
# ─────────────────────────────────────────────────────────────
class CatchAllMiddleware(BaseHTTPMiddleware):
    """Return JSON body + CORS headers even when an endpoint raises."""

    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except Exception as exc:
            from app.db.session import _closed_transport

            if _closed_transport(exc):
                logger.warning("Database transport closed for %s %s", request.method, request.url.path)
                return JSONResponse(status_code=503, content={"detail": "Database connection temporarily unavailable. Please retry."}, headers={"Retry-After": "2"})
            logger.exception("Unhandled request failure for %s %s", request.method, request.url.path)
            return JSONResponse(
                status_code=500,
                content={"detail": "An unexpected server error occurred. Please retry."},
            )


def _add_cors(app: FastAPI) -> list[str]:
    origins = list(settings.CORS_ORIGINS or [])
    for origin in (
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "https://localhost",
        "https://www.rubichr.com",
    ):
        if origin not in origins:
            origins.append(origin)

    # Inner: catch-all so unhandled exceptions still return JSON
    app.add_middleware(CatchAllMiddleware)
    return origins


# ─────────────────────────────────────────────────────────────
# App factory
# ─────────────────────────────────────────────────────────────
def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
    )

    origins = _add_cors(app)
    register_exception_handlers(app)

    for path in ("uploads/chat", "uploads/posts", "uploads/projects", "uploads/social"):
        os.makedirs(path, exist_ok=True)

    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    # Outer: CORS wraps the fully-built app so headers survive 500s
    return CORSMiddleware(
        app=app,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


app = create_app()