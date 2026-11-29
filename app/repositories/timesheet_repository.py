# app/repositories/timesheet_repository.py
from sqlalchemy import select

from app.models.timesheet import (
    TimesheetActivity,
    TimesheetDepartmentRule,
    TimesheetHourType,
    TimesheetNotificationSettings,
    TimesheetProjectRule,
)


class TimesheetRepository:
    def __init__(self, session):
        self.session = session

    # ── Notifications ─────────────────────────────────────
    async def get_notifications(self, company_id: int):
        stmt = select(TimesheetNotificationSettings).where(
            TimesheetNotificationSettings.company_id == company_id
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    # ── Department rules ─────────────────────────────────
    async def list_department_rules(self, company_id: int):
        stmt = (
            select(TimesheetDepartmentRule)
            .where(TimesheetDepartmentRule.company_id == company_id)
            .order_by(TimesheetDepartmentRule.id)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_department_rule(self, rule_id: int, company_id: int):
        stmt = select(TimesheetDepartmentRule).where(
            TimesheetDepartmentRule.id == rule_id,
            TimesheetDepartmentRule.company_id == company_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_department_rule_by_dept(self, department_id: int, company_id: int):
        stmt = select(TimesheetDepartmentRule).where(
            TimesheetDepartmentRule.department_id == department_id,
            TimesheetDepartmentRule.company_id == company_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    # ── Project rules ────────────────────────────────────
    async def list_project_rules(self, company_id: int):
        stmt = (
            select(TimesheetProjectRule)
            .where(TimesheetProjectRule.company_id == company_id)
            .order_by(TimesheetProjectRule.id)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_project_rule(self, rule_id: int, company_id: int):
        stmt = select(TimesheetProjectRule).where(
            TimesheetProjectRule.id == rule_id,
            TimesheetProjectRule.company_id == company_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_project_rule_by_project(self, project_id: int, company_id: int):
        stmt = select(TimesheetProjectRule).where(
            TimesheetProjectRule.project_id == project_id,
            TimesheetProjectRule.company_id == company_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    # ── Hour types ───────────────────────────────────────
    async def list_hour_types(self, company_id: int):
        stmt = (
            select(TimesheetHourType)
            .where(TimesheetHourType.company_id == company_id)
            .order_by(TimesheetHourType.id)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_hour_type(self, hour_type_id: int, company_id: int):
        stmt = select(TimesheetHourType).where(
            TimesheetHourType.id == hour_type_id,
            TimesheetHourType.company_id == company_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_hour_type_by_code(self, code: str, company_id: int):
        stmt = select(TimesheetHourType).where(
            TimesheetHourType.code == code,
            TimesheetHourType.company_id == company_id,
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    # ── Activities ───────────────────────────────────────
    async def list_activities(self, company_id: int, limit: int = 50):
        stmt = (
            select(TimesheetActivity)
            .where(TimesheetActivity.company_id == company_id)
            .order_by(TimesheetActivity.created_at.desc())
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    def log(
        self,
        company_id: int,
        actor_id: int | None,
        description: str,
        category: str | None = None,
        meta: dict | None = None,
    ):
        row = TimesheetActivity(
            company_id=company_id,
            actor_id=actor_id,
            description=description,
            category=category,
            meta=meta,
        )
        self.session.add(row)
        return row