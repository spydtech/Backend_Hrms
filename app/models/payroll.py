# from datetime import date, datetime
# from decimal import Decimal

# from sqlalchemy import (
#     Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT, LONGTEXT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class PayrollBatch(Base):
#     __tablename__ = "payroll_batches"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(30), nullable=False, default="Active")
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     last_payroll_run_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )

#     members = relationship(
#         "PayrollBatchMember", back_populates="batch",
#         cascade="all, delete-orphan", lazy="selectin",
#     )
#     created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")


# class PayrollBatchMember(Base):
#     __tablename__ = "payroll_batch_members"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     batch_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_batches.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     monthly_basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     monthly_hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     monthly_allowances: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     joined_on: Mapped[date | None] = mapped_column(Date, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     batch = relationship("PayrollBatch", back_populates="members")
#     user = relationship("User", lazy="selectin")


# class Allowance(Base):
#     __tablename__ = "payroll_allowances"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     display_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     allowance_code: Mapped[str] = mapped_column(String(100), nullable=False)
#     taxable: Mapped[str] = mapped_column(String(30), default="Partially")
#     lop: Mapped[str] = mapped_column(String(10), default="No")
#     pf: Mapped[str] = mapped_column(String(10), default="No")
#     esi: Mapped[str] = mapped_column(String(10), default="No")
#     pt: Mapped[str] = mapped_column(String(10), default="No")
#     amount: Mapped[str] = mapped_column(String(100), default="0")
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# class Deduction(Base):
#     __tablename__ = "payroll_deductions"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     display_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     deduction_code: Mapped[str] = mapped_column(String(100), nullable=False)
#     dtype: Mapped[str] = mapped_column("dtype", String(30), default="Percentage")
#     deduction_on: Mapped[str] = mapped_column(String(30), default="Post Tax")
#     amount: Mapped[str] = mapped_column(String(100), default="0")
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# class PayrollSettings(Base):
#     __tablename__ = "payroll_settings"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     frequency: Mapped[str] = mapped_column(String(30), default="Monthly")
#     pay_period_start_day: Mapped[int] = mapped_column(Integer, default=1)
#     starting_month: Mapped[int] = mapped_column(Integer, default=1)
#     starting_year: Mapped[int] = mapped_column(Integer, default=2024)
#     pay_days_basis: Mapped[str] = mapped_column(String(50), default="Actual Days in Month")
#     include_weekly_offs: Mapped[bool] = mapped_column(Boolean, default=True)
#     include_holidays: Mapped[bool] = mapped_column(Boolean, default=True)
#     basic_percentage: Mapped[int] = mapped_column(Integer, default=20)
#     tds_calculation: Mapped[str] = mapped_column(String(30), default="Monthly")
#     tds_preference: Mapped[str] = mapped_column(String(10), default="1")
#     rounding_type: Mapped[str] = mapped_column(String(30), default="No Round")
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )


# class PaySlipSetting(Base):
#     __tablename__ = "payslip_settings"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     show_date_of_joining: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_department: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_ytd_amounts: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_address_info: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_it_declaration: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_aadhaar: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_bank_information: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pan: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_payment_method: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_esi: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_paid_days: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pf: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_leave_balance: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pf_uan: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_additional_income_tax: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_tax_regime: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_masked_numbers: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_loss_of_pay_days: Mapped[bool] = mapped_column(Boolean, default=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )


# class PayrollRun(Base):
#     __tablename__ = "payroll_runs"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     batch_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_batches.id", ondelete="SET NULL"),
#         nullable=True, index=True,
#     )
#     pay_period_start: Mapped[date] = mapped_column(Date, nullable=False)
#     pay_period_end: Mapped[date] = mapped_column(Date, nullable=False)
#     payroll_type: Mapped[str] = mapped_column(String(30), default="Monthly")
#     status: Mapped[str] = mapped_column(String(30), default="Draft")

#     total_employees: Mapped[int] = mapped_column(Integer, default=0)
#     total_gross: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_deductions: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_net: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_tds: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_pf: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_esi: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

#     started_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     started_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)

#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )

#     batch = relationship("PayrollBatch", lazy="selectin")
#     started_by = relationship("User", foreign_keys=[started_by_id], lazy="selectin")
#     payslips = relationship(
#         "Payslip", back_populates="payroll_run",
#         cascade="all, delete-orphan", lazy="selectin",
#     )


