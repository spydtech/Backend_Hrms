# from sqlalchemy import select

# from app.models.user import User
# from app.repositories.base import BaseRepository


# class UserRepository(BaseRepository[User]):
#     model = User

#     async def get_by_email(self, email: str) -> User | None:
#         result = await self.session.execute(select(User).where(User.email == email))
#         return result.scalar_one_or_none()




# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession
# from app.models.user import User

# class UserRepository:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     async def get(self, user_id: int) -> User | None:
#         return await self.session.get(User, user_id)

#     async def get_by_email(self, email: str) -> User | None:
#         stmt = select(User).where(User.email == email)
#         return (await self.session.execute(stmt)).scalar_one_or_none()

#     async def create(self, **kwargs) -> User:
#         user = User(**kwargs)
#         self.session.add(user)
#         await self.session.flush()
#         return user

#     async def list(self, offset: int = 0, limit: int = 100) -> list[User]:
#         stmt = select(User).offset(offset).limit(limit)
#         return list((await self.session.execute(stmt)).scalars().all())

#     # ✅ NEW: Filter users by company
#     async def list_by_company(self, company_id: int, offset: int = 0, limit: int = 100) -> list[User]:
#         stmt = select(User).where(User.company_id == company_id).offset(offset).limit(limit)
#         return list((await self.session.execute(stmt)).scalars().all())






# from sqlalchemy import select, func
# from sqlalchemy.ext.asyncio import AsyncSession
# from app.models.user import User, UserRole

# class UserRepository:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     async def get(self, user_id: int) -> User | None:
#         return await self.session.get(User, user_id)

#     async def get_by_email(self, email: str) -> User | None:
#         stmt = select(User).where(User.email == email)
#         return (await self.session.execute(stmt)).scalar_one_or_none()

#     async def create(self, **kwargs) -> User:
#         user = User(**kwargs)
#         self.session.add(user)
#         await self.session.flush()
#         return user

#     async def list(self, offset: int = 0, limit: int = 100) -> list[User]:
#         stmt = select(User).offset(offset).limit(limit)
#         return list((await self.session.execute(stmt)).scalars().all())

#     async def list_by_company(self, company_id: int, offset: int = 0, limit: int = 100) -> list[User]:
#         stmt = select(User).where(User.company_id == company_id).offset(offset).limit(limit)
#         return list((await self.session.execute(stmt)).scalars().all())

#     # ✅ Count users per company and role to generate sequential IDs
#     async def count_by_company_and_role(self, company_id: int, role: UserRole) -> int:
#         stmt = select(func.count()).select_from(User).where(User.company_id == company_id, User.role == role)
#         return (await self.session.execute(stmt)).scalar_one()





from __future__ import annotations

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ── single-row reads ─────────────────────────────────────────────
    async def get(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    # ── write ────────────────────────────────────────────────────────
    async def create(self, **kwargs) -> User:
        user = User(**kwargs)
        self.session.add(user)
        await self.session.flush()
        return user

    # ── paginated reads ──────────────────────────────────────────────
    # NOTE: was previously named `list` — that shadowed the builtin
    # inside the class body, which caused:
    #   TypeError: 'function' object is not subscriptable
    # on the very next method's `-> list[User]` annotation.
    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> list[User]:
        stmt = select(User).offset(offset).limit(limit)
        return list((await self.session.execute(stmt)).scalars().all())

    async def list_by_company(
        self,
        company_id: int,
        offset: int = 0,
        limit: int = 100,
    ) -> list[User]:
        stmt = (
            select(User)
            .where(User.company_id == company_id)
            .offset(offset)
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    # ── aggregates ───────────────────────────────────────────────────
    async def count_by_company_and_role(
        self, company_id: int, role: UserRole
    ) -> int:
        stmt = (
            select(func.count())
            .select_from(User)
            .where(User.company_id == company_id, User.role == role)
        )
        return (await self.session.execute(stmt)).scalar_one()
