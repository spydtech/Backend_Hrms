from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Appreciation(Base):
    __tablename__ = "appreciations"
    __table_args__ = (
        Index("ix_appreciations_company_month", "company_id", "month"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    recipient_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    given_by: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False,
    )
    title: Mapped[str] = mapped_column(String(150), default="Appreciation")
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_employee_of_month: Mapped[bool] = mapped_column(Boolean, default=False)
    month: Mapped[str] = mapped_column(String(7), nullable=False)  # YYYY-MM
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
