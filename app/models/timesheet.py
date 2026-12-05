# app/models/timesheet.py
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean, DateTime, ForeignKey, Integer, JSON, String, Text,
    UniqueConstraint, func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.project import Project
    from app.models.user import User


# ─────────────────────────────────────────────────────────────
# Notification / Reminder settings (one row per company)
# ─────────────────────────────────────────────────────────────
class TimesheetNotificationSettings(Base, CompanyScopedMixin):
    __tablename__ = "timesheet_notification_settings"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    daily_reminder: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reminder_time: Mapped[str] = mapped_column(String(10), default="17:30", nullable=False)
    weekly_summary: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    weekly_day: Mapped[str] = mapped_column(String(15), default="Friday", nullable=False)
    overdue_alert: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notify_manager: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
    updated_by_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )


# ─────────────────────────────────────────────────────────────
# Department-based timesheet rule
# ─────────────────────────────────────────────────────────────
class TimesheetDepartmentRule(Base, CompanyScopedMixin):
    __tablename__ = "timesheet_department_rules"
    __table_args__ = (
        UniqueConstraint(
            "company_id", "department_id",
            name="uq_ts_dept_company_department",
        ),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    department_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("departments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    approver: Mapped[str] = mapped_column(
        String(40), default="Reporting Manager", nullable=False
    )  # Reporting Manager | Department Head | HR Admin
    max_weekly_hours: Mapped[int] = mapped_column(Integer, default=40, nullable=False)
    require_approval: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    status: Mapped[str] = mapped_column(String(15), default="Active", nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    department: Mapped["Department"] = relationship("Department", lazy="selectin")


# ─────────────────────────────────────────────────────────────
# Project-based timesheet rule
# ─────────────────────────────────────────────────────────────
class TimesheetProjectRule(Base, CompanyScopedMixin):
    __tablename__ = "timesheet_project_rules"
    __table_args__ = (
        UniqueConstraint(
            "company_id", "project_id",
            name="uq_ts_proj_company_project",
        ),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    project_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_code: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    billing_type: Mapped[str] = mapped_column(
        String(20), default="Billable", nullable=False
    )  # Billable | Non-Billable
    budget_hours: Mapped[int] = mapped_column(Integer, default=160, nullable=False)
    status: Mapped[str] = mapped_column(String(15), default="Active", nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    project: Mapped["Project"] = relationship("Project", lazy="selectin")


# ─────────────────────────────────────────────────────────────
# Hour types (Regular / OT / Holiday …)
# ─────────────────────────────────────────────────────────────
class TimesheetHourType(Base, CompanyScopedMixin):
    __tablename__ = "timesheet_hour_types"
    __table_args__ = (
        UniqueConstraint("company_id", "code", name="uq_ts_hourtype_company_code"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    code: Mapped[str] = mapped_column(String(20), nullable=False)
    multiplier: Mapped[str] = mapped_column(String(10), default="1.0x", nullable=False)
    billable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    status: Mapped[str] = mapped_column(String(15), default="Active", nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )


# ─────────────────────────────────────────────────────────────
# Activity log (audit trail per company)
# ─────────────────────────────────────────────────────────────
class TimesheetActivity(Base, CompanyScopedMixin):
    __tablename__ = "timesheet_activities"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    actor_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    # category: notifications | departments | projects | hourTypes
    meta: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True
    )

    actor: Mapped[Optional["User"]] = relationship("User", lazy="selectin")