# class Payslip(Base):
#     __tablename__ = "payslips"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     payroll_run_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_runs.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )

#     basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     allowances: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     actual_gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     pf_employee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     pf_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     esi_employee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     esi_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     professional_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     income_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     surcharge: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     cess: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     lop_days: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=0)
#     lop_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     total_deductions: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     earnings_json: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
#     deductions_json: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)

#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     payroll_run = relationship("PayrollRun", back_populates="payslips")
#     user = relationship("User", lazy="selectin")


# class PayrollForm(Base):
#     __tablename__ = "payroll_forms"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     form_type: Mapped[str] = mapped_column(String(50), nullable=False)
#     financial_year: Mapped[str] = mapped_column(String(20), nullable=False)
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     created_for_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     created_on: Mapped[date] = mapped_column(Date, default=date.today)
#     file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     status: Mapped[str] = mapped_column(String(30), default="Generated")

#     created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")
#     created_for = relationship("User", foreign_keys=[created_for_id], lazy="selectin")


# class Settlement(Base):
#     __tablename__ = "settlements"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     run_date: Mapped[date] = mapped_column(Date, default=date.today)
#     status: Mapped[str] = mapped_column(String(30), default="Pending")
#     pay_period_start: Mapped[date | None] = mapped_column(Date, nullable=True)
#     pay_period_end: Mapped[date | None] = mapped_column(Date, nullable=True)
#     gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     income_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     surcharge: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     cess: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     user = relationship("User", lazy="selectin")


# class PayrollActivity(Base):
#     __tablename__ = "payroll_activities"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     action: Mapped[str] = mapped_column(String(100), nullable=False)
#     description: Mapped[str] = mapped_column(Text, nullable=False)
#     entity_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
#     entity_id: Mapped[int | None] = mapped_column(BIGINT(unsigned=True), nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     user = relationship("User", lazy="selectin")




# from datetime import date, datetime
# from decimal import Decimal

# from sqlalchemy import (
#     Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text,
#     UniqueConstraint, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT, LONGTEXT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base
# from app.models.company import CompanyScopedMixin  # ✅ Import mixin


# class PayrollBatch(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "payroll_batches"
#     __table_args__ = (
#         # ✅ Batch name unique per company, not globally
#         UniqueConstraint("company_id", "name", name="uq_payroll_batch_company_name"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(30), nullable=False, default="Active")
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     last_payroll_run_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )

#     members = relationship(
#         "PayrollBatchMember", back_populates="batch",
#         cascade="all, delete-orphan", lazy="selectin",
#     )
#     created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")


# class PayrollBatchMember(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "payroll_batch_members"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     batch_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_batches.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     monthly_basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     monthly_hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     monthly_allowances: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     joined_on: Mapped[date | None] = mapped_column(Date, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     batch = relationship("PayrollBatch", back_populates="members")
#     user = relationship("User", lazy="selectin")


# class Allowance(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "payroll_allowances"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     display_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     allowance_code: Mapped[str] = mapped_column(String(100), nullable=False)
#     taxable: Mapped[str] = mapped_column(String(30), default="Partially")
#     lop: Mapped[str] = mapped_column(String(10), default="No")
#     pf: Mapped[str] = mapped_column(String(10), default="No")
#     esi: Mapped[str] = mapped_column(String(10), default="No")
#     pt: Mapped[str] = mapped_column(String(10), default="No")
#     amount: Mapped[str] = mapped_column(String(100), default="0")
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# class Deduction(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "payroll_deductions"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     display_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     deduction_code: Mapped[str] = mapped_column(String(100), nullable=False)
#     dtype: Mapped[str] = mapped_column("dtype", String(30), default="Percentage")
#     deduction_on: Mapped[str] = mapped_column(String(30), default="Post Tax")
#     amount: Mapped[str] = mapped_column(String(100), default="0")
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# class PayrollSettings(Base, CompanyScopedMixin):  # ✅ One per company
#     __tablename__ = "payroll_settings"
#     __table_args__ = (
#         UniqueConstraint("company_id", name="uq_payroll_settings_company"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     frequency: Mapped[str] = mapped_column(String(30), default="Monthly")
#     pay_period_start_day: Mapped[int] = mapped_column(Integer, default=1)
#     starting_month: Mapped[int] = mapped_column(Integer, default=1)
#     starting_year: Mapped[int] = mapped_column(Integer, default=2024)
#     pay_days_basis: Mapped[str] = mapped_column(String(50), default="Actual Days in Month")
#     include_weekly_offs: Mapped[bool] = mapped_column(Boolean, default=True)
#     include_holidays: Mapped[bool] = mapped_column(Boolean, default=True)
#     basic_percentage: Mapped[int] = mapped_column(Integer, default=20)
#     tds_calculation: Mapped[str] = mapped_column(String(30), default="Monthly")
#     tds_preference: Mapped[str] = mapped_column(String(10), default="1")
#     rounding_type: Mapped[str] = mapped_column(String(30), default="No Round")
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )


