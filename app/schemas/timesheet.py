# app/schemas/timesheet.py
from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class _ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ── Notifications ─────────────────────────────────────────
class NotificationSettingsRead(_ORM):
    daily_reminder: bool
    reminder_time: str
    weekly_summary: bool
    weekly_day: str
    overdue_alert: bool
    notify_manager: bool
    updated_at: Optional[datetime] = None


class NotificationSettingsUpdate(BaseModel):
    daily_reminder: Optional[bool] = None
    reminder_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    weekly_summary: Optional[bool] = None
    weekly_day: Optional[Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]] = None
    overdue_alert: Optional[bool] = None
    notify_manager: Optional[bool] = None


# ── Department rules ──────────────────────────────────────
class DepartmentRuleCreate(BaseModel):
    department_id: int
    approver: str = "Reporting Manager"
    max_weekly_hours: int = Field(default=40, ge=1, le=168)
    require_approval: bool = True
    status: Literal["Active", "Inactive"] = "Active"


class DepartmentRuleUpdate(BaseModel):
    approver: Optional[str] = None
    max_weekly_hours: Optional[int] = Field(default=None, ge=1, le=168)
    require_approval: Optional[bool] = None
    status: Optional[Literal["Active", "Inactive"]] = None


class DepartmentRuleRead(_ORM):
    id: int
    department_id: int
    department_name: str = ""
    department_code: Optional[str] = None
    approver: str
    max_weekly_hours: int
    require_approval: bool
    status: str


# ── Project rules ────────────────────────────────────────
class ProjectRuleCreate(BaseModel):
    project_id: int
    project_code: Optional[str] = None
    billing_type: Literal["Billable", "Non-Billable"] = "Billable"
    budget_hours: int = Field(default=160, ge=1)
    status: Literal["Active", "Inactive"] = "Active"


class ProjectRuleUpdate(BaseModel):
    project_code: Optional[str] = None
    billing_type: Optional[Literal["Billable", "Non-Billable"]] = None
    budget_hours: Optional[int] = Field(default=None, ge=1)
    status: Optional[Literal["Active", "Inactive"]] = None


class ProjectRuleRead(_ORM):
    id: int
    project_id: int
    project_name: str = ""
    project_code: Optional[str] = None
    billing_type: str
    budget_hours: int
    status: str


# ── Hour types ────────────────────────────────────────────
class HourTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=20)
    multiplier: str = "1.0x"
    billable: bool = True
    status: Literal["Active", "Inactive"] = "Active"


class HourTypeUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=80)
    code: Optional[str] = Field(default=None, min_length=1, max_length=20)
    multiplier: Optional[str] = None
    billable: Optional[bool] = None
    status: Optional[Literal["Active", "Inactive"]] = None


class HourTypeRead(_ORM):
    id: int
    name: str
    code: str
    multiplier: str
    billable: bool
    status: str


# ── Activities ───────────────────────────────────────────
class ActivityRead(_ORM):
    id: int
    description: str
    category: Optional[str] = None
    actor_id: Optional[int] = None
    actor_name: Optional[str] = None
    created_at: datetime


# ── Combined "all settings" bundle ───────────────────────
class TimesheetSettingsBundle(BaseModel):
    notifications: NotificationSettingsRead
    departments: list[DepartmentRuleRead]
    projects: list[ProjectRuleRead]
    hourTypes: list[HourTypeRead]
    activities: list[ActivityRead]