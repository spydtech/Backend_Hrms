# app/api/v1/endpoints/timesheet.py
from fastapi import APIRouter, Query, status
from sqlalchemy import select

from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.department import Department
from app.models.project import Project
from app.models.timesheet import (
    TimesheetDepartmentRule,
    TimesheetHourType,
    TimesheetNotificationSettings,
    TimesheetProjectRule,
)
from app.models.user import UserRole
from app.repositories.timesheet_repository import TimesheetRepository
from app.schemas.timesheet import (
    ActivityRead,
    DepartmentRuleCreate,
    DepartmentRuleRead,
    DepartmentRuleUpdate,
    HourTypeCreate,
    HourTypeRead,
    HourTypeUpdate,
    NotificationSettingsRead,
    NotificationSettingsUpdate,
    ProjectRuleCreate,
    ProjectRuleRead,
    ProjectRuleUpdate,
    TimesheetSettingsBundle,
)

router = APIRouter(prefix="/timesheet-settings", tags=["Timesheet Settings"])

MANAGE_ROLES = (
    UserRole.super_admin,
    UserRole.company_admin,
    UserRole.admin,
    UserRole.hr_admin,
    UserRole.hr,
)


def _require_manage(user):
    if user.role not in MANAGE_ROLES:
        raise ForbiddenError("You cannot manage timesheet settings")