# class PaySlipSetting(Base, CompanyScopedMixin):  # ✅ One per company
#     __tablename__ = "payslip_settings"
#     __table_args__ = (
#         UniqueConstraint("company_id", name="uq_payslip_settings_company"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     show_date_of_joining: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_department: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_ytd_amounts: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_address_info: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_it_declaration: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_aadhaar: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_bank_information: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pan: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_payment_method: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_esi: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_paid_days: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pf: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_leave_balance: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pf_uan: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_additional_income_tax: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_tax_regime: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_masked_numbers: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_loss_of_pay_days: Mapped[bool] = mapped_column(Boolean, default=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )


# class PayrollRun(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "payroll_runs"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     batch_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_batches.id", ondelete="SET NULL"),
#         nullable=True, index=True,
#     )
#     pay_period_start: Mapped[date] = mapped_column(Date, nullable=False)
#     pay_period_end: Mapped[date] = mapped_column(Date, nullable=False)
#     payroll_type: Mapped[str] = mapped_column(String(30), default="Monthly")
#     status: Mapped[str] = mapped_column(String(30), default="Draft")

#     total_employees: Mapped[int] = mapped_column(Integer, default=0)
#     total_gross: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_deductions: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_net: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_tds: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_pf: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_esi: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

#     started_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     started_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)

#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )

#     batch = relationship("PayrollBatch", lazy="selectin")
#     started_by = relationship("User", foreign_keys=[started_by_id], lazy="selectin")
#     payslips = relationship(
#         "Payslip", back_populates="payroll_run",
#         cascade="all, delete-orphan", lazy="selectin",
#     )


# class Payslip(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "payslips"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     payroll_run_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_runs.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )

#     basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     allowances: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     actual_gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     pf_employee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     pf_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     esi_employee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     esi_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     professional_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     income_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     surcharge: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     cess: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     lop_days: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=0)
#     lop_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     total_deductions: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     earnings_json: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
#     deductions_json: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)

#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     payroll_run = relationship("PayrollRun", back_populates="payslips")
#     user = relationship("User", lazy="selectin")


# class PayrollForm(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "payroll_forms"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     form_type: Mapped[str] = mapped_column(String(50), nullable=False)
#     financial_year: Mapped[str] = mapped_column(String(20), nullable=False)
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     created_for_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     created_on: Mapped[date] = mapped_column(Date, default=date.today)
#     file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     status: Mapped[str] = mapped_column(String(30), default="Generated")

#     created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")
#     created_for = relationship("User", foreign_keys=[created_for_id], lazy="selectin")


# class Settlement(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "settlements"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     run_date: Mapped[date] = mapped_column(Date, default=date.today)
#     status: Mapped[str] = mapped_column(String(30), default="Pending")
#     pay_period_start: Mapped[date | None] = mapped_column(Date, nullable=True)
#     pay_period_end: Mapped[date | None] = mapped_column(Date, nullable=True)
#     gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     income_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     surcharge: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     cess: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     user = relationship("User", lazy="selectin")


# class PayrollActivity(Base, CompanyScopedMixin):  # ✅ Inherit mixin
#     __tablename__ = "payroll_activities"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     action: Mapped[str] = mapped_column(String(100), nullable=False)
#     description: Mapped[str] = mapped_column(Text, nullable=False)
#     entity_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
#     entity_id: Mapped[int | None] = mapped_column(BIGINT(unsigned=True), nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     user = relationship("User", lazy="selectin")





# from datetime import date, datetime
# from decimal import Decimal

