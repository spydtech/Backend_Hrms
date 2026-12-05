# # app/models/employee_org.py
# from __future__ import annotations

# from datetime import date, datetime
# from typing import TYPE_CHECKING, Optional

# from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, UniqueConstraint, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base
# from app.models.company import CompanyScopedMixin

# if TYPE_CHECKING:
#     from app.models.branch import Branch
#     from app.models.department import Department
#     from app.models.designation import Designation
#     from app.models.team import Team
#     from app.models.user import User

# class EmployeeOrg(Base, CompanyScopedMixin):
#     __tablename__ = "employee_org"
#     __table_args__ = (
#         UniqueConstraint("company_id", "user_id", name="uq_emp_org_company_user"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
#     department_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True)
#     team_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True, index=True)
#     designation_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("designations.id", ondelete="SET NULL"), nullable=True, index=True)
#     branch_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("branches.id", ondelete="SET NULL"), nullable=True, index=True)
#     manager_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
#     employment_type: Mapped[str] = mapped_column(String(20), nullable=False, default="Full-Time")
#     date_of_joining: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

#     user: Mapped["User"] = relationship("User", foreign_keys=[user_id], lazy="selectin")
#     manager: Mapped[Optional["User"]] = relationship("User", foreign_keys=[manager_id], lazy="selectin")
#     department: Mapped[Optional["Department"]] = relationship("Department", lazy="selectin")
#     team: Mapped[Optional["Team"]] = relationship("Team", lazy="selectin")
#     designation: Mapped[Optional["Designation"]] = relationship("Designation", lazy="selectin")
#     branch: Mapped[Optional["Branch"]] = relationship("Branch", lazy="selectin")




# # app/models/employee_org.py
# from __future__ import annotations
# from datetime import date, datetime
# from typing import TYPE_CHECKING, Optional

# from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, UniqueConstraint, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base
# from app.models.company import CompanyScopedMixin

# if TYPE_CHECKING:
#     from app.models.branch import Branch
#     from app.models.department import Department
#     from app.models.designation import Designation
#     from app.models.team import Team
#     from app.models.user import User
#     from app.models.settings import WorkShift # ✅ Import for type checking

# class EmployeeOrg(Base, CompanyScopedMixin):
#     __tablename__ = "employee_org"
#     __table_args__ = (
#         UniqueConstraint("company_id", "user_id", name="uq_emp_org_company_user"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
#     department_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True)
#     team_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True, index=True)
#     designation_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("designations.id", ondelete="SET NULL"), nullable=True, index=True)
#     branch_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("branches.id", ondelete="SET NULL"), nullable=True, index=True)
#     manager_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    
#     # ✅ NEW: Shift assignment
#     shift_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), ForeignKey("work_shifts.id", ondelete="SET NULL"), nullable=True, index=True)
    
#     employment_type: Mapped[str] = mapped_column(String(20), nullable=False, default="Full-Time")
#     date_of_joining: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

#     user: Mapped["User"] = relationship("User", foreign_keys=[user_id], lazy="selectin")
#     manager: Mapped[Optional["User"]] = relationship("User", foreign_keys=[manager_id], lazy="selectin")
#     department: Mapped[Optional["Department"]] = relationship("Department", lazy="selectin")
#     team: Mapped[Optional["Team"]] = relationship("Team", lazy="selectin")
#     designation: Mapped[Optional["Designation"]] = relationship("Designation", lazy="selectin")
#     branch: Mapped[Optional["Branch"]] = relationship("Branch", lazy="selectin")
    
#     # ✅ NEW: Relationship to WorkShift
#     shift: Mapped[Optional["WorkShift"]] = relationship("WorkShift", lazy="selectin")




# app/models/employee_org.py
from __future__ import annotations
from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.team import Team
    from app.models.department import Department
    from app.models.designation import Designation
    from app.models.branch import Branch


class EmployeeOrg(Base, CompanyScopedMixin):
    __tablename__ = "employee_org"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    department_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )
    team_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("teams.id", ondelete="SET NULL"),
        nullable=True,
    )
    designation_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("designations.id", ondelete="SET NULL"),
        nullable=True,
    )
    branch_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("branches.id", ondelete="SET NULL"),
        nullable=True,
    )
    manager_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    employment_type: Mapped[str] = mapped_column(
        String(20), default="Full-Time", nullable=False
    )
    date_of_joining: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # ✅ Assignment columns
    shift_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("work_shifts.id", ondelete="SET NULL"),
        nullable=True,
    )
    work_schedule_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("work_schedule_policies.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User", foreign_keys=[user_id], lazy="selectin"
    )
    manager: Mapped[Optional["User"]] = relationship(
        "User", foreign_keys=[manager_id], lazy="selectin"
    )
    department: Mapped[Optional["Department"]] = relationship(
        "Department", lazy="selectin"
    )
    team: Mapped[Optional["Team"]] = relationship("Team", lazy="selectin")
    designation: Mapped[Optional["Designation"]] = relationship(
        "Designation", lazy="selectin"
    )
    branch: Mapped[Optional["Branch"]] = relationship("Branch", lazy="selectin")