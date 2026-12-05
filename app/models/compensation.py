# from datetime import datetime
# from decimal import Decimal
# from enum import Enum as PyEnum

# from sqlalchemy import (
#     DateTime,
#     Enum,
#     ForeignKey,
#     JSON,
#     Numeric,
#     String,
#     func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class PaymentMethod(str, PyEnum):
#     cash = "Cash"
#     bank_deposit = "Bank Deposit"


# class CompensationKind(str, PyEnum):
#     allowance = "allowance"
#     deduction = "deduction"
#     yearly_allowance = "yearly_allowance"


# class Compensation(Base):
#     __tablename__ = "compensation"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="CASCADE"),
#         unique=True,
#         index=True,
#         nullable=False,
#     )

#     payment_method: Mapped[PaymentMethod] = mapped_column(
#         Enum(PaymentMethod, native_enum=False, length=20),
#         default=PaymentMethod.cash,
#         nullable=False,
#     )

#     # `earnings` carries mixed payloads — numbers, dates, strings. Kept as JSON
#     # so a label like "Appraisal Date" can hold "June 24, 2024" without
#     # forcing a rigid schema on it.
#     earnings: Mapped[list | None] = mapped_column(JSON, nullable=True)

#     # Bank details for `Bank Deposit` payments — matches the modal exactly.
#     bank_details: Mapped[dict | None] = mapped_column(JSON, nullable=True)

#     modified_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("users.id", ondelete="SET NULL"),
#         nullable=True,
#     )
#     modified_on: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), nullable=False
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     lines: Mapped[list["CompensationLine"]] = relationship(
#         "CompensationLine",
#         back_populates="compensation",
#         cascade="all, delete-orphan",
#         order_by="CompensationLine.display_order",
#     )


# class CompensationLine(Base):
#     __tablename__ = "compensation_lines"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), primary_key=True, autoincrement=True
#     )
#     compensation_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True),
#         ForeignKey("compensation.id", ondelete="CASCADE"),
#         index=True,
#         nullable=False,
#     )
#     kind: Mapped[CompensationKind] = mapped_column(
#         Enum(CompensationKind, native_enum=False, length=30),
#         nullable=False,
#         index=True,
#     )
#     label: Mapped[str] = mapped_column(String(150), nullable=False)
#     amount: Mapped[Decimal] = mapped_column(
#         Numeric(15, 2), nullable=False, default=Decimal("0.00")
#     )
#     display_order: Mapped[int] = mapped_column(default=0, nullable=False)

#     compensation: Mapped["Compensation"] = relationship(
#         "Compensation", back_populates="lines"
#     )






from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    JSON,
    Numeric,
    String,
    func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin  # ✅ Import mixin


class PaymentMethod(str, PyEnum):
    cash = "Cash"
    bank_deposit = "Bank Deposit"


class CompensationKind(str, PyEnum):
    allowance = "allowance"
    deduction = "deduction"
    yearly_allowance = "yearly_allowance"


class Compensation(Base, CompanyScopedMixin):  # ✅ Inherit mixin
    __tablename__ = "compensation"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    # user_id stays unique globally — one compensation record per user.
    # The company context is enforced via the user's company_id.
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )

    payment_method: Mapped[PaymentMethod] = mapped_column(
        Enum(PaymentMethod, native_enum=False, length=20),
        default=PaymentMethod.cash,
        nullable=False,
    )

    earnings: Mapped[list | None] = mapped_column(JSON, nullable=True)
    bank_details: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    modified_by_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    modified_on: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    lines: Mapped[list["CompensationLine"]] = relationship(
        "CompensationLine",
        back_populates="compensation",
        cascade="all, delete-orphan",
        order_by="CompensationLine.display_order",
    )

    def __repr__(self) -> str:
        return f"<Compensation user={self.user_id} company={self.company_id}>"


class CompensationLine(Base, CompanyScopedMixin):  # ✅ Inherit mixin
    __tablename__ = "compensation_lines"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), primary_key=True, autoincrement=True
    )
    compensation_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("compensation.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    kind: Mapped[CompensationKind] = mapped_column(
        Enum(CompensationKind, native_enum=False, length=30),
        nullable=False,
        index=True,
    )
    label: Mapped[str] = mapped_column(String(150), nullable=False)
    amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2), nullable=False, default=Decimal("0.00")
    )
    display_order: Mapped[int] = mapped_column(default=0, nullable=False)

    compensation: Mapped["Compensation"] = relationship(
        "Compensation", back_populates="lines"
    )