# from sqlalchemy import (
#     Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text,
#     UniqueConstraint, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT, LONGTEXT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base
# from app.models.company import CompanyScopedMixin


# class PayrollBatch(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_batches"
#     __table_args__ = (
#         UniqueConstraint("company_id", "name", name="uq_payroll_batch_company_name"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(30), nullable=False, default="Active")
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     last_payroll_run_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )

#     members = relationship(
#         "PayrollBatchMember", back_populates="batch",
#         cascade="all, delete-orphan", lazy="selectin",
#     )
#     created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")


# class PayrollBatchMember(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_batch_members"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     batch_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_batches.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     monthly_basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     monthly_hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     monthly_allowances: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
#     joined_on: Mapped[date | None] = mapped_column(Date, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     batch = relationship("PayrollBatch", back_populates="members")
#     user = relationship("User", lazy="selectin")


# class Allowance(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_allowances"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     display_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     allowance_code: Mapped[str] = mapped_column(String(100), nullable=False)
#     taxable: Mapped[str] = mapped_column(String(30), default="Partially")
#     lop: Mapped[str] = mapped_column(String(10), default="No")
#     pf: Mapped[str] = mapped_column(String(10), default="No")
#     esi: Mapped[str] = mapped_column(String(10), default="No")
#     pt: Mapped[str] = mapped_column(String(10), default="No")
#     amount: Mapped[str] = mapped_column(String(100), default="0")
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# class Deduction(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_deductions"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     display_name: Mapped[str] = mapped_column(String(150), nullable=False)
#     deduction_code: Mapped[str] = mapped_column(String(100), nullable=False)
#     dtype: Mapped[str] = mapped_column("dtype", String(30), default="Percentage")
#     deduction_on: Mapped[str] = mapped_column(String(30), default="Post Tax")
#     amount: Mapped[str] = mapped_column(String(100), default="0")
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# class PayrollSettings(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_settings"
#     __table_args__ = (
#         UniqueConstraint("company_id", name="uq_payroll_settings_company"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     frequency: Mapped[str] = mapped_column(String(30), default="Monthly")
#     pay_period_start_day: Mapped[int] = mapped_column(Integer, default=1)
#     starting_month: Mapped[int] = mapped_column(Integer, default=1)
#     starting_year: Mapped[int] = mapped_column(Integer, default=2024)
#     pay_days_basis: Mapped[str] = mapped_column(String(50), default="Actual Days in Month")
#     include_weekly_offs: Mapped[bool] = mapped_column(Boolean, default=True)
#     include_holidays: Mapped[bool] = mapped_column(Boolean, default=True)
#     basic_percentage: Mapped[int] = mapped_column(Integer, default=20)
#     tds_calculation: Mapped[str] = mapped_column(String(30), default="Monthly")
#     tds_preference: Mapped[str] = mapped_column(String(10), default="1")
#     rounding_type: Mapped[str] = mapped_column(String(30), default="No Round")
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )


# class PaySlipSetting(Base, CompanyScopedMixin):
#     __tablename__ = "payslip_settings"
#     __table_args__ = (
#         UniqueConstraint("company_id", name="uq_payslip_settings_company"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     show_date_of_joining: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_department: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_ytd_amounts: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_address_info: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_it_declaration: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_aadhaar: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_bank_information: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pan: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_payment_method: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_esi: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_paid_days: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pf: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_leave_balance: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_pf_uan: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_additional_income_tax: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_tax_regime: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_masked_numbers: Mapped[bool] = mapped_column(Boolean, default=False)
#     show_loss_of_pay_days: Mapped[bool] = mapped_column(Boolean, default=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )


# class PayrollRun(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_runs"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     batch_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_batches.id", ondelete="SET NULL"),
#         nullable=True, index=True,
#     )
#     pay_period_start: Mapped[date] = mapped_column(Date, nullable=False)
#     pay_period_end: Mapped[date] = mapped_column(Date, nullable=False)
#     payroll_type: Mapped[str] = mapped_column(String(30), default="Monthly")
#     status: Mapped[str] = mapped_column(String(30), default="Draft")

#     total_employees: Mapped[int] = mapped_column(Integer, default=0)
#     total_gross: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_deductions: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_net: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_tds: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_pf: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
#     total_esi: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

#     started_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     started_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)

#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
#     )

