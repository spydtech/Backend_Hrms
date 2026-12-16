from __future__ import annotations

from datetime import date, datetime, timedelta
import re

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import aliased

from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.models.attendance import Attendance
from app.models.department import Department
from app.models.employee_org import EmployeeOrg
from app.models.hiring import JobOpening
from app.models.performance_review import PerformanceReview
from app.models.people_growth import (
    EmployeeFeedback, EmployeeObjective, EmployeeSkill, InternalTalentRole,
)
from app.models.user import User, UserRole

router = APIRouter(prefix="/people", tags=["People growth"])
HR_ROLES = {
    UserRole.super_admin,
    UserRole.company_admin,
    UserRole.admin,
    UserRole.hr_admin,
    UserRole.hr,
}


def _require_hr(user: User) -> None:
    if user.role not in HR_ROLES:
        raise HTTPException(status_code=403, detail="HR access required")


def _user_in_company(user: User, company_id: int) -> bool:
    return user.company_id == company_id and user.is_active


class SkillCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)
    proficiency: int = Field(default=3, ge=1, le=5)
    interested_in_learning: bool = False
    user_id: int | None = Field(default=None, gt=0)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Skill name cannot be blank")
        return value


class InternalRoleCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=2, max_length=200)
    department: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=150)
    description: str | None = Field(default=None, max_length=5000)
    required_skills: list[str] = Field(min_length=1, max_length=30)

    @field_validator("required_skills")
    @classmethod
    def clean_required_skills(cls, values: list[str]) -> list[str]:
        cleaned = []
        seen = set()
        for value in values:
            name = " ".join(value.split())
            if not name or len(name) > 100:
                raise ValueError("Each required skill must be 1–100 characters")
            key = name.casefold()
            if key not in seen:
                cleaned.append(name)
                seen.add(key)
        return cleaned


class KeyResultInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=2, max_length=500)
    progress: int = Field(default=0, ge=0, le=100)

    @field_validator("text")
    @classmethod
    def clean_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Key result cannot be blank")
        return value


class ObjectiveCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    period_start: date
    period_end: date
    key_results: list[KeyResultInput] = Field(min_length=1, max_length=10)
    owner_user_id: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_period(self):
        if self.period_end < self.period_start:
            raise ValueError("period_end must be on or after period_start")
        return self


class ObjectiveUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    period_start: date | None = None
    period_end: date | None = None
    key_results: list[KeyResultInput] | None = Field(default=None, min_length=1, max_length=10)
    status: str | None = None

    @field_validator("status")
    @classmethod
    def valid_status(cls, value):
        if value is not None and value not in {"active", "completed"}:
            raise ValueError("status must be active or completed")
        return value


class FeedbackCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject_user_id: int = Field(gt=0)
    feedback_type: str = Field(default="continuous")
    message: str = Field(min_length=5, max_length=5000)

    @field_validator("feedback_type")
    @classmethod
    def valid_feedback_type(cls, value):
        if value not in {"continuous", "360"}:
            raise ValueError("feedback_type must be continuous or 360")
        return value

    @field_validator("message")
    @classmethod
    def clean_message(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Feedback cannot be blank")
        return value


def _skill_dict(skill: EmployeeSkill, employee_name: str | None = None) -> dict:
    return {
        "id": skill.id,
        "user_id": skill.user_id,
        "employee_name": employee_name,
        "name": skill.name,
        "proficiency": skill.proficiency,
        "interested_in_learning": skill.interested_in_learning,
        "created_at": skill.created_at,
    }


@router.get("/skills")
async def list_skills(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
    user_id: int | None = Query(default=None, gt=0),
):
    target_id = user_id or current_user.id
    if target_id != current_user.id:
        _require_hr(current_user)
    target = await session.get(User, target_id)
    if not target or not _user_in_company(target, company.id):
        raise HTTPException(status_code=404, detail="Employee not found")

    statement = (
        select(EmployeeSkill, User.name)
        .join(User, User.id == EmployeeSkill.user_id)
        .where(
            EmployeeSkill.company_id == company.id,
            EmployeeSkill.user_id == target_id,
        )
        .order_by(EmployeeSkill.name)
    )
    return [_skill_dict(row, name) for row, name in (await session.execute(statement)).all()]


@router.get("/colleagues")
async def list_colleagues(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany
):
    rows = (await session.execute(
        select(User.id, User.name, User.designation)
        .where(
            User.company_id == company.id,
            User.is_active.is_(True),
            User.id != current_user.id,
            User.role != UserRole.super_admin,
        )
        .order_by(User.name)
        .limit(1000)
    )).all()
    return [
        {"id": user_id, "name": name, "designation": designation}
        for user_id, name, designation in rows
    ]


@router.get("/skills/directory")
async def skills_directory(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany
):
    _require_hr(current_user)
    statement = (
        select(EmployeeSkill, User.name, User.designation)
        .join(User, User.id == EmployeeSkill.user_id)
        .where(EmployeeSkill.company_id == company.id, User.is_active.is_(True))
        .order_by(User.name, EmployeeSkill.name)
        .limit(2000)
    )
    return [
        {**_skill_dict(row, name), "designation": designation}
        for row, name, designation in (await session.execute(statement)).all()
    ]


@router.post("/skills", status_code=201)
async def add_skill(
    payload: SkillCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    target_id = payload.user_id or current_user.id
    if target_id != current_user.id:
        _require_hr(current_user)
    target = await session.get(User, target_id)
    if not target or not _user_in_company(target, company.id):
        raise HTTPException(status_code=404, detail="Employee not found")

    skill = EmployeeSkill(
        company_id=company.id,
        user_id=target_id,
        name=payload.name,
        proficiency=payload.proficiency,
        interested_in_learning=payload.interested_in_learning,
    )
    session.add(skill)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=409, detail="This skill is already in the employee profile") from exc
    await session.refresh(skill)
    return _skill_dict(skill, target.name)


@router.delete("/skills/{skill_id}", status_code=204)
async def delete_skill(
    skill_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    skill = await session.get(EmployeeSkill, skill_id)
    if not skill or skill.company_id != company.id:
        raise HTTPException(status_code=404, detail="Skill not found")
    if skill.user_id != current_user.id:
        _require_hr(current_user)
    await session.delete(skill)
    await session.commit()


def _tokens(text: str | None) -> set[str]:
    return {
        word for word in re.findall(r"[a-z0-9+#.]+", (text or "").casefold())
        if len(word) > 1
    }


_REQUIREMENT_STOPWORDS = {
    "and", "are", "with", "for", "from", "the", "this", "that", "will",
    "work", "years", "year", "experience", "required", "requirement",
    "ability", "strong", "good", "knowledge", "skills", "skill", "must",
    "have", "using", "into", "across", "team", "role", "workplace",
}


@router.post("/internal-roles", status_code=201)
async def create_internal_role(
    payload: InternalRoleCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    _require_hr(current_user)
    role = InternalTalentRole(
        company_id=company.id,
        created_by_id=current_user.id,
        **payload.model_dump(),
    )
    session.add(role)
    await session.commit()
    await session.refresh(role)
    return {"id": role.id, "title": role.title}


@router.delete("/internal-roles/{role_id}", status_code=204)
async def delete_internal_role(
    role_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    _require_hr(current_user)
    role = await session.get(InternalTalentRole, role_id)
    if not role or role.company_id != company.id:
        raise HTTPException(status_code=404, detail="Internal role not found")
    await session.delete(role)
    await session.commit()


@router.get("/matches")
async def skill_job_matches(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany
):
    skills = (
        await session.execute(
            select(EmployeeSkill).where(
                EmployeeSkill.company_id == company.id,
                EmployeeSkill.user_id == current_user.id,
            )
        )
    ).scalars().all()
    skill_names = [skill.name for skill in skills]
    internal_roles = (
        await session.execute(
            select(InternalTalentRole)
            .where(InternalTalentRole.company_id == company.id)
            .order_by(InternalTalentRole.created_at.desc(), InternalTalentRole.id.desc())
            .limit(100)
        )
    ).scalars().all()
    jobs = (
        await session.execute(
            select(JobOpening)
            .where(
                JobOpening.company_id == company.id,
                func.lower(JobOpening.status).in_({"open", "published"}),
            )
            .order_by(JobOpening.created_at.desc())
            .limit(100)
        )
    ).scalars().all()

    matches = []
    normalized_skills = {" ".join(name.split()).casefold() for name in skill_names}
    for role in internal_roles:
        matched = [
            name for name in role.required_skills
            if " ".join(name.split()).casefold() in normalized_skills
        ]
        missing = [
            name for name in role.required_skills
            if " ".join(name.split()).casefold() not in normalized_skills
        ]
        matches.append({
            "role_id": role.id,
            "source": "internal",
            "title": role.title,
            "department": role.department,
            "location": role.location,
            "description": role.description,
            "employment_type": None,
            "matched_skills": matched,
            "skill_gap_suggestions": missing,
            "match_percent": round(100 * len(matched) / len(role.required_skills)),
            "note": "Exact skill-name match against the skills specified for this role.",
        })
    for job in jobs:
        searchable = " ".join((job.title or "", job.requirements or "", job.description or ""))
        matched = [
            name for name in skill_names
            if name.casefold() in searchable.casefold()
            or (_tokens(name) and _tokens(name).issubset(_tokens(searchable)))
        ]
        percentage = round(100 * len(matched) / len(skill_names)) if skill_names else 0
        job_requirements = _tokens(job.requirements or "")
        owned_tokens = set().union(*(_tokens(name) for name in skill_names)) if skill_names else set()
        skill_gaps = sorted(
            word for word in job_requirements - owned_tokens - _REQUIREMENT_STOPWORDS
            if len(word) >= 3
        )[:5]
        matches.append({
            "job_id": job.id,
            "source": "job",
            "title": job.title,
            "department": job.department,
            "location": job.location,
            "employment_type": job.employment_type,
            "matched_skills": matched,
            "skill_gap_suggestions": skill_gaps,
            "match_percent": percentage,
            "note": "Keyword match and skill-gap suggestions only; review role requirements before applying.",
        })
    return sorted(matches, key=lambda match: (-match["match_percent"], match["title"].casefold()))


def _objective_dict(objective: EmployeeObjective, owner_name: str) -> dict:
    results = objective.key_results or []
    progress = round(sum(item.get("progress", 0) for item in results) / len(results)) if results else 0
    return {
        "id": objective.id,
        "owner_user_id": objective.owner_user_id,
        "owner_name": owner_name,
        "title": objective.title,
        "description": objective.description,
        "period_start": objective.period_start,
        "period_end": objective.period_end,
        "key_results": results,
        "progress": progress,
        "status": objective.status,
        "created_at": objective.created_at,
        "updated_at": objective.updated_at,
    }


@router.get("/objectives")
async def list_objectives(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany
):
    statement = (
        select(EmployeeObjective, User.name)
        .join(User, User.id == EmployeeObjective.owner_user_id)
        .where(EmployeeObjective.company_id == company.id)
    )
    if current_user.role not in HR_ROLES:
        statement = statement.where(EmployeeObjective.owner_user_id == current_user.id)
    rows = (await session.execute(
        statement.order_by(EmployeeObjective.period_end.desc(), EmployeeObjective.id.desc())
        .limit(500)
    )).all()
    return [_objective_dict(objective, name) for objective, name in rows]


@router.post("/objectives", status_code=201)
async def create_objective(
    payload: ObjectiveCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    owner_id = payload.owner_user_id or current_user.id
    if owner_id != current_user.id:
        _require_hr(current_user)
    owner = await session.get(User, owner_id)
    if not owner or not _user_in_company(owner, company.id):
        raise HTTPException(status_code=404, detail="Employee not found")
    objective = EmployeeObjective(
        company_id=company.id,
        owner_user_id=owner_id,
        created_by_id=current_user.id,
        title=payload.title.strip(),
        description=payload.description.strip() if payload.description else None,
        period_start=payload.period_start,
        period_end=payload.period_end,
        key_results=[item.model_dump() for item in payload.key_results],
        status="active",
    )
    session.add(objective)
    await session.commit()
    await session.refresh(objective)
    return _objective_dict(objective, owner.name)


@router.patch("/objectives/{objective_id}")
async def update_objective(
    objective_id: int,
    payload: ObjectiveUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    objective = await session.get(EmployeeObjective, objective_id)
    if not objective or objective.company_id != company.id:
        raise HTTPException(status_code=404, detail="Objective not found")
    if objective.owner_user_id != current_user.id:
        _require_hr(current_user)
    changes = payload.model_dump(exclude_unset=True)
    if any(value is None for value in changes.values()):
        raise HTTPException(status_code=422, detail="Objective fields cannot be null")
    start = changes.get("period_start", objective.period_start)
    end = changes.get("period_end", objective.period_end)
    if end < start:
        raise HTTPException(status_code=422, detail="period_end must be on or after period_start")
    if "key_results" in changes:
        changes["key_results"] = [item.model_dump() for item in payload.key_results]
    for key, value in changes.items():
        if key in {"title", "description"} and isinstance(value, str):
            value = value.strip()
        setattr(objective, key, value)
    await session.commit()
    await session.refresh(objective)
    owner = await session.get(User, objective.owner_user_id)
    return _objective_dict(objective, owner.name if owner else "Employee")


def _feedback_dict(feedback: EmployeeFeedback, subject_name: str, author_name: str) -> dict:
    return {
        "id": feedback.id,
        "subject_user_id": feedback.subject_user_id,
        "subject_name": subject_name,
        "author_user_id": feedback.author_user_id,
        "author_name": author_name,
        "feedback_type": feedback.feedback_type,
        "message": feedback.message,
        "created_at": feedback.created_at,
    }


@router.get("/feedback")
async def list_feedback(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany
):
    subject = aliased(User)
    author = aliased(User)
    statement = (
        select(EmployeeFeedback, subject.name, author.name)
        .join(subject, subject.id == EmployeeFeedback.subject_user_id)
        .join(author, author.id == EmployeeFeedback.author_user_id)
        .where(EmployeeFeedback.company_id == company.id)
    )
    if current_user.role not in HR_ROLES:
        statement = statement.where(
            (EmployeeFeedback.subject_user_id == current_user.id)
            | (EmployeeFeedback.author_user_id == current_user.id)
        )
    rows = (await session.execute(
        statement.order_by(EmployeeFeedback.created_at.desc(), EmployeeFeedback.id.desc())
        .limit(500)
    )).all()
    return [_feedback_dict(item, subject_name, author_name) for item, subject_name, author_name in rows]


@router.post("/feedback", status_code=201)
async def create_feedback(
    payload: FeedbackCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if payload.subject_user_id == current_user.id:
        raise HTTPException(status_code=422, detail="Choose a colleague to receive feedback")
    subject = await session.get(User, payload.subject_user_id)
    if not subject or not _user_in_company(subject, company.id):
        raise HTTPException(status_code=404, detail="Employee not found")
    feedback = EmployeeFeedback(
        company_id=company.id,
        subject_user_id=subject.id,
        author_user_id=current_user.id,
        feedback_type=payload.feedback_type,
        message=payload.message,
    )
    session.add(feedback)
    await session.commit()
    await session.refresh(feedback)
    return _feedback_dict(feedback, subject.name, current_user.name)


@router.get("/analytics")
async def people_analytics(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany
):
    _require_hr(current_user)
    now = datetime.utcnow()
    since_90 = now.date() - timedelta(days=90)
    since_30 = now - timedelta(days=30)

    department_rows = (await session.execute(
        select(
            Department.id,
            Department.name,
            func.count(EmployeeOrg.user_id),
            func.sum(case(
                (User.is_active.is_(True) & EmployeeOrg.is_active.is_(True), 1),
                else_=0,
            )),
        )
        .select_from(EmployeeOrg)
        .join(User, User.id == EmployeeOrg.user_id)
        .join(Department, Department.id == EmployeeOrg.department_id)
        .where(EmployeeOrg.company_id == company.id, User.role != UserRole.super_admin)
        .group_by(Department.id, Department.name)
        .order_by(Department.name)
    )).all()

    total_active = await session.scalar(
        select(func.count(User.id)).where(
            User.company_id == company.id,
            User.is_active.is_(True),
            User.role != UserRole.super_admin,
        )
    ) or 0
    new_hires = await session.scalar(
        select(func.count(EmployeeOrg.user_id))
        .join(User, User.id == EmployeeOrg.user_id)
        .where(
            EmployeeOrg.company_id == company.id,
            EmployeeOrg.is_active.is_(True),
            User.is_active.is_(True),
            func.coalesce(EmployeeOrg.date_of_joining, User.date_of_joining) >= since_90,
            User.role != UserRole.super_admin,
        )
    ) or 0

    overtime_rows = (await session.execute(
        select(EmployeeOrg.department_id, Attendance.user_id, func.count(Attendance.id))
        .join(Attendance, Attendance.user_id == EmployeeOrg.user_id)
        .where(
            EmployeeOrg.company_id == company.id,
            Attendance.company_id == company.id,
            Attendance.punch_in >= since_30,
            Attendance.overtime > 0,
        )
        .group_by(EmployeeOrg.department_id, Attendance.user_id)
        .having(func.count(Attendance.id) >= 8)
    )).all()
    repeated_overtime_by_dept: dict[int | None, int] = {}
    for department_id, _, _ in overtime_rows:
        repeated_overtime_by_dept[department_id] = repeated_overtime_by_dept.get(department_id, 0) + 1

    reviews = (await session.execute(
        select(
            EmployeeOrg.department_id,
            func.avg(PerformanceReview.rating),
            func.count(PerformanceReview.id),
        )
        .join(PerformanceReview, PerformanceReview.employee_user_id == EmployeeOrg.user_id)
        .where(
            EmployeeOrg.company_id == company.id,
            PerformanceReview.company_id == company.id,
            PerformanceReview.status == "published",
        )
        .group_by(EmployeeOrg.department_id)
    )).all()
    review_by_department = {
        department_id: {"average": round(float(average), 2), "count": count}
        for department_id, average, count in reviews if average is not None
    }
    departments = []
    for department_id, name, total, active in department_rows:
        total, active = int(total or 0), int(active or 0)
        departments.append({
            "name": name,
            "headcount": active,
            "inactive_records": max(0, total - active),
            "repeated_overtime_workers": repeated_overtime_by_dept.get(department_id, 0),
            "published_review_average": review_by_department.get(department_id, {}).get("average"),
            "published_review_count": review_by_department.get(department_id, {}).get("count", 0),
        })

    return {
        "as_of": now.isoformat(),
        "active_headcount": int(total_active),
        "new_hires_last_90_days": int(new_hires),
        "three_month_hiring_run_rate_projection": int(total_active + new_hires),
        "departments": departments,
        "data_notes": [
            "The 90-day headcount projection extends the latest 90-day hiring pace and does not subtract departures.",
            "Employment separation dates are not recorded, so attrition rates or employee-level attrition scores cannot be calculated.",
            "Repeated overtime is a workload review signal only; it is not a medical or burnout diagnosis.",
            "Review averages include published reviews only and should not be used as an automated employment decision.",
        ],
    }
