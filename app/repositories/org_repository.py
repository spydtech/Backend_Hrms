# # app/repositories/org_repository.py
# from sqlalchemy import func, select

# from app.models.branch import Branch
# from app.models.department import Department
# from app.models.designation import Designation
# from app.models.employee_org import EmployeeOrg
# from app.models.team import Team


# class OrgRepository:
#     def __init__(self, session):
#         self.session = session

#     # ── Departments ──────────────────────────────────────
#     async def list_departments(self, company_id: int):
#         stmt = (
#             select(Department)
#             .where(
#                 Department.company_id == company_id,
#                 Department.is_active.is_(True),
#             )
#             .order_by(Department.name)
#         )
#         return list((await self.session.execute(stmt)).scalars().all())

#     async def get_department(self, dept_id: int, company_id: int):
#         stmt = select(Department).where(
#             Department.id == dept_id,
#             Department.company_id == company_id,
#         )
#         return (await self.session.execute(stmt)).scalar_one_or_none()

#     async def department_headcount(self, dept_id: int, company_id: int) -> int:
#         stmt = (
#             select(func.count())
#             .select_from(EmployeeOrg)
#             .where(
#                 EmployeeOrg.department_id == dept_id,
#                 EmployeeOrg.company_id == company_id,
#                 EmployeeOrg.is_active.is_(True),
#             )
#         )
#         return (await self.session.execute(stmt)).scalar_one()

#     # ── Teams ────────────────────────────────────────────
#     async def list_teams(self, company_id: int, department_id: int | None = None):
#         stmt = select(Team).where(Team.company_id == company_id)
#         if department_id:
#             stmt = stmt.where(Team.department_id == department_id)
#         stmt = stmt.order_by(Team.team_name)
#         return list((await self.session.execute(stmt)).scalars().all())

#     # ── Designations / Branches ─────────────────────────
#     async def list_designations(self, company_id: int):
#         stmt = (
#             select(Designation)
#             .where(
#                 Designation.company_id == company_id,
#                 Designation.is_active.is_(True),
#             )
#             .order_by(Designation.title)
#         )
#         return list((await self.session.execute(stmt)).scalars().all())

#     async def list_branches(self, company_id: int):
#         stmt = (
#             select(Branch)
#             .where(Branch.company_id == company_id, Branch.is_active.is_(True))
#             .order_by(Branch.name)
#         )
#         return list((await self.session.execute(stmt)).scalars().all())

#     # ── EmployeeOrg ─────────────────────────────────────
#     async def get_employee_org(self, user_id: int, company_id: int):
#         stmt = select(EmployeeOrg).where(
#             EmployeeOrg.user_id == user_id,
#             EmployeeOrg.company_id == company_id,
#         )
#         return (await self.session.execute(stmt)).scalar_one_or_none()

#     async def list_employee_org(self, company_id: int):
#         stmt = select(EmployeeOrg).where(
#             EmployeeOrg.company_id == company_id,
#             EmployeeOrg.is_active.is_(True),
#         )
#         return list((await self.session.execute(stmt)).scalars().all())





# app/repositories/org_repository.py
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models.branch import Branch
from app.models.department import Department
from app.models.designation import Designation
from app.models.employee_org import EmployeeOrg
from app.models.team import Team


class OrgRepository:
    def __init__(self, session):
        self.session = session

    # ── Departments ────────────────────────────────────────
    async def list_departments(self, company_id: int):
        stmt = (
            select(Department)
            .where(Department.company_id == company_id)
            .options(selectinload(Department.head))
            .order_by(Department.name)
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def get_department(self, dept_id: int, company_id: int):
        stmt = (
            select(Department)
            .where(
                Department.id == dept_id,
                Department.company_id == company_id,
            )
            .options(selectinload(Department.head))
        )
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def department_headcount(self, dept_id: int, company_id: int) -> int:
        stmt = select(func.count(EmployeeOrg.id)).where(
            EmployeeOrg.department_id == dept_id,
            EmployeeOrg.company_id == company_id,
        )
        res = await self.session.execute(stmt)
        return int(res.scalar() or 0)

    # ── Teams ─────────────────────────────────────────────
    async def list_teams(self, company_id: int, department_id: int | None = None):
        stmt = select(Team).where(Team.company_id == company_id)
        if department_id is not None:
            stmt = stmt.where(Team.department_id == department_id)
        stmt = stmt.order_by(Team.team_name)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # ── Designations ──────────────────────────────────────
    async def list_designations(self, company_id: int):
        stmt = (
            select(Designation)
            .where(Designation.company_id == company_id)
            .order_by(Designation.title)
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # ── Branches ──────────────────────────────────────────
    async def list_branches(self, company_id: int):
        stmt = (
            select(Branch)
            .where(Branch.company_id == company_id)
            .order_by(Branch.name)
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # ── EmployeeOrg ───────────────────────────────────────
    async def get_employee_org(self, user_id: int, company_id: int):
        stmt = (
            select(EmployeeOrg)
            .where(
                EmployeeOrg.user_id == user_id,
                EmployeeOrg.company_id == company_id,
            )
            .options(
                selectinload(EmployeeOrg.user),
                selectinload(EmployeeOrg.manager),
                selectinload(EmployeeOrg.department),
                selectinload(EmployeeOrg.team),
                selectinload(EmployeeOrg.designation),
                selectinload(EmployeeOrg.branch),
            )
        )
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def list_employee_org(self, company_id: int):
        stmt = (
            select(EmployeeOrg)
            .where(EmployeeOrg.company_id == company_id)
            .options(
                selectinload(EmployeeOrg.user),
                selectinload(EmployeeOrg.manager),
                selectinload(EmployeeOrg.department),
                selectinload(EmployeeOrg.team),
                selectinload(EmployeeOrg.designation),
                selectinload(EmployeeOrg.branch),
            )
            .order_by(EmployeeOrg.id)
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()