#     batch = relationship("PayrollBatch", lazy="selectin")
#     started_by = relationship("User", foreign_keys=[started_by_id], lazy="selectin")
#     payslips = relationship(
#         "Payslip", back_populates="payroll_run",
#         cascade="all, delete-orphan", lazy="selectin",
#     )


# class Payslip(Base, CompanyScopedMixin):
#     __tablename__ = "payslips"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     payroll_run_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("payroll_runs.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )

#     basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     allowances: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     actual_gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     pf_employee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     pf_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     esi_employee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     esi_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     professional_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     income_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     surcharge: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     cess: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     lop_days: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=0)
#     lop_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     total_deductions: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

#     earnings_json: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)
#     deductions_json: Mapped[str | None] = mapped_column(LONGTEXT, nullable=True)

#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     payroll_run = relationship("PayrollRun", back_populates="payslips")
#     user = relationship("User", lazy="selectin")


# class PayrollForm(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_forms"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     form_type: Mapped[str] = mapped_column(String(50), nullable=False)
#     financial_year: Mapped[str] = mapped_column(String(20), nullable=False)
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     created_for_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     created_on: Mapped[date] = mapped_column(Date, default=date.today)
#     file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     status: Mapped[str] = mapped_column(String(30), default="Generated")

#     created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")
#     created_for = relationship("User", foreign_keys=[created_for_id], lazy="selectin")


# class Settlement(Base, CompanyScopedMixin):
#     __tablename__ = "settlements"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     run_date: Mapped[date] = mapped_column(Date, default=date.today)
#     status: Mapped[str] = mapped_column(String(30), default="Pending")
#     pay_period_start: Mapped[date | None] = mapped_column(Date, nullable=True)
#     pay_period_end: Mapped[date | None] = mapped_column(Date, nullable=True)
#     gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     income_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     surcharge: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     cess: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     user = relationship("User", lazy="selectin")


# class PayrollActivity(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_activities"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
#     )
#     action: Mapped[str] = mapped_column(String(100), nullable=False)
#     description: Mapped[str] = mapped_column(Text, nullable=False)
#     entity_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
#     entity_id: Mapped[int | None] = mapped_column(BIGINT(unsigned=True), nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     user = relationship("User", lazy="selectin")




# app/models/payroll.py
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric,
    String, Text, UniqueConstraint, func,
)
from sqlalchemy.dialects.mysql import BIGINT, LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin


# ─────────────────────────────────────────────────────────────
# Settings
# ─────────────────────────────────────────────────────────────
class PayrollSettings(Base, CompanyScopedMixin):
    __tablename__ = "payroll_settings"
    __table_args__ = (
        UniqueConstraint("company_id", name="uq_payroll_settings_company"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)

    # Schedule
    frequency: Mapped[str] = mapped_column(String(30), default="Monthly")  # Monthly | Weekly | Bi-Weekly
    pay_period_start_day: Mapped[int] = mapped_column(Integer, default=1)
    pay_period_end_day: Mapped[int] = mapped_column(Integer, default=31)
    pay_days_basis: Mapped[str] = mapped_column(String(50), default="Actual Days in Month")
    include_weekly_offs: Mapped[bool] = mapped_column(Boolean, default=True)
    include_holidays: Mapped[bool] = mapped_column(Boolean, default=True)
    currency: Mapped[str] = mapped_column(String(8), default="INR")

    # PF
    pf_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    pf_employee_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=12.00)
    pf_employer_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=12.00)
    pf_wage_ceiling: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=15000)
    pf_on_actual_basic: Mapped[bool] = mapped_column(Boolean, default=False)

    # ESI
    esi_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    esi_employee_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0.75)
    esi_employer_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=3.25)
    esi_wage_ceiling: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=21000)

    # Professional Tax
    pt_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    pt_state: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    pt_slabs_json: Mapped[Optional[str]] = mapped_column(LONGTEXT, nullable=True)  # JSON: [{from,to,amount}]

    # TDS / Income tax
    tds_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    tds_regime: Mapped[str] = mapped_column(String(10), default="New")  # New | Old
    tds_calculation: Mapped[str] = mapped_column(String(20), default="Monthly")  # Monthly | Annual

    # Other
    basic_percentage: Mapped[int] = mapped_column(Integer, default=40)
    lop_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    rounding_type: Mapped[str] = mapped_column(String(30), default="No Round")

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
    )


