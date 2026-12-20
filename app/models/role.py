# # app/models/role.py
# from __future__ import annotations
# from datetime import datetime
# from enum import Enum as PyEnum

# from sqlalchemy import (
#     Boolean, DateTime, ForeignKey, String, Text, UniqueConstraint, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base
# from app.models.company import CompanyScopedMixin


# class RoleKind(str, PyEnum):
#     system = "system"
#     custom = "custom"


# class Role(Base, CompanyScopedMixin):
#     __tablename__ = "roles"
#     __table_args__ = (
#         UniqueConstraint("company_id", "name", name="uq_roles_company_name"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(80), nullable=False)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     kind: Mapped[str] = mapped_column(String(16), default=RoleKind.custom.value, nullable=False)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

#     permissions: Mapped[list["RolePermission"]] = relationship(
#         "RolePermission", back_populates="role",
#         cascade="all, delete-orphan", lazy="selectin",
#     )


# class RolePermission(Base):
#     __tablename__ = "role_permissions"
#     __table_args__ = (
#         UniqueConstraint("role_id", "permission_key", name="uq_role_permission"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     role_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("roles.id", ondelete="CASCADE"),
#         index=True, nullable=False,
#     )
#     permission_key: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
#     allowed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
#     role: Mapped[Role] = relationship("Role", back_populates="permissions")



# app/models/role.py
from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import (
    Boolean, DateTime, ForeignKey, String, Text, UniqueConstraint, func, true,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class RoleKind(str, enum.Enum):
    system = "system"
    custom = "custom"


class Role(Base):
    __tablename__ = "roles"
    __table_args__ = (
        UniqueConstraint("company_id", "name", name="uq_role_company_name"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(String(20), default="custom", nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=true(), nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
    )

    permissions: Mapped[list["RolePermission"]] = relationship(
        back_populates="role", cascade="all, delete-orphan", lazy="selectin",
    )


class RolePermission(Base):
    __tablename__ = "role_permissions"
    __table_args__ = (
        UniqueConstraint("role_id", "permission_key", name="uq_role_perm"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("roles.id", ondelete="CASCADE"), index=True
    )
    permission_key: Mapped[str] = mapped_column(String(120), nullable=False)
    allowed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    role: Mapped[Role] = relationship(back_populates="permissions")