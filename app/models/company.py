# from datetime import datetime
# from typing import Optional

# from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class CompanyScopedMixin:
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True, nullable=False,
#     )


# class Company(Base):
#     __tablename__ = "companies"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     slug: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
#     domain: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True, nullable=True)
#     legal_name: Mapped[Optional[str]] = mapped_column(String(200))
    
#     logo_url: Mapped[Optional[str]] = mapped_column(String(500))
#     primary_color: Mapped[str] = mapped_column(String(20), default="#3186ff", nullable=False)
#     primary_soft_color: Mapped[str] = mapped_column(String(20), default="#dcf1ff", nullable=False)
#     primary_hover_color: Mapped[str] = mapped_column(String(20), default="#1f6fe0", nullable=False)

#     timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
#     currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
#     country: Mapped[str] = mapped_column(String(2), default="IN", nullable=False)

#     billing_email: Mapped[Optional[str]] = mapped_column(String(255))
#     billing_phone: Mapped[Optional[str]] = mapped_column(String(30))

#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

#     # ✅ FIXED: Added missing closing quote and switched to Optional for maximum compatibility
#     subscription: Mapped[Optional["CompanySubscription"]] = relationship(
#         back_populates="company", uselist=False, lazy="selectin"
#     )


# # app/mod# app/models/company.py
# from __future__ import annotations

# from datetime import datetime
# from typing import TYPE_CHECKING, Optional

# from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base

# if TYPE_CHECKING:
#     from app.models.billing import CompanySubscription


# class CompanyScopedMixin:
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("companies.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )


# class Company(Base):
#     __tablename__ = "companies"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     slug: Mapped[str] = mapped_column(
#         String(64), unique=True, index=True, nullable=False
#     )
#     domain: Mapped[Optional[str]] = mapped_column(
#         String(255), unique=True, index=True, nullable=True
#     )
#     legal_name: Mapped[Optional[str]] = mapped_column(String(200))

#     tan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
#     pan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
#     industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
#     website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
#     address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

#     logo_url: Mapped[Optional[str]] = mapped_column(String(500))
#     primary_color: Mapped[str] = mapped_column(
#         String(20), default="#3186ff", nullable=False
#     )
#     primary_soft_color: Mapped[str] = mapped_column(
#         String(20), default="#dcf1ff", nullable=False
#     )
#     primary_hover_color: Mapped[str] = mapped_column(
#         String(20), default="#1f6fe0", nullable=False
#     )

#     timezone: Mapped[str] = mapped_column(
#         String(64), default="Asia/Kolkata", nullable=False
#     )
#     currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
#     country: Mapped[str] = mapped_column(String(2), default="IN", nullable=False)

#     billing_email: Mapped[Optional[str]] = mapped_column(String(255))
#     billing_phone: Mapped[Optional[str]] = mapped_column(String(30))

#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     # ── Convenience one-to-one read-only view of the latest subscription ──
#     subscription: Mapped["CompanySubscription | None"] = relationship(
#         "CompanySubscription",
#         primaryjoin="Company.id == foreign(CompanySubscription.company_id)",
#         uselist=False,
#         viewonly=True,
#     )




# app/models/company.py
from __future__ import annotations
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

if TYPE_CHECKING:
    from app.models.billing import CompanySubscription

class CompanyScopedMixin:
    company_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

class Company(Base):
    __tablename__ = "companies"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    domain: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True, nullable=True)
    legal_name: Mapped[Optional[str]] = mapped_column(String(200))
    tan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    pan: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ✅ ADDED LOGO URL
    logo_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    primary_color: Mapped[str] = mapped_column(String(20), default="#3186ff", nullable=False)
    primary_soft_color: Mapped[str] = mapped_column(String(20), default="#dcf1ff", nullable=False)
    primary_hover_color: Mapped[str] = mapped_column(String(20), default="#1f6fe0", nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    country: Mapped[str] = mapped_column(String(2), default="IN", nullable=False)
    billing_email: Mapped[Optional[str]] = mapped_column(String(255))
    billing_phone: Mapped[Optional[str]] = mapped_column(String(30))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    subscription: Mapped["CompanySubscription | None"] = relationship(
        "CompanySubscription",
        primaryjoin="Company.id == foreign(CompanySubscription.company_id)",
        uselist=False,
        viewonly=True,
    )