# app/models/payment.py
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import DateTime, Enum, ForeignKey, JSON, Numeric, String, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin


class PaymentStatus(str, PyEnum):
    pending = "pending"
    paid = "paid"
    failed = "failed"


class RazorpayPayment(Base, CompanyScopedMixin):
    __tablename__ = "razorpay_payments"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)

    razorpay_order_id: Mapped[str | None] = mapped_column(
        String(100), unique=True, index=True, nullable=True
    )
    razorpay_payment_id: Mapped[str | None] = mapped_column(
        String(100), unique=True, index=True, nullable=True
    )

    plan_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("subscription_plans.id"), nullable=False
    )
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0.0)
    currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)

    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, native_enum=False, length=20),
        default=PaymentStatus.pending, nullable=False, index=True,
    )

    webhook_event_id: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    raw_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    plan = relationship("SubscriptionPlan")

    def __repr__(self) -> str:
        return (
            f"<RazorpayPayment id={self.id} order={self.razorpay_order_id} "
            f"status={self.status} company={self.company_id}>"
        )