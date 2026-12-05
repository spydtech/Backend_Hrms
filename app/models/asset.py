# app/models/asset.py
from __future__ import annotations
from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, JSON, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin

if TYPE_CHECKING:
    from app.models.user import User

class Asset(Base, CompanyScopedMixin):
    __tablename__ = "assets"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    
    # Custom Asset ID for display (e.g., "AST-1001")
    asset_tag: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Employee Assignment
    employee_name: Mapped[str] = mapped_column(String(150), nullable=False)
    employee_id_str: Mapped[str] = mapped_column(String(50), nullable=False)
    employee_email: Mapped[str] = mapped_column(String(150), nullable=False)
    
    # JSON arrays for categories and specific items
    categories: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    items: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    
    # Dates & Warranty
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)
    warranty_months: Mapped[int] = mapped_column(BIGINT, nullable=False, default=12)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Active")
    
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)