# # # app/models/billing.py
# # from datetime import datetime
# # from decimal import Decimal
# # import enum
# # from sqlalchemy import String

# # from sqlalchemy import (
# #     Boolean, DateTime, Enum, ForeignKey, JSON, Numeric, String, func,
# # )
# # from sqlalchemy.dialects.mysql import BIGINT
# # from sqlalchemy.orm import Mapped, mapped_column, relationship

# # from app.db.base import Base
# # from app.models.company import Company   # ✅ Company lives here


# # class BillingInterval(str, enum.Enum):
# #     monthly = "monthly"
# #     yearly = "yearly"


# # class SubscriptionStatus(str, enum.Enum):
# #     trialing = "trialing"
# #     past_due = "past_due"
# #     active = "active"
# #     canceled = "canceled"
# #     expired = "expired"


# # class InvoiceStatus(str, enum.Enum):
# #     open = "open"
# #     paid = "paid"
# #     overdue = "overdue"
# #     void = "void"


# # class PaymentStatus(str, enum.Enum):
# #     created = "created"
# #     succeeded = "succeeded"
# #     failed = "failed"


# # class SubscriptionPlan(Base):
# #     __tablename__ = "subscription_plans"
# #     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

# #     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
# #     name: Mapped[str] = mapped_column(String(64), nullable=False)
# #     code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
# #     price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
# #     currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
# #     interval: Mapped[BillingInterval] = mapped_column(
# #         Enum(BillingInterval, native_enum=False, length=16), default=BillingInterval.monthly
# #     )
# #     trial_days: Mapped[int] = mapped_column(default=14)
# #     max_employees: Mapped[int] = mapped_column(default=25)
# #     max_admins: Mapped[int] = mapped_column(default=2)
# #     features: Mapped[dict] = mapped_column(JSON, default=dict)
# #     description: Mapped[str | None] = mapped_column(String(255))
# #     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
# #     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

# #     subscriptions = relationship("Subscription", back_populates="plan")


# # class Subscription(Base):
# #     __tablename__ = "subscriptions"
# #     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

# #     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
# #     company_id: Mapped[int] = mapped_column(
# #         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
# #     )
# #     plan_id: Mapped[int] = mapped_column(
# #         BIGINT(unsigned=True), ForeignKey("subscription_plans.id")
# #     )
# #     status: Mapped[SubscriptionStatus] = mapped_column(
# #         Enum(SubscriptionStatus, native_enum=False, length=16),
# #         default=SubscriptionStatus.trialing,
# #     )
# #     current_period_start: Mapped[datetime | None] = mapped_column(DateTime)
# #     current_period_end: Mapped[datetime | None] = mapped_column(DateTime)
# #     trial_ends_at: Mapped[datetime | None] = mapped_column(DateTime)
# #     cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False)
# #     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

# #     plan = relationship("SubscriptionPlan", back_populates="subscriptions")


# # class Invoice(Base):
# #     __tablename__ = "invoices"
# #     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

# #     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
# #     company_id: Mapped[int] = mapped_column(
# #         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
# #     )
# #     subscription_id: Mapped[int | None] = mapped_column(
# #         BIGINT(unsigned=True), ForeignKey("subscriptions.id", ondelete="SET NULL")
# #     )
# #     number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
# #     status: Mapped[InvoiceStatus] = mapped_column(
# #         Enum(InvoiceStatus, native_enum=False, length=16), default=InvoiceStatus.open
# #     )
# #     currency: Mapped[str] = mapped_column(String(8), default="INR")
# #     subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
# #     total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
# #     amount_paid: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
# #     issued_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
# #     due_at: Mapped[datetime | None] = mapped_column(DateTime)
# #     paid_at: Mapped[datetime | None] = mapped_column(DateTime)
# #     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# # class Payment(Base):
# #     __tablename__ = "payments"
# #     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

# #     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
# #     company_id: Mapped[int] = mapped_column(
# #         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
# #     )
# #     invoice_id: Mapped[int] = mapped_column(
# #         BIGINT(unsigned=True), ForeignKey("invoices.id", ondelete="CASCADE"), index=True
# #     )
# #     amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
# #     currency: Mapped[str] = mapped_column(String(8), default="INR")
# #     method: Mapped[str] = mapped_column(String(32), default="razorpay")
# #     status: Mapped[PaymentStatus] = mapped_column(
# #         Enum(PaymentStatus, native_enum=False, length=16), default=PaymentStatus.created
# #     )
# #     reference: Mapped[str | None] = mapped_column(String(128))
# #     razorpay_order_id: Mapped[str | None] = mapped_column(String(64), index=True)
# #     razorpay_payment_id: Mapped[str | None] = mapped_column(String(64), index=True)
# #     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
# #     last_payment_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
# #     last_order_id: Mapped[str | None] = mapped_column(String(128), nullable=True)