class PaySlipSetting(Base, CompanyScopedMixin):
    __tablename__ = "payslip_settings"
    __table_args__ = (
        UniqueConstraint("company_id", name="uq_payslip_settings_company"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    show_date_of_joining: Mapped[bool] = mapped_column(Boolean, default=False)
    show_department: Mapped[bool] = mapped_column(Boolean, default=False)
    show_ytd_amounts: Mapped[bool] = mapped_column(Boolean, default=False)
    show_address_info: Mapped[bool] = mapped_column(Boolean, default=False)
    show_it_declaration: Mapped[bool] = mapped_column(Boolean, default=False)
    show_aadhaar: Mapped[bool] = mapped_column(Boolean, default=False)
    show_bank_information: Mapped[bool] = mapped_column(Boolean, default=False)
    show_pan: Mapped[bool] = mapped_column(Boolean, default=False)
    show_payment_method: Mapped[bool] = mapped_column(Boolean, default=False)
    show_esi: Mapped[bool] = mapped_column(Boolean, default=False)
    show_paid_days: Mapped[bool] = mapped_column(Boolean, default=False)
    show_pf: Mapped[bool] = mapped_column(Boolean, default=False)
    show_leave_balance: Mapped[bool] = mapped_column(Boolean, default=False)
    show_pf_uan: Mapped[bool] = mapped_column(Boolean, default=False)
    show_additional_income_tax: Mapped[bool] = mapped_column(Boolean, default=False)
    show_tax_regime: Mapped[bool] = mapped_column(Boolean, default=False)
    show_masked_numbers: Mapped[bool] = mapped_column(Boolean, default=False)
    show_loss_of_pay_days: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
    )


# ─────────────────────────────────────────────────────────────
# Salary Components (company-defined earnings / deductions)
# ─────────────────────────────────────────────────────────────
class SalaryComponent(Base, CompanyScopedMixin):
    __tablename__ = "payroll_salary_components"
    __table_args__ = (
        UniqueConstraint("company_id", "code", name="uq_salary_component_company_code"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(60), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)  # earning | deduction
    category: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)

    calc_type: Mapped[str] = mapped_column(String(30), default="fixed")  # fixed | percent_basic | percent_gross | percent_ctc
    value: Mapped[Decimal] = mapped_column(Numeric(12, 4), default=0)

    taxable: Mapped[bool] = mapped_column(Boolean, default=True)
    part_of_pf: Mapped[bool] = mapped_column(Boolean, default=False)
    part_of_esi: Mapped[bool] = mapped_column(Boolean, default=False)
    part_of_pt: Mapped[bool] = mapped_column(Boolean, default=True)
    part_of_lop: Mapped[bool] = mapped_column(Boolean, default=False)
    is_statutory: Mapped[bool] = mapped_column(Boolean, default=False)

    display_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# ─────────────────────────────────────────────────────────────
# Employee Salary Structure
# ─────────────────────────────────────────────────────────────
class EmployeeSalary(Base, CompanyScopedMixin):
    __tablename__ = "payroll_employee_salaries"
    __table_args__ = (
        UniqueConstraint("company_id", "user_id", "effective_from", name="uq_emp_salary_effective"),
        Index("ix_emp_salary_company_user_current", "company_id", "user_id", "is_current"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False,
    )
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    ctc: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    monthly_gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    components_json: Mapped[Optional[str]] = mapped_column(LONGTEXT, nullable=True)  # [{code,amount}]
    is_current: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    user = relationship("User", lazy="selectin")


# ─────────────────────────────────────────────────────────────
# Batches (pay groups)
# ─────────────────────────────────────────────────────────────
class PayrollBatch(Base, CompanyScopedMixin):
    __tablename__ = "payroll_batches"
    __table_args__ = (
        UniqueConstraint("company_id", "name", name="uq_payroll_batch_company_name"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="Active")
    created_by_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
    )
    last_payroll_run_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
    )

    members = relationship(
        "PayrollBatchMember", back_populates="batch",
        cascade="all, delete-orphan", lazy="selectin",
    )


class PayrollBatchMember(Base, CompanyScopedMixin):
    __tablename__ = "payroll_batch_members"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    batch_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("payroll_batches.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    monthly_basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    monthly_hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    monthly_allowances: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    components_json: Mapped[Optional[str]] = mapped_column(LONGTEXT, nullable=True)
    joined_on: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    batch = relationship("PayrollBatch", back_populates="members")
    user = relationship("User", lazy="selectin")


# ─────────────────────────────────────────────────────────────
# Runs
# ─────────────────────────────────────────────────────────────
class PayrollRun(Base, CompanyScopedMixin):
    __tablename__ = "payroll_runs"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    batch_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("payroll_batches.id", ondelete="SET NULL"), nullable=True, index=True,
    )
    pay_period_start: Mapped[date] = mapped_column(Date, nullable=False)
    pay_period_end: Mapped[date] = mapped_column(Date, nullable=False)
    payroll_type: Mapped[str] = mapped_column(String(30), default="Monthly")
    status: Mapped[str] = mapped_column(String(30), default="Draft")
    # Draft -> Processing -> Review -> Completed -> Paid  (or Voided)

    total_employees: Mapped[int] = mapped_column(Integer, default=0)
    total_gross: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_deductions: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_net: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_tds: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_pf: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_esi: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total_pt: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)

    started_by_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
    )
    started_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
    )

    batch = relationship("PayrollBatch", lazy="selectin")
    payslips = relationship(
        "Payslip", back_populates="payroll_run", cascade="all, delete-orphan", lazy="selectin",
    )


