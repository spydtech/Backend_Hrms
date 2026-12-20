import pytest
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.seed import seed_roles_for_company
from app.models.role import Role, RolePermission
from app.repositories.role_repository import RoleRepository
from app.schemas.role import role_to_response


@pytest.mark.asyncio
async def test_seed_and_custom_roles_work_with_strict_legacy_schema():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.execute(text("""
                CREATE TABLE roles (
                    id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL,
                    name VARCHAR(80) NOT NULL, description TEXT, kind VARCHAR(20) NOT NULL,
                    is_active BOOLEAN NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """))
            await conn.execute(text("""
                CREATE TABLE role_permissions (
                    id INTEGER PRIMARY KEY, role_id INTEGER NOT NULL,
                    permission_key VARCHAR(120) NOT NULL, allowed BOOLEAN NOT NULL
                )
            """))
        factory = async_sessionmaker(engine, expire_on_commit=False)
        async with factory() as session:
            await seed_roles_for_company(session, company_id=1)
            await seed_roles_for_company(session, company_id=1)
            roles = (await session.execute(select(Role))).scalars().all()
            assert roles
            assert all(role.is_active is True for role in roles)
            assert all(role_to_response(role).is_active for role in roles)
            assert (await session.execute(select(RolePermission))).scalars().all()
            assert len({role.name for role in roles}) == len(roles)

            role = await RoleRepository(session).create(
                1, name="Custom", description=None, kind="custom", perms={"example": True},
            )
            await session.commit()
            assert role.is_active is True
            assert role_to_response(role).permissions == {"example": True}
    finally:
        await engine.dispose()
