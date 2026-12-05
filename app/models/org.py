# # app/models/org.py
# from __future__ import annotations
# from datetime import date, datetime
# from typing import TYPE_CHECKING, Optional

# from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, Text, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base
# from app.models.company import CompanyScopedMixin

# if TYPE_CHECKING:
#     from app.models.user import User
#     from app.models.team import Team
#     from app.models.department import Department
#     from app.models.designation import Designation

# class Branch(Base, CompanyScopedMixin):
#     __tablename__ = "branches"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     address: Mapped[str] = mapped_column(Text, nullable=False)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

# class EmployeeOrg(Base, CompanyScopedMixin):
#     __tablename__ = "employee_org"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
#     department_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
#     team_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True)
#     designation_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("designations.id", ondelete="SET NULL"), nullable=True)
#     branch_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("branches.id", ondelete="SET NULL"), nullable=True)
#     manager_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
#     employment_type: Mapped[str] = mapped_column(String(20), default="Full-Time", nullable=False)
#     date_of_joining: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

#     # ✅ ADD THESE TWO COLUMNS
#     shift_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("work_shifts.id", ondelete="SET NULL"), nullable=True)
#     work_schedule_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("work_schedule_policies.id", ondelete="SET NULL"), nullable=True)

#     # Relationships
#     user: Mapped["User"] = relationship("User", foreign_keys=[user_id], lazy="selectin")
#     manager: Mapped[Optional["User"]] = relationship("User", foreign_keys=[manager_id], lazy="selectin")
#     department: Mapped[Optional["Department"]] = relationship("Department", lazy="selectin")
#     team: Mapped[Optional["Team"]] = relationship("Team", lazy="selectin")
#     designation: Mapped[Optional["Designation"]] = relationship("Designation", lazy="selectin")
#     branch: Mapped[Optional["Branch"]] = relationship("Branch", lazy="selectin")




# # app/models/org.py
# from __future__ import annotations
# from datetime import date, datetime
# from typing import TYPE_CHECKING, Optional

# from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, Text, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base
# from app.models.company import CompanyScopedMixin

# if TYPE_CHECKING:
#     from app.models.user import User
#     from app.models.team import Team
#     from app.models.department import Department
#     from app.models.designation import Designation

# class Branch(Base, CompanyScopedMixin):
#     __tablename__ = "branches"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     address: Mapped[str] = mapped_column(Text, nullable=False)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

# class EmployeeOrg(Base, CompanyScopedMixin):
#     __tablename__ = "employee_org"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
#     department_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
#     team_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True)
#     designation_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("designations.id", ondelete="SET NULL"), nullable=True)
#     branch_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("branches.id", ondelete="SET NULL"), nullable=True)
#     manager_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
#     employment_type: Mapped[str] = mapped_column(String(20), default="Full-Time", nullable=False)
#     date_of_joining: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

#     # ✅ Assignment columns
#     shift_id: Mapped[Optional[int]] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("work_shifts.id", ondelete="SET NULL"), nullable=True
#     )
#     work_schedule_id: Mapped[Optional[int]] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("work_schedule_policies.id", ondelete="SET NULL"), nullable=True
#     )

#     # Relationships
#     user: Mapped["User"] = relationship("User", foreign_keys=[user_id], lazy="selectin")
#     manager: Mapped[Optional["User"]] = relationship("User", foreign_keys=[manager_id], lazy="selectin")
#     department: Mapped[Optional["Department"]] = relationship("Department", lazy="selectin")
#     team: Mapped[Optional["Team"]] = relationship("Team", lazy="selectin")
#     designation: Mapped[Optional["Designation"]] = relationship("Designation", lazy="selectin")
#     branch: Mapped[Optional["Branch"]] = relationship("Branch", lazy="selectin")




# app/models/org.py
"""
Backward-compatibility shim.

Canonical SQLAlchemy model definitions live in:
  - app/models/branch.py        -> Branch
  - app/models/employee_org.py  -> EmployeeOrg

Do NOT define declarative classes here. Defining them again duplicates
`Table('branches')` / `Table('employee_org')` inside `Base.metadata`,
which raises:

    sqlalchemy.exc.InvalidRequestError:
    Table 'branches' is already defined for this MetaData instance.
"""
from app.models.branch import Branch
from app.models.employee_org import EmployeeOrg

__all__ = ["Branch", "EmployeeOrg"]