# ─────────────────────────────────────────────────────────────
# Payslip
# ─────────────────────────────────────────────────────────────
class Payslip(Base, CompanyScopedMixin):
    __tablename__ = "payslips"
    __table_args__ = (
        UniqueConstraint("payroll_run_id", "user_id", name="uq_payslip_run_user"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    payroll_run_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("payroll_runs.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )

    # Earnings
    basic: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    hra: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    allowances: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    bonus: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    arrears: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    overtime: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    actual_gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

    # Deductions
    pf_employee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    pf_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    esi_employee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    esi_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    professional_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    income_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    surcharge: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    cess: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    loan_repayment: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    other_deductions: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

    lop_days: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=0)
    lop_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    paid_days: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=0)
    total_working_days: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=0)

    total_deductions: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

    earnings_json: Mapped[Optional[str]] = mapped_column(LONGTEXT, nullable=True)
    deductions_json: Mapped[Optional[str]] = mapped_column(LONGTEXT, nullable=True)

    status: Mapped[str] = mapped_column(String(20), default="Draft")  # Draft | Finalized | Paid
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    payment_reference: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    payroll_run = relationship("PayrollRun", back_populates="payslips")
    user = relationship("User", lazy="selectin")


# ─────────────────────────────────────────────────────────────
# Adjustments & Loans
# ─────────────────────────────────────────────────────────────
class PayrollAdjustment(Base, CompanyScopedMixin):
    __tablename__ = "payroll_adjustments"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    kind: Mapped[str] = mapped_column(String(20), default="bonus")  # bonus | arrear | deduction | reimbursement
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    effective_date: Mapped[date] = mapped_column(Date, default=date.today)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending | applied | cancelled
    applied_run_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), nullable=True)
    created_by_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    user = relationship("User", lazy="selectin")


class LoanAdvance(Base, CompanyScopedMixin):
    __tablename__ = "payroll_loans"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    principal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    outstanding: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    emi: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    start_date: Mapped[date] = mapped_column(Date, default=date.today)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active | closed
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# ─────────────────────────────────────────────────────────────
# Legacy tables (kept so existing screens still work)
# ─────────────────────────────────────────────────────────────
class Allowance(Base, CompanyScopedMixin):
    __tablename__ = "payroll_allowances"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    display_name: Mapped[str] = mapped_column(String(150), nullable=False)
    allowance_code: Mapped[str] = mapped_column(String(100), nullable=False)
    taxable: Mapped[str] = mapped_column(String(30), default="Partially")
    lop: Mapped[str] = mapped_column(String(10), default="No")
    pf: Mapped[str] = mapped_column(String(10), default="No")
    esi: Mapped[str] = mapped_column(String(10), default="No")
    pt: Mapped[str] = mapped_column(String(10), default="No")
    amount: Mapped[str] = mapped_column(String(100), default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class Deduction(Base, CompanyScopedMixin):
    __tablename__ = "payroll_deductions"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    display_name: Mapped[str] = mapped_column(String(150), nullable=False)
    deduction_code: Mapped[str] = mapped_column(String(100), nullable=False)
    dtype: Mapped[str] = mapped_column("dtype", String(30), default="Percentage")
    deduction_on: Mapped[str] = mapped_column(String(30), default="Post Tax")
    amount: Mapped[str] = mapped_column(String(100), default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class PayrollForm(Base, CompanyScopedMixin):
    __tablename__ = "payroll_forms"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    form_type: Mapped[str] = mapped_column(String(50), nullable=False)
    financial_year: Mapped[str] = mapped_column(String(20), nullable=False)
    created_by_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), nullable=True)
    created_for_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    created_on: Mapped[date] = mapped_column(Date, default=date.today)
    file_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="Generated")


class Settlement(Base, CompanyScopedMixin):
    __tablename__ = "settlements"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    run_date: Mapped[date] = mapped_column(Date, default=date.today)
    status: Mapped[str] = mapped_column(String(30), default="Pending")
    pay_period_start: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    pay_period_end: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    gross: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    income_tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    surcharge: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    cess: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


# class PayrollActivity(Base, CompanyScopedMixin):
#     __tablename__ = "payroll_activities"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     user_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), nullable=True)
#     action: Mapped[str] = mapped_column(String(100), nullable=False)
#     description: Mapped[str] = mapped_column(Text, nullable=False)
#     entity_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
#     entity_id: Mapped[Optional[int]] = mapped_column(BIGINT(unsigned=True), nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     user = relationship("User", lazy="selectin")

class PayrollActivity(Base, CompanyScopedMixin):
    __tablename__ = "payroll_activities"

    __table_args__ = {
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
    }

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    entity_type: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )

    entity_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    user = relationship(
        "User",
        foreign_keys=[user_id],
        lazy="selectin",
    )


# ─────────────────────────────────────────────────────────────
# Employee PF / UAN account (HR-entered, not an EPFO balance)
# ─────────────────────────────────────────────────────────────
class EmployeePFAccount(Base, CompanyScopedMixin):
    __tablename__ = "employee_pf_accounts"
    __table_args__ = (
        UniqueConstraint("company_id", "user_id", name="uq_pf_account_company_user"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    uan: Mapped[Optional[str]] = mapped_column(String(12), nullable=True)
    pf_account_number: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    opening_balance: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    opening_balance_as_of: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False,
    )


class PFStatutoryRule(Base, CompanyScopedMixin):
    __tablename__ = "pf_statutory_rules"
    __table_args__ = (
        UniqueConstraint("company_id", "effective_from", name="uq_pf_rule_company_start"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date] = mapped_column(Date, nullable=False)
    employee_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    employer_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    eps_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    pf_wage_ceiling: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    eps_wage_ceiling: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    pf_on_actual_basic: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_by_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class PFMembership(Base, CompanyScopedMixin):
    __tablename__ = "employee_pf_memberships"
    __table_args__ = (
        UniqueConstraint("company_id", "user_id", "effective_from", name="uq_pf_membership_company_user_start"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date] = mapped_column(Date, nullable=False)
    pf_applicable: Mapped[bool] = mapped_column(Boolean, nullable=False)
    eps_applicable: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_by_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class PFRunAllocation(Base, CompanyScopedMixin):
    __tablename__ = "pf_run_allocations"
    __table_args__ = (
        UniqueConstraint("company_id", "payroll_run_id", "user_id", name="uq_pf_allocation_run_user"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    payroll_run_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("payroll_runs.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True,
    )
    rule_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("pf_statutory_rules.id"), nullable=False,
    )
    membership_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("employee_pf_memberships.id"), nullable=False,
    )
    uan: Mapped[Optional[str]] = mapped_column(String(12), nullable=True)
    pf_wages: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    eps_wages: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    employee_pf: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    employer_epf: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    employer_eps: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)


class EPFOPaymentRecord(Base, CompanyScopedMixin):
    __tablename__ = "epfo_payment_records"
    __table_args__ = (
        Index("ix_epfo_payment_company_reference", "company_id", "challan_reference"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    wage_month: Mapped[date] = mapped_column(Date, nullable=False)
    challan_reference: Mapped[str] = mapped_column(String(120), nullable=False)
    filing_reference: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    paid_on: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="Recorded")
    created_by_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    voided_by_id: Mapped[Optional[int]] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
    )
    voided_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    void_reason: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