# # app/models/billing.py
# from datetime import datetime
# from decimal import Decimal
# import enum

# from sqlalchemy import (
#     Boolean, DateTime, Enum, ForeignKey, JSON, Numeric, String, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class BillingInterval(str, enum.Enum):
#     monthly = "monthly"
#     quarterly = "quarterly"
#     yearly = "yearly"


# class SubscriptionStatus(str, enum.Enum):
#     trialing = "trialing"
#     past_due = "past_due"
#     active = "active"
#     canceled = "canceled"
#     expired = "expired"


# class InvoiceStatus(str, enum.Enum):
#     open = "open"
#     paid = "paid"
#     overdue = "overdue"
#     void = "void"


# class PaymentStatus(str, enum.Enum):
#     created = "created"
#     succeeded = "succeeded"
#     failed = "failed"


# class SubscriptionPlan(Base):
#     __tablename__ = "subscription_plans"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(64), nullable=False)
#     code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
#     price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
#     interval: Mapped[BillingInterval] = mapped_column(
#         Enum(BillingInterval, native_enum=False, length=16), default=BillingInterval.monthly
#     )
#     trial_days: Mapped[int] = mapped_column(default=14)
#     max_employees: Mapped[int] = mapped_column(default=25)
#     max_admins: Mapped[int] = mapped_column(default=2)
#     features: Mapped[dict] = mapped_column(JSON, default=dict)
#     description: Mapped[str | None] = mapped_column(String(255))
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

#     subscriptions = relationship("CompanySubscription", back_populates="plan")


# class CompanySubscription(Base):
#     """
#     ✅ DB table is `company_subscriptions` (matches your existing rows).
#     ✅ Class name is `CompanySubscription` (matches Company.subscription).
#     """
#     __tablename__ = "company_subscriptions"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     plan_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("subscription_plans.id")
#     )
#     status: Mapped[SubscriptionStatus] = mapped_column(
#         Enum(SubscriptionStatus, native_enum=False, length=16),
#         default=SubscriptionStatus.trialing,
#     )
#     current_period_start: Mapped[datetime | None] = mapped_column(DateTime)
#     current_period_end: Mapped[datetime | None] = mapped_column(DateTime)
#     trial_ends_at: Mapped[datetime | None] = mapped_column(DateTime)
#     cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

#     # payment traceability (used by /payments/verify)
#     last_payment_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
#     last_order_id: Mapped[str | None] = mapped_column(String(128), nullable=True)

#     plan = relationship("SubscriptionPlan", back_populates="subscriptions")
#     company = relationship("Company", back_populates="subscription")


# # ✅ Alias — old imports `from app.models.billing import Subscription` keep working.
# Subscription = CompanySubscription


# class Invoice(Base):
#     __tablename__ = "invoices"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     subscription_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("company_subscriptions.id", ondelete="SET NULL")
#     )
#     number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
#     status: Mapped[InvoiceStatus] = mapped_column(
#         Enum(InvoiceStatus, native_enum=False, length=16), default=InvoiceStatus.open
#     )
#     currency: Mapped[str] = mapped_column(String(8), default="INR")
#     subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     amount_paid: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     issued_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
#     due_at: Mapped[datetime | None] = mapped_column(DateTime)
#     paid_at: Mapped[datetime | None] = mapped_column(DateTime)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# class Payment(Base):
#     __tablename__ = "payments"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     invoice_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("invoices.id", ondelete="SET NULL"), index=True
#     )
#     amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     currency: Mapped[str] = mapped_column(String(8), default="INR")
#     method: Mapped[str] = mapped_column(String(32), default="razorpay")
#     status: Mapped[PaymentStatus] = mapped_column(
#         Enum(PaymentStatus, native_enum=False, length=16), default=PaymentStatus.created
#     )
#     reference: Mapped[str | None] = mapped_column(String(128))
#     razorpay_order_id: Mapped[str | None] = mapped_column(String(64), index=True)
#     razorpay_payment_id: Mapped[str | None] = mapped_column(String(64), index=True)
#     paid_at: Mapped[datetime | None] = mapped_column(DateTime)
#     meta: Mapped[dict] = mapped_column(JSON, default=dict)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())