# ─────────────────────────────────────────────────────────────
# BUNDLE — one call to load everything the frontend needs
# ─────────────────────────────────────────────────────────────
@router.get("", response_model=TimesheetSettingsBundle)
async def get_full_settings(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = TimesheetRepository(session)

    notif = await repo.get_notifications(company.id)
    if not notif:
        notif = TimesheetNotificationSettings(company_id=company.id)
        session.add(notif)
        await session.commit()
        await session.refresh(notif)

    dept_rules = await repo.list_department_rules(company.id)
    proj_rules = await repo.list_project_rules(company.id)
    hour_types = await repo.list_hour_types(company.id)
    activities = await repo.list_activities(company.id, limit=30)

    return TimesheetSettingsBundle(
        notifications=NotificationSettingsRead.model_validate(notif),
        departments=[
            DepartmentRuleRead(
                id=r.id,
                department_id=r.department_id,
                department_name=r.department.name if r.department else "",
                department_code=r.department.code if r.department else None,
                approver=r.approver,
                max_weekly_hours=r.max_weekly_hours,
                require_approval=r.require_approval,
                status=r.status,
            )
            for r in dept_rules
        ],
        projects=[
            ProjectRuleRead(
                id=r.id,
                project_id=r.project_id,
                project_name=r.project.project_name if r.project else "",
                project_code=r.project_code or (r.project.project_name if r.project else None),
                billing_type=r.billing_type,
                budget_hours=r.budget_hours,
                status=r.status,
            )
            for r in proj_rules
        ],
        hourTypes=[HourTypeRead.model_validate(h) for h in hour_types],
        activities=[
            ActivityRead(
                id=a.id,
                description=a.description,
                category=a.category,
                actor_id=a.actor_id,
                actor_name=a.actor.name if a.actor else None,
                created_at=a.created_at,
            )
            for a in activities
        ],
    )


# ─────────────────────────────────────────────────────────────
# NOTIFICATIONS
# ─────────────────────────────────────────────────────────────
@router.get("/notifications", response_model=NotificationSettingsRead)
async def get_notifications(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = TimesheetRepository(session)
    notif = await repo.get_notifications(company.id)
    if not notif:
        notif = TimesheetNotificationSettings(company_id=company.id)
        session.add(notif)
        await session.commit()
        await session.refresh(notif)
    return NotificationSettingsRead.model_validate(notif)


@router.put("/notifications", response_model=NotificationSettingsRead)
async def update_notifications(
    payload: NotificationSettingsUpdate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)

    notif = await repo.get_notifications(company.id)
    if not notif:
        notif = TimesheetNotificationSettings(company_id=company.id)
        session.add(notif)

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(notif, key, value)
    notif.updated_by_id = user.id

    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description="Updated timesheet notification preferences",
        category="notifications",
    )

    await session.commit()
    await session.refresh(notif)
    return NotificationSettingsRead.model_validate(notif)


# ─────────────────────────────────────────────────────────────
# DEPARTMENT RULES
# ─────────────────────────────────────────────────────────────
@router.get("/departments", response_model=list[DepartmentRuleRead])
async def list_department_rules(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = TimesheetRepository(session)
    rows = await repo.list_department_rules(company.id)
    return [
        DepartmentRuleRead(
            id=r.id,
            department_id=r.department_id,
            department_name=r.department.name if r.department else "",
            department_code=r.department.code if r.department else None,
            approver=r.approver,
            max_weekly_hours=r.max_weekly_hours,
            require_approval=r.require_approval,
            status=r.status,
        )
        for r in rows
    ]


@router.post(
    "/departments",
    response_model=DepartmentRuleRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_department_rule(
    payload: DepartmentRuleCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)

    res = await session.execute(
        select(Department).where(
            Department.id == payload.department_id,
            Department.company_id == company.id,
        )
    )
    dept = res.scalar_one_or_none()
    if not dept:
        raise NotFoundError("Department not found in your company")

    repo = TimesheetRepository(session)
    if await repo.get_department_rule_by_dept(payload.department_id, company.id):
        raise ConflictError(
            f"A timesheet rule for '{dept.name}' already exists. Edit it instead."
        )

    rule = TimesheetDepartmentRule(
        company_id=company.id,
        department_id=payload.department_id,
        approver=payload.approver,
        max_weekly_hours=payload.max_weekly_hours,
        require_approval=payload.require_approval,
        status=payload.status,
    )
    session.add(rule)

    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Added department timesheet rule: {dept.name}",
        category="departments",
    )

    await session.commit()
    await session.refresh(rule)
    return DepartmentRuleRead(
        id=rule.id,
        department_id=rule.department_id,
        department_name=dept.name,
        department_code=dept.code,
        approver=rule.approver,
        max_weekly_hours=rule.max_weekly_hours,
        require_approval=rule.require_approval,
        status=rule.status,
    )


@router.put("/departments/{rule_id}", response_model=DepartmentRuleRead)
async def update_department_rule(
    rule_id: int,
    payload: DepartmentRuleUpdate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    rule = await repo.get_department_rule(rule_id, company.id)
    if not rule:
        raise NotFoundError("Department rule not found")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(rule, key, value)

    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Updated department timesheet rule: {rule.department.name if rule.department else rule_id}",
        category="departments",
    )

    await session.commit()
    await session.refresh(rule)
    return DepartmentRuleRead(
        id=rule.id,
        department_id=rule.department_id,
        department_name=rule.department.name if rule.department else "",
        department_code=rule.department.code if rule.department else None,
        approver=rule.approver,
        max_weekly_hours=rule.max_weekly_hours,
        require_approval=rule.require_approval,
        status=rule.status,
    )


@router.patch("/departments/{rule_id}/toggle", response_model=DepartmentRuleRead)
async def toggle_department_rule(
    rule_id: int,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    rule = await repo.get_department_rule(rule_id, company.id)
    if not rule:
        raise NotFoundError("Department rule not found")
    rule.status = "Inactive" if rule.status == "Active" else "Active"
    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Marked department rule {rule.department.name if rule.department else rule_id} as {rule.status}",
        category="departments",
    )
    await session.commit()
    await session.refresh(rule)
    return DepartmentRuleRead(
        id=rule.id,
        department_id=rule.department_id,
        department_name=rule.department.name if rule.department else "",
        department_code=rule.department.code if rule.department else None,
        approver=rule.approver,
        max_weekly_hours=rule.max_weekly_hours,
        require_approval=rule.require_approval,
        status=rule.status,
    )


@router.delete("/departments/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department_rule(
    rule_id: int,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    rule = await repo.get_department_rule(rule_id, company.id)
    if not rule:
        raise NotFoundError("Department rule not found")
    label = rule.department.name if rule.department else f"#{rule_id}"
    await session.delete(rule)
    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Deleted department timesheet rule: {label}",
        category="departments",
    )
    await session.commit()
    return None


# ─────────────────────────────────────────────────────────────
# PROJECT RULES
# ─────────────────────────────────────────────────────────────
@router.get("/projects", response_model=list[ProjectRuleRead])
async def list_project_rules(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = TimesheetRepository(session)
    rows = await repo.list_project_rules(company.id)
    return [
        ProjectRuleRead(
            id=r.id,
            project_id=r.project_id,
            project_name=r.project.project_name if r.project else "",
            project_code=r.project_code or (r.project.project_name if r.project else None),
            billing_type=r.billing_type,
            budget_hours=r.budget_hours,
            status=r.status,
        )
        for r in rows
    ]


@router.post(
    "/projects",
    response_model=ProjectRuleRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_project_rule(
    payload: ProjectRuleCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)

    res = await session.execute(
        select(Project).where(
            Project.id == payload.project_id,
            Project.company_id == company.id,
        )
    )
    project = res.scalar_one_or_none()
    if not project:
        raise NotFoundError("Project not found in your company")

    repo = TimesheetRepository(session)
    if await repo.get_project_rule_by_project(payload.project_id, company.id):
        raise ConflictError(
            f"A timesheet rule for '{project.project_name}' already exists. Edit it instead."
        )

    rule = TimesheetProjectRule(
        company_id=company.id,
        project_id=payload.project_id,
        project_code=payload.project_code,
        billing_type=payload.billing_type,
        budget_hours=payload.budget_hours,
        status=payload.status,
    )
    session.add(rule)

    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Added project timesheet: {project.project_name}",
        category="projects",
    )

    await session.commit()
    await session.refresh(rule)
    return ProjectRuleRead(
        id=rule.id,
        project_id=rule.project_id,
        project_name=project.project_name,
        project_code=rule.project_code,
        billing_type=rule.billing_type,
        budget_hours=rule.budget_hours,
        status=rule.status,
    )


@router.put("/projects/{rule_id}", response_model=ProjectRuleRead)
async def update_project_rule(
    rule_id: int,
    payload: ProjectRuleUpdate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    rule = await repo.get_project_rule(rule_id, company.id)
    if not rule:
        raise NotFoundError("Project rule not found")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(rule, key, value)

    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Updated project timesheet: {rule.project.project_name if rule.project else rule_id}",
        category="projects",
    )

    await session.commit()
    await session.refresh(rule)
    return ProjectRuleRead(
        id=rule.id,
        project_id=rule.project_id,
        project_name=rule.project.project_name if rule.project else "",
        project_code=rule.project_code,
        billing_type=rule.billing_type,
        budget_hours=rule.budget_hours,
        status=rule.status,
    )


@router.patch("/projects/{rule_id}/toggle", response_model=ProjectRuleRead)
async def toggle_project_rule(
    rule_id: int,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    rule = await repo.get_project_rule(rule_id, company.id)
    if not rule:
        raise NotFoundError("Project rule not found")
    rule.status = "Inactive" if rule.status == "Active" else "Active"
    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Marked project {rule.project.project_name if rule.project else rule_id} as {rule.status}",
        category="projects",
    )
    await session.commit()
    await session.refresh(rule)
    return ProjectRuleRead(
        id=rule.id,
        project_id=rule.project_id,
        project_name=rule.project.project_name if rule.project else "",
        project_code=rule.project_code,
        billing_type=rule.billing_type,
        budget_hours=rule.budget_hours,
        status=rule.status,
    )


@router.delete("/projects/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project_rule(
    rule_id: int,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    rule = await repo.get_project_rule(rule_id, company.id)
    if not rule:
        raise NotFoundError("Project rule not found")
    label = rule.project.project_name if rule.project else f"#{rule_id}"
    await session.delete(rule)
    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Deleted project timesheet: {label}",
        category="projects",
    )
    await session.commit()
    return None


# ─────────────────────────────────────────────────────────────
# HOUR TYPES
# ─────────────────────────────────────────────────────────────
@router.get("/hour-types", response_model=list[HourTypeRead])
async def list_hour_types(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = TimesheetRepository(session)
    rows = await repo.list_hour_types(company.id)
    return [HourTypeRead.model_validate(h) for h in rows]


@router.post(
    "/hour-types",
    response_model=HourTypeRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_hour_type(
    payload: HourTypeCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)

    code = payload.code.strip().upper()
    if await repo.get_hour_type_by_code(code, company.id):
        raise ConflictError(f"Hour type code '{code}' already exists")

    hour = TimesheetHourType(
        company_id=company.id,
        name=payload.name.strip(),
        code=code,
        multiplier=payload.multiplier,
        billable=payload.billable,
        status=payload.status,
    )
    session.add(hour)
    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Added hour type: {payload.name}",
        category="hourTypes",
    )
    await session.commit()
    await session.refresh(hour)
    return HourTypeRead.model_validate(hour)


@router.put("/hour-types/{hour_type_id}", response_model=HourTypeRead)
async def update_hour_type(
    hour_type_id: int,
    payload: HourTypeUpdate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    hour = await repo.get_hour_type(hour_type_id, company.id)
       # ── update_hour_type body continued ─────────────────────
    if not hour:
        raise NotFoundError("Hour type not found")

    data = payload.model_dump(exclude_unset=True)
    if "code" in data and data["code"]:
        new_code = data["code"].strip().upper()
        if new_code != hour.code:
            clash = await repo.get_hour_type_by_code(new_code, company.id)
            if clash and clash.id != hour.id:
                raise ConflictError(f"Hour type code '{new_code}' already exists")
        data["code"] = new_code
    if "name" in data and data["name"]:
        data["name"] = data["name"].strip()

    for key, value in data.items():
        setattr(hour, key, value)

    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Updated hour type: {hour.name}",
        category="hourTypes",
    )

    await session.commit()
    await session.refresh(hour)
    return HourTypeRead.model_validate(hour)


@router.patch("/hour-types/{hour_type_id}/toggle", response_model=HourTypeRead)
async def toggle_hour_type(
    hour_type_id: int,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    hour = await repo.get_hour_type(hour_type_id, company.id)
    if not hour:
        raise NotFoundError("Hour type not found")
    hour.status = "Inactive" if hour.status == "Active" else "Active"
    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Marked hour type {hour.name} as {hour.status}",
        category="hourTypes",
    )
    await session.commit()
    await session.refresh(hour)
    return HourTypeRead.model_validate(hour)


@router.delete("/hour-types/{hour_type_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_hour_type(
    hour_type_id: int,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = TimesheetRepository(session)
    hour = await repo.get_hour_type(hour_type_id, company.id)
    if not hour:
        raise NotFoundError("Hour type not found")
    label = hour.name
    await session.delete(hour)
    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description=f"Deleted hour type: {label}",
        category="hourTypes",
    )
    await session.commit()
    return None


# ─────────────────────────────────────────────────────────────
# ACTIVITIES
# ─────────────────────────────────────────────────────────────
@router.get("/activities", response_model=list[ActivityRead])
async def list_activities(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
    limit: int = Query(30, ge=1, le=200),
):
    repo = TimesheetRepository(session)
    rows = await repo.list_activities(company.id, limit=limit)
    return [
        ActivityRead(
            id=a.id,
            description=a.description,
            category=a.category,
            actor_id=a.actor_id,
            actor_name=a.actor.name if a.actor else None,
            created_at=a.created_at,
        )
        for a in rows
    ]


# ─────────────────────────────────────────────────────────────
# SEED DEFAULTS — helper the frontend can call on first load
# ─────────────────────────────────────────────────────────────
@router.post("/seed-defaults", response_model=TimesheetSettingsBundle)
async def seed_defaults(
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    """
    Idempotent: creates the notification row + default hour types
    (REG / OT / HOL) if they don't exist yet.
    """
    _require_manage(user)
    repo = TimesheetRepository(session)

    # notifications
    notif = await repo.get_notifications(company.id)
    if not notif:
        notif = TimesheetNotificationSettings(company_id=company.id)
        session.add(notif)
        await session.flush()

    # default hour types
    defaults = [
        ("Regular Hours", "REG", "1.0x", True),
        ("Overtime", "OT", "1.5x", True),
        ("Holiday / Weekend", "HOL", "2.0x", False),
    ]
    for name, code, mult, billable in defaults:
        existing = await repo.get_hour_type_by_code(code, company.id)
        if not existing:
            session.add(
                TimesheetHourType(
                    company_id=company.id,
                    name=name,
                    code=code,
                    multiplier=mult,
                    billable=billable,
                    status="Active",
                )
            )

    repo.log(
        company_id=company.id,
        actor_id=user.id,
        description="Seeded default timesheet settings",
        category="system",
    )

    await session.commit()

    # return the full bundle using the same code path as GET /
    return await get_full_settings(session, user, company)