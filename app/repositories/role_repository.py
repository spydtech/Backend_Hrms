# app/repositories/role_repository.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.role import Role, RolePermission


class RoleRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_for_company(self, company_id: int) -> list[Role]:
        res = await self.session.execute(
            select(Role).where(Role.company_id == company_id).order_by(Role.id)
        )
        return list(res.scalars().all())

    async def get(self, role_id: int, company_id: int) -> Role | None:
        res = await self.session.execute(
            select(Role).where(Role.id == role_id, Role.company_id == company_id)
        )
        return res.scalar_one_or_none()

    async def get_by_name(self, name: str, company_id: int) -> Role | None:
        res = await self.session.execute(
            select(Role).where(Role.name == name, Role.company_id == company_id)
        )
        return res.scalar_one_or_none()

    async def create(self, company_id, *, name, description, kind, perms) -> Role:
        role = Role(company_id=company_id, name=name, description=description, kind=kind, is_active=True)
        self.session.add(role)
        await self.session.flush()
        for key, allowed in perms.items():
            self.session.add(RolePermission(role_id=role.id, permission_key=key, allowed=allowed))
        await self.session.flush()
        await self.session.refresh(role, attribute_names=["permissions"])
        return role

    async def replace_permissions(self, role, perms) -> None:
        for p in list(role.permissions):
            await self.session.delete(p)
        await self.session.flush()
        for key, allowed in perms.items():
            self.session.add(RolePermission(role_id=role.id, permission_key=key, allowed=allowed))
        await self.session.flush()
        await self.session.refresh(role, attribute_names=["permissions"])