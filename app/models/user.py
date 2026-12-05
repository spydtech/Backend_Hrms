# from datetime import date, datetime
# from enum import Enum as PyEnum

# from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, String, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship  # ✅ Import relationship

# from app.db.base import Base


# class UserRole(str, Enum):
#     super_admin    = "SUPER_ADMIN"
#     company_admin  = "COMPANY_ADMIN"
#     employee       = "EMPLOYEE"
#     hr             = "HR"      


# class User(Base):
#     __tablename__ = "users"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
#     hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
#     role: Mapped[UserRole] = mapped_column(
#         Enum(UserRole, native_enum=False, length=20),
#         nullable=False,
#         index=True,
#         default=UserRole.employee,
#     )
#     employee_id: Mapped[str | None] = mapped_column(
#         String(20), unique=True, index=True, nullable=True
#     )

#     # ✅ Multi-tenant foreign key
#     company_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("companies.id", ondelete="RESTRICT"),
#         index=True,
#         nullable=True,   # NULL only for super_admin
#     )

#     date_of_joining: Mapped[date | None] = mapped_column(Date, nullable=True)
#     date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
#     contact_no: Mapped[str | None] = mapped_column(String(20), nullable=True)
#     alternate_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
#     blood_group: Mapped[str | None] = mapped_column(String(10), nullable=True)
#     personal_mail_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
#     designation: Mapped[str | None] = mapped_column(String(100), nullable=True)
#     pan_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
#     aadhar_card_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
#     profile_image: Mapped[str | None] = mapped_column(String(500), nullable=True)

#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     # ✅ NEW: Relationship to Company
#     # This lets `user.company` work in `_enrich()` and everywhere else.
#     # `lazy="selectin"` means it loads in the same query as the user (no N+1).
#     company: Mapped["Company | None"] = relationship(
#         "Company",
#         foreign_keys=[company_id],
#         lazy="selectin",
#     )

#     def __repr__(self) -> str:
#         return f"<User id={self.id} email={self.email!r} role={self.role.value} company={self.company_id}>"



# app/models/user.py
from datetime import date, datetime
from enum import Enum as PyEnum

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, String, func, Text
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class UserRole(str, PyEnum):
    """
    Canonical role enum shared across the whole app.

    NOTE: values are stored as the *member name* (e.g. 'super_admin',
    'hr_admin') because the column uses SQLAlchemy's Enum with
    native_enum=False and no values_callable. The .value is only
    used in API payloads and repr().
    """
    super_admin    = "SUPER_ADMIN"
    company_admin  = "COMPANY_ADMIN"
    admin          = "ADMIN"
    hr             = "HR"
    hr_admin       = "HR_ADMIN"
    manager        = "MANAGER"
    employee       = "EMPLOYEE"


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, native_enum=False, length=20),
        nullable=False,
        index=True,
        default=UserRole.employee,
    )
    employee_id: Mapped[str | None] = mapped_column(
        String(20), unique=True, index=True, nullable=True
    )

    # Multi-tenant foreign key
    company_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("companies.id", ondelete="RESTRICT"),
        index=True,
        nullable=True,   # NULL only for super_admin
    )

    date_of_joining:     Mapped[date | None] = mapped_column(Date, nullable=True)
    date_of_birth:       Mapped[date | None] = mapped_column(Date, nullable=True)
    contact_no:          Mapped[str | None]  = mapped_column(String(20),  nullable=True)
    alternate_phone:     Mapped[str | None]  = mapped_column(String(20),  nullable=True)
    blood_group:         Mapped[str | None]  = mapped_column(String(10),  nullable=True)
    personal_mail_id:    Mapped[str | None]  = mapped_column(String(255), nullable=True)
    designation:         Mapped[str | None]  = mapped_column(String(100), nullable=True)
    pan_number:          Mapped[str | None]  = mapped_column(String(20),  nullable=True)
    aadhar_card_number:  Mapped[str | None]  = mapped_column(String(20),  nullable=True)
    profile_image:       Mapped[str | None] = mapped_column(Text, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationship to Company (used by _enrich(), etc.)
    company: Mapped["Company | None"] = relationship(
        "Company",
        foreign_keys=[company_id],
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return (
            f"<User id={self.id} email={self.email!r} "
            f"role={self.role.value} company={self.company_id}>"
        )