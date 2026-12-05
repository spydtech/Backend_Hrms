# from datetime import datetime

# from sqlalchemy import Column, DateTime, ForeignKey, String, Table, Text, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# team_members = Table(
#     "team_members",
#     Base.metadata,
#     Column(
#         "team_id",
#         BIGINT(unsigned=True),
#         ForeignKey("teams.id", ondelete="CASCADE"),
#         primary_key=True,
#     ),
#     Column(
#         "user_id",
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         primary_key=True,
#     ),
#     mysql_engine="InnoDB",
#     mysql_charset="utf8mb4",
# )


# class Team(Base):
#     __tablename__ = "teams"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     team_name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     image: Mapped[str | None] = mapped_column(String(500), nullable=True)

#     lead_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#         index=True,
#     )

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     lead = relationship("User", foreign_keys=[lead_id], lazy="selectin")
#     members = relationship("User", secondary=team_members, lazy="selectin")


# from datetime import datetime

# from sqlalchemy import (
#     Column, DateTime, ForeignKey, String, Table, Text, UniqueConstraint, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base
# from app.models.company import CompanyScopedMixin  # ✅ Import mixin


# team_members = Table(
#     "team_members",
#     Base.metadata,
#     Column(
#         "team_id",
#         BIGINT(unsigned=True),
#         ForeignKey("teams.id", ondelete="CASCADE"),
#         primary_key=True,
#     ),
#     Column(
#         "user_id",
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         primary_key=True,
#     ),
#     mysql_engine="InnoDB",
#     mysql_charset="utf8mb4",
# )


# class Team(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "teams"
#     __table_args__ = (
#         # ✅ Unique per company, not globally
#         UniqueConstraint("company_id", "team_name", name="uq_team_company_name"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     team_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     image: Mapped[str | None] = mapped_column(String(500), nullable=True)

#     lead_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#         index=True,
#     )

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     lead = relationship("User", foreign_keys=[lead_id], lazy="selectin")
#     members = relationship("User", secondary=team_members, lazy="selectin")





# # app/models/team.py  (only the changed parts shown)
# from sqlalchemy import (
#     Column, DateTime, ForeignKey, String, Table, Text, UniqueConstraint, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship
# from app.db.base import Base
# from app.models.company import CompanyScopedMixin


# team_members = Table(...)   # unchanged


# class Team(Base, CompanyScopedMixin):
#     __tablename__ = "teams"
#     __table_args__ = (
#         UniqueConstraint("company_id", "team_name", name="uq_team_company_name"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     team_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     image: Mapped[str | None] = mapped_column(String(500), nullable=True)

#     # ✅ NEW
#     department_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("departments.id", ondelete="SET NULL"),
#         nullable=True,
#         index=True,
#     )

#     lead_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#         index=True,
#     )

#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     lead = relationship("User", foreign_keys=[lead_id], lazy="selectin")
#     members = relationship("User", secondary=team_members, lazy="selectin")

#     # ✅ NEW
#     department = relationship("Department", back_populates="teams", lazy="selectin")
    
    
    # app/models/team.py
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Column, DateTime, ForeignKey, String, Table, Text, UniqueConstraint, func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.user import User

# ✅ FIXED: Proper Table syntax with positional args
team_members = Table(
    "team_members",
    Base.metadata,
    Column("team_id", BIGINT(unsigned=True), ForeignKey("teams.id", ondelete="CASCADE"), primary_key=True),
    Column("user_id", BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)

class Team(Base, CompanyScopedMixin):
    __tablename__ = "teams"
    __table_args__ = (
        UniqueConstraint("company_id", "team_name", name="uq_team_company_name"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    team_name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    image: Mapped[str | None] = mapped_column(String(500), nullable=True)

    department_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    lead_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # ✅ FIXED: String references for relationships
    lead: Mapped[Optional["User"]] = relationship("User", foreign_keys=[lead_id], lazy="selectin")
    members: Mapped[list["User"]] = relationship("User", secondary=team_members, lazy="selectin")
    department: Mapped[Optional["Department"]] = relationship("Department", back_populates="teams", lazy="selectin")