# # app/models/billing.py
# from __future__ import annotations

# import enum
# from datetime import datetime
# from decimal import Decimal

# from sqlalchemy import (
#     Boolean, DateTime, Enum, ForeignKey, Integer, JSON, Numeric, String, Text, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class BillingInterval(str, enum.Enum):
#     monthly = "monthly"
#     quarterly = "quarterly"
#     yearly = "yearly"


# class SubscriptionStatus(str, enum.Enum):
#     trialing = "trialing"
#     active = "active"
#     past_due = "past_due"
#     canceled = "canceled"
#     expired = "expired"


# class InvoiceStatus(str, enum.Enum):
#     draft = "draft"
#     open = "open"
#     partial = "partial"
#     paid = "paid"
#     void = "void"
#     overdue = "overdue"


# class PaymentStatus(str, enum.Enum):
#     pending = "pending"
#     succeeded = "succeeded"
#     failed = "failed"
#     refunded = "refunded"


# class SubscriptionPlan(Base):
#     __tablename__ = "subscription_plans"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(100), nullable=False)
#     code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
#     description: Mapped[str | None] = mapped_column(Text)

#     # ── Base pricing ──────────────────────────────────────
#     price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
#     interval: Mapped[BillingInterval] = mapped_column(
#         Enum(BillingInterval), default=BillingInterval.monthly, nullable=False
#     )

#     # ── Per-user pricing (NEW) ────────────────────────────
#     # If per_user_pricing=True, base price covers `included_employees`,
#     # then each extra employee costs `per_employee_price`.
#     per_user_pricing: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
#     included_employees: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
#     per_employee_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)

#     # ── Limits ────────────────────────────────────────────
#     max_employees: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
#     max_admins: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
#     trial_days: Mapped[int] = mapped_column(Integer, default=14, nullable=False)

#     # ── Add-on services (NEW) ─────────────────────────────
#     # JSON: {"payroll": 499, "attendance": 199, "hiring": 299, ...}
#     # Each key is a feature module; value is the monthly add-on price.
#     service_prices: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

#     # ── Feature flags ─────────────────────────────────────
#     features: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now()
#     )

#     subscription: Mapped["CompanySubscription | None"] = relationship(back_populates="plan")


# class CompanySubscription(Base):
#     __tablename__ = "company_subscriptions"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     plan_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("subscription_plans.id"), index=True
#     )
#     status: Mapped[SubscriptionStatus] = mapped_column(
#         Enum(SubscriptionStatus), default=SubscriptionStatus.trialing, nullable=False
#     )

#     # ── Billing period ────────────────────────────────────
#     current_period_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
#     current_period_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)
#     trial_ends_at: Mapped[datetime | None] = mapped_column(DateTime)

#     # ── Per-user billing snapshot (NEW) ───────────────────
#     # Snapshot of employee count at billing time — so historical invoices
#     # reflect the correct seat count even if users are added/removed later.
#     billed_seats: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
#     # Selected add-on services: ["payroll", "attendance", ...]
#     selected_services: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

#     # ── Razorpay references ───────────────────────────────
#     last_payment_id: Mapped[str | None] = mapped_column(String(100))
#     last_order_id: Mapped[str | None] = mapped_column(String(100))

#     cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now()
#     )

#     plan: Mapped[SubscriptionPlan] = relationship(back_populates="subscription")


# class Invoice(Base):
#     __tablename__ = "invoices"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     subscription_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("company_subscriptions.id", ondelete="SET NULL")
#     )

#     status: Mapped[InvoiceStatus] = mapped_column(
#         Enum(InvoiceStatus), default=InvoiceStatus.open, nullable=False
#     )
#     currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)

#     # ── Amounts ───────────────────────────────────────────
#     subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
#     tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
#     total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
#     amount_paid: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)

#     # ── Line items (per-user + add-ons) ───────────────────
#     # Example:
#     # [
#     #   {"description": "Growth plan base (up to 25 seats)", "quantity": 1, "unit_price": 2999, "amount": 2999},
#     #   {"description": "Additional employees (15 × ₹99)", "quantity": 15, "unit_price": 99, "amount": 1485},
#     #   {"description": "Payroll add-on", "quantity": 1, "unit_price": 499, "amount": 499}
#     # ]
#     line_items: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

