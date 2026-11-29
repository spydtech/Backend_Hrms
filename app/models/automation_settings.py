# # app/models/automation_settings.py
# from datetime import datetime

# from sqlalchemy import Boolean, DateTime, ForeignKey, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column

# from app.db.base import Base


# class AutomationSettings(Base):
#     """Singleton row — one per HRMS instance."""

#     __tablename__ = "automation_settings"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )

#     auto_mode_enabled: Mapped[bool] = mapped_column(
#         Boolean, default=True, nullable=False
#     )

#     paused_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     paused_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#     )

#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )



# app/models/automation_settings.py
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.company import CompanyScopedMixin


class AutomationSettings(Base, CompanyScopedMixin):
    """One row per company."""

    __tablename__ = "automation_settings"
    __table_args__ = (
        UniqueConstraint("company_id", name="uq_automation_settings_company"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )

    auto_mode_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    paused_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    paused_by_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )