from sqlalchemy import Boolean, ForeignKey
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class CompanyInboxSetting(Base):
    __tablename__ = "company_inbox_settings"

    company_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), primary_key=True
    )
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