#     issued_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
#     due_at: Mapped[datetime | None] = mapped_column(DateTime)
#     paid_at: Mapped[datetime | None] = mapped_column(DateTime)
#     notes: Mapped[str | None] = mapped_column(Text)


# class Payment(Base):
#     __tablename__ = "payments"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     invoice_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("invoices.id", ondelete="SET NULL"), index=True
#     )

#     amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
#     currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
#     method: Mapped[str] = mapped_column(String(50), default="razorpay", nullable=False)
#     status: Mapped[PaymentStatus] = mapped_column(
#         Enum(PaymentStatus), default=PaymentStatus.succeeded, nullable=False
#     )

#     # ── Razorpay references ───────────────────────────────
#     razorpay_order_id: Mapped[str | None] = mapped_column(String(100), index=True)
#     razorpay_payment_id: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
#     razorpay_signature: Mapped[str | None] = mapped_column(String(255))
#     reference: Mapped[str | None] = mapped_column(String(100))

#     meta: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
#     paid_at: Mapped[datetime | None] = mapped_column(DateTime)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())




# # app/models/billing.py
# from __future__ import annotations

# import enum
# from datetime import datetime
# from decimal import Decimal

# from sqlalchemy import (
#     Boolean, DateTime, Enum, ForeignKey, Integer, JSON, Numeric, String, Text, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class ServiceCode(str, enum.Enum):
#     CORE_HR = "core_hr"          # Always active (Home, Profile, Inbox)
#     PAYROLL = "payroll"          # Payroll, Payslips, Settlements
#     HIRING = "hiring"            # Job Openings, Applications
#     PROJECTS = "projects"        # Projects, Clients, Teams
#     ATTENDANCE = "attendance"    # Emp Attendance, Shifts
#     SOCIAL = "social"            # Posts, Chat, HR Social


# class BillingInterval(str, enum.Enum):
#     monthly = "monthly"
#     quarterly = "quarterly"
#     yearly = "yearly"


# class SubscriptionStatus(str, enum.Enum):
#     trialing = "trialing"
#     active = "active"
#     past_due = "past_due"
#     canceled = "canceled"
#     expired = "expired"


# class InvoiceStatus(str, enum.Enum):
#     draft = "draft"
#     open = "open"
#     partial = "partial"
#     paid = "paid"
#     void = "void"
#     overdue = "overdue"


# class PaymentStatus(str, enum.Enum):
#     pending = "pending"
#     succeeded = "succeeded"
#     failed = "failed"
#     refunded = "refunded"


# class SubscriptionPlan(Base):
#     __tablename__ = "subscription_plans"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(100), nullable=False)
#     code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
#     description: Mapped[str | None] = mapped_column(Text)

#     price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
#     interval: Mapped[BillingInterval] = mapped_column(
#         Enum(BillingInterval), default=BillingInterval.monthly, nullable=False
#     )

#     per_user_pricing: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
#     included_employees: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
#     per_employee_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)

#     max_employees: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
#     max_admins: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
#     trial_days: Mapped[int] = mapped_column(Integer, default=14, nullable=False)

#     service_prices: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
#     features: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now()
#     )

#     subscription: Mapped["CompanySubscription | None"] = relationship(back_populates="plan")


# class CompanySubscription(Base):
#     __tablename__ = "company_subscriptions"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     plan_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("subscription_plans.id"), index=True
#     )
#     status: Mapped[SubscriptionStatus] = mapped_column(
#         Enum(SubscriptionStatus), default=SubscriptionStatus.trialing, nullable=False
#     )

#     current_period_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
#     current_period_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)
#     trial_ends_at: Mapped[datetime | None] = mapped_column(DateTime)

#     billed_seats: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
#     selected_services: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

#     last_payment_id: Mapped[str | None] = mapped_column(String(100))
#     last_order_id: Mapped[str | None] = mapped_column(String(100))

#     cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now()
#     )

#     plan: Mapped[SubscriptionPlan] = relationship(back_populates="subscription")


# class Invoice(Base):
#     __tablename__ = "invoices"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     subscription_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("company_subscriptions.id", ondelete="SET NULL")
#     )

#     status: Mapped[InvoiceStatus] = mapped_column(
#         Enum(InvoiceStatus), default=InvoiceStatus.open, nullable=False
#     )
#     currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)

#     subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
#     tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
#     total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
#     amount_paid: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)

#     line_items: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

#     issued_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
#     due_at: Mapped[datetime | None] = mapped_column(DateTime)
#     paid_at: Mapped[datetime | None] = mapped_column(DateTime)
#     notes: Mapped[str | None] = mapped_column(Text)


# class Payment(Base):
#     __tablename__ = "payments"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     company_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
#     )
#     invoice_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("invoices.id", ondelete="SET NULL"), index=True
#     )

#     amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
#     currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
#     method: Mapped[str] = mapped_column(String(50), default="razorpay", nullable=False)
#     status: Mapped[PaymentStatus] = mapped_column(
#         Enum(PaymentStatus), default=PaymentStatus.succeeded, nullable=False
#     )

#     razorpay_order_id: Mapped[str | None] = mapped_column(String(100), index=True)
#     razorpay_payment_id: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
#     razorpay_signature: Mapped[str | None] = mapped_column(String(255))
#     reference: Mapped[str | None] = mapped_column(String(100))

#     meta: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
#     paid_at: Mapped[datetime | None] = mapped_column(DateTime)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())





# app/models/billing.py
from __future__ import annotations

import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean, DateTime, Enum, ForeignKey, Integer, JSON, Numeric, String, Text, func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ServiceCode(str, enum.Enum):
    CORE_HR = "core_hr"
    PAYROLL = "payroll"
    HIRING = "hiring"
    PROJECTS = "projects"
    ATTENDANCE = "attendance"
    SOCIAL = "social"
    TICKETS = "tickets"
    API = "api"


class BillingInterval(str, enum.Enum):
    monthly = "monthly"
    quarterly = "quarterly"
    yearly = "yearly"


class SubscriptionStatus(str, enum.Enum):
    trialing = "trialing"
    active = "active"
    past_due = "past_due"
    canceled = "canceled"
    expired = "expired"


class InvoiceStatus(str, enum.Enum):
    draft = "draft"
    open = "open"
    partial = "partial"
    paid = "paid"
    void = "void"
    overdue = "overdue"


class PaymentStatus(str, enum.Enum):
    pending = "pending"
    succeeded = "succeeded"
    failed = "failed"
    refunded = "refunded"


class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    interval: Mapped[BillingInterval] = mapped_column(
        Enum(BillingInterval), default=BillingInterval.monthly, nullable=False
    )

    per_user_pricing: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    included_employees: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    per_employee_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)

    max_employees: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
    max_admins: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    trial_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    service_prices: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    features: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    subscription: Mapped["CompanySubscription | None"] = relationship(back_populates="plan")


class CompanySubscription(Base):
    __tablename__ = "company_subscriptions"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
    )
    plan_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("subscription_plans.id"), index=True
    )
    status: Mapped[SubscriptionStatus] = mapped_column(
        Enum(SubscriptionStatus), default=SubscriptionStatus.active, nullable=False
    )

    current_period_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    current_period_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    trial_ends_at: Mapped[datetime | None] = mapped_column(DateTime)

    # ✅ automation columns
    next_renewal_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    auto_renew: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    billed_seats: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    selected_services: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    last_payment_id: Mapped[str | None] = mapped_column(String(100))
    last_order_id: Mapped[str | None] = mapped_column(String(100))

    cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    plan: Mapped[SubscriptionPlan] = relationship(back_populates="subscription")


class Invoice(Base):
    __tablename__ = "invoices"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    company_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
    )
    subscription_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("company_subscriptions.id", ondelete="SET NULL")
    )

    status: Mapped[InvoiceStatus] = mapped_column(
        Enum(InvoiceStatus), default=InvoiceStatus.open, nullable=False
    )
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)

    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    amount_paid: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)

    line_items: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    issued_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    due_at: Mapped[datetime | None] = mapped_column(DateTime)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime)
    notes: Mapped[str | None] = mapped_column(Text)


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True
    )
    invoice_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("invoices.id", ondelete="SET NULL"), index=True
    )

    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    method: Mapped[str] = mapped_column(String(50), default="razorpay", nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus), default=PaymentStatus.succeeded, nullable=False
    )

    razorpay_order_id: Mapped[str | None] = mapped_column(String(100), index=True)
    razorpay_payment_id: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
    razorpay_signature: Mapped[str | None] = mapped_column(String(255))
    reference: Mapped[str | None] = mapped_column(String(100))

    meta: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())