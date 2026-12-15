# from datetime import date, datetime
# from decimal import Decimal

# from pydantic import BaseModel, ConfigDict, Field


# class BatchMemberBase(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     user_id: int = Field(validation_alias="userId")
#     monthly_basic: Decimal = Field(default=0, validation_alias="monthlyBasic")
#     monthly_hra: Decimal = Field(default=0, validation_alias="monthlyHra")
#     monthly_allowances: Decimal = Field(default=0, validation_alias="monthlyAllowances")
#     joined_on: date | None = Field(default=None, validation_alias="joinedOn")


# class BatchCreate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     name: str = Field(min_length=2, max_length=150)
#     description: str | None = None
#     status: str = "Active"
#     members: list[BatchMemberBase] = []


# class BatchUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     name: str | None = None
#     description: str | None = None
#     status: str | None = None
#     members: list[BatchMemberBase] | None = None


# class BatchRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     name: str
#     description: str | None = None
#     status: str
#     created_by_id: int | None = Field(default=None, validation_alias="created_by_id")
#     last_payroll_run_at: datetime | None = Field(default=None, validation_alias="last_payroll_run_at")
#     created_at: datetime = Field(validation_alias="created_at")
#     member_count: int = 0
#     members: list[dict] = []


# class AllowanceBase(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     display_name: str = Field(validation_alias="displayName")
#     allowance_code: str = Field(validation_alias="allowanceCode")
#     taxable: str = "Partially"
#     lop: str = "No"
#     pf: str = "No"
#     esi: str = "No"
#     pt: str = "No"
#     amount: str = "0"
#     is_active: bool = Field(default=True, validation_alias="isActive")


# class AllowanceCreate(AllowanceBase):
#     pass


# class AllowanceUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     display_name: str | None = None
#     allowance_code: str | None = None
#     taxable: str | None = None
#     lop: str | None = None
#     pf: str | None = None
#     esi: str | None = None
#     pt: str | None = None
#     amount: str | None = None
#     is_active: bool | None = None


# class AllowanceRead(AllowanceBase):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     created_at: datetime


# class DeductionBase(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     display_name: str = Field(validation_alias="displayName")
#     deduction_code: str = Field(validation_alias="deductionCode")
#     dtype: str = Field(default="Percentage", validation_alias="dtype")
#     deduction_on: str = Field(default="Post Tax", validation_alias="deductionOn")
#     amount: str = "0"
#     is_active: bool = Field(default=True, validation_alias="isActive")


# class DeductionCreate(DeductionBase):
#     pass


# class DeductionUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     display_name: str | None = None
#     deduction_code: str | None = None
#     dtype: str | None = None
#     deduction_on: str | None = None
#     amount: str | None = None
#     is_active: bool | None = None


# class DeductionRead(DeductionBase):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     created_at: datetime


# class PayrollSettingsRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     frequency: str
#     pay_period_start_day: int
#     starting_month: int
#     starting_year: int
#     pay_days_basis: str
#     include_weekly_offs: bool
#     include_holidays: bool
#     basic_percentage: int
#     tds_calculation: str
#     tds_preference: str
#     rounding_type: str


# class PayrollSettingsUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     frequency: str | None = None
#     pay_period_start_day: int | None = None
#     starting_month: int | None = None
#     starting_year: int | None = None
#     pay_days_basis: str | None = None
#     include_weekly_offs: bool | None = None
#     include_holidays: bool | None = None
#     basic_percentage: int | None = None
#     tds_calculation: str | None = None
#     tds_preference: str | None = None
#     rounding_type: str | None = None


# class PaySlipSettingRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     show_date_of_joining: bool
#     show_department: bool
#     show_ytd_amounts: bool
#     show_address_info: bool
#     show_it_declaration: bool
#     show_aadhaar: bool
#     show_bank_information: bool
#     show_pan: bool
#     show_payment_method: bool
#     show_esi: bool
#     show_paid_days: bool
#     show_pf: bool
#     show_leave_balance: bool
#     show_pf_uan: bool
#     show_additional_income_tax: bool
#     show_tax_regime: bool
#     show_masked_numbers: bool
#     show_loss_of_pay_days: bool


# class PaySlipSettingUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     show_date_of_joining: bool | None = None
#     show_department: bool | None = None
#     show_ytd_amounts: bool | None = None
#     show_address_info: bool | None = None
#     show_it_declaration: bool | None = None
#     show_aadhaar: bool | None = None
#     show_bank_information: bool | None = None
#     show_pan: bool | None = None
#     show_payment_method: bool | None = None
#     show_esi: bool | None = None
#     show_paid_days: bool | None = None
#     show_pf: bool | None = None
#     show_leave_balance: bool | None = None
#     show_pf_uan: bool | None = None
#     show_additional_income_tax: bool | None = None
#     show_tax_regime: bool | None = None
#     show_masked_numbers: bool | None = None
#     show_loss_of_pay_days: bool | None = None


# class PayrollRunCreate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     batch_id: int = Field(validation_alias="batchId")
#     pay_period_start: date = Field(validation_alias="payPeriodStart")
#     pay_period_end: date = Field(validation_alias="payPeriodEnd")
#     payroll_type: str = Field(default="Monthly", validation_alias="payrollType")
#     notes: str | None = None


# class PayrollRunRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     batch_id: int | None = None
#     pay_period_start: date
#     pay_period_end: date
#     payroll_type: str
#     status: str
#     total_employees: int
#     total_gross: Decimal
#     total_deductions: Decimal
#     total_net: Decimal
#     total_tds: Decimal
#     total_pf: Decimal
#     total_esi: Decimal
#     started_by_id: int | None = None
#     started_at: datetime
#     completed_at: datetime | None = None
#     notes: str | None = None


# class PayslipRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     payroll_run_id: int
#     user_id: int
#     basic: Decimal
#     hra: Decimal
#     allowances: Decimal
#     gross: Decimal
#     actual_gross: Decimal
#     pf_employee: Decimal
#     pf_employer: Decimal
#     esi_employee: Decimal
#     esi_employer: Decimal
#     professional_tax: Decimal
#     income_tax: Decimal
#     surcharge: Decimal
#     cess: Decimal
#     lop_days: Decimal
#     lop_amount: Decimal
#     total_deductions: Decimal
#     net_amount: Decimal
#     created_at: datetime
#     user: dict | None = None


# class PayrollFormCreate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     form_type: str = Field(validation_alias="formType")
#     financial_year: str = Field(validation_alias="financialYear")
#     created_for_id: int = Field(validation_alias="createdForId")


# class PayrollFormRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     form_type: str
#     financial_year: str
#     created_by_id: int | None = None
#     created_for_id: int
#     created_on: date
#     file_url: str | None = None
#     status: str


# class SettlementCreate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     user_id: int = Field(validation_alias="userId")
#     pay_period_start: date | None = Field(default=None, validation_alias="payPeriodStart")
#     pay_period_end: date | None = Field(default=None, validation_alias="payPeriodEnd")
#     gross: Decimal = 0
#     income_tax: Decimal = Field(default=0, validation_alias="incomeTax")
#     surcharge: Decimal = 0
#     cess: Decimal = 0
#     net_amount: Decimal = Field(default=0, validation_alias="netAmount")
#     notes: str | None = None


# class SettlementRead(SettlementCreate):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     run_date: date
#     status: str
#     created_at: datetime





# from datetime import date, datetime
# from decimal import Decimal

# from pydantic import BaseModel, ConfigDict, Field


# # =====================================================================
# # Batches
# # =====================================================================
# class BatchMemberBase(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     user_id: int = Field(validation_alias="userId")
#     monthly_basic: Decimal = Field(default=0, validation_alias="monthlyBasic")
#     monthly_hra: Decimal = Field(default=0, validation_alias="monthlyHra")
#     monthly_allowances: Decimal = Field(default=0, validation_alias="monthlyAllowances")
#     joined_on: date | None = Field(default=None, validation_alias="joinedOn")


# class BatchCreate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     name: str = Field(min_length=2, max_length=150)
#     description: str | None = None
#     status: str = "Active"
#     members: list[BatchMemberBase] = []


# class BatchUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     name: str | None = None
#     description: str | None = None
#     status: str | None = None
#     members: list[BatchMemberBase] | None = None


# class BatchRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     name: str
#     description: str | None = None
#     status: str
#     created_by_id: int | None = Field(default=None, validation_alias="created_by_id")
#     last_payroll_run_at: datetime | None = Field(default=None, validation_alias="last_payroll_run_at")
#     created_at: datetime = Field(validation_alias="created_at")
#     member_count: int = 0
#     members: list[dict] = []


# # =====================================================================
# # Allowances
# # =====================================================================
# class AllowanceBase(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     display_name: str = Field(validation_alias="displayName")
#     allowance_code: str = Field(validation_alias="allowanceCode")
#     taxable: str = "Partially"
#     lop: str = "No"
#     pf: str = "No"
#     esi: str = "No"
#     pt: str = "No"
#     amount: str = "0"
#     is_active: bool = Field(default=True, validation_alias="isActive")


# class AllowanceCreate(AllowanceBase):
#     pass


# class AllowanceUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     display_name: str | None = None
#     allowance_code: str | None = None
#     taxable: str | None = None
#     lop: str | None = None
#     pf: str | None = None
#     esi: str | None = None
#     pt: str | None = None
#     amount: str | None = None
#     is_active: bool | None = None


# class AllowanceRead(AllowanceBase):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     created_at: datetime


# # =====================================================================
# # Deductions
# # =====================================================================
# class DeductionBase(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     display_name: str = Field(validation_alias="displayName")
#     deduction_code: str = Field(validation_alias="deductionCode")
#     dtype: str = Field(default="Percentage", validation_alias="dtype")
#     deduction_on: str = Field(default="Post Tax", validation_alias="deductionOn")
#     amount: str = "0"
#     is_active: bool = Field(default=True, validation_alias="isActive")


# class DeductionCreate(DeductionBase):
#     pass


# class DeductionUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     display_name: str | None = None
#     deduction_code: str | None = None
#     dtype: str | None = None
#     deduction_on: str | None = None
#     amount: str | None = None
#     is_active: bool | None = None


# class DeductionRead(DeductionBase):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     created_at: datetime


# # =====================================================================
# # Settings
# # =====================================================================
# class PayrollSettingsRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     frequency: str
#     pay_period_start_day: int
#     starting_month: int
#     starting_year: int
#     pay_days_basis: str
#     include_weekly_offs: bool
#     include_holidays: bool
#     basic_percentage: int
#     tds_calculation: str
#     tds_preference: str
#     rounding_type: str


# class PayrollSettingsUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     frequency: str | None = None
#     pay_period_start_day: int | None = None
#     starting_month: int | None = None
#     starting_year: int | None = None
#     pay_days_basis: str | None = None
#     include_weekly_offs: bool | None = None
#     include_holidays: bool | None = None
#     basic_percentage: int | None = None
#     tds_calculation: str | None = None
#     tds_preference: str | None = None
#     rounding_type: str | None = None


# class PaySlipSettingRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     show_date_of_joining: bool
#     show_department: bool
#     show_ytd_amounts: bool
#     show_address_info: bool
#     show_it_declaration: bool
#     show_aadhaar: bool
#     show_bank_information: bool
#     show_pan: bool
#     show_payment_method: bool
#     show_esi: bool
#     show_paid_days: bool
#     show_pf: bool
#     show_leave_balance: bool
#     show_pf_uan: bool
#     show_additional_income_tax: bool
#     show_tax_regime: bool
#     show_masked_numbers: bool
#     show_loss_of_pay_days: bool


# class PaySlipSettingUpdate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     show_date_of_joining: bool | None = None
#     show_department: bool | None = None
#     show_ytd_amounts: bool | None = None
#     show_address_info: bool | None = None
#     show_it_declaration: bool | None = None
#     show_aadhaar: bool | None = None
#     show_bank_information: bool | None = None
#     show_pan: bool | None = None
#     show_payment_method: bool | None = None
#     show_esi: bool | None = None
#     show_paid_days: bool | None = None
#     show_pf: bool | None = None
#     show_leave_balance: bool | None = None
#     show_pf_uan: bool | None = None
#     show_additional_income_tax: bool | None = None
#     show_tax_regime: bool | None = None
#     show_masked_numbers: bool | None = None
#     show_loss_of_pay_days: bool | None = None


# # =====================================================================
# # Payroll Runs
# # =====================================================================
# class PayrollRunCreate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     batch_id: int = Field(validation_alias="batchId")
#     pay_period_start: date = Field(validation_alias="payPeriodStart")
#     pay_period_end: date = Field(validation_alias="payPeriodEnd")
#     payroll_type: str = Field(default="Monthly", validation_alias="payrollType")
#     notes: str | None = None


# class PayrollRunRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     batch_id: int | None = None
#     pay_period_start: date
#     pay_period_end: date
#     payroll_type: str
#     status: str
#     total_employees: int
#     total_gross: Decimal
#     total_deductions: Decimal
#     total_net: Decimal
#     total_tds: Decimal
#     total_pf: Decimal
#     total_esi: Decimal
#     started_by_id: int | None = None
#     started_at: datetime
#     completed_at: datetime | None = None
#     notes: str | None = None


# # =====================================================================
# # Payslips
# # =====================================================================
# class PayslipUserInfo(BaseModel):
#     """Nested user info returned with each payslip."""
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)

#     id: int
#     name: str
#     email: str
#     profileImage: str | None = Field(default=None, validation_alias="profile_image")
#     designation: str | None = None


# class PayslipRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)

#     id: int
#     payroll_run_id: int
#     user_id: int
#     basic: Decimal
#     hra: Decimal
#     allowances: Decimal
#     gross: Decimal
#     actual_gross: Decimal
#     pf_employee: Decimal
#     pf_employer: Decimal
#     esi_employee: Decimal
#     esi_employer: Decimal
#     professional_tax: Decimal
#     income_tax: Decimal
#     surcharge: Decimal
#     cess: Decimal
#     lop_days: Decimal
#     lop_amount: Decimal
#     total_deductions: Decimal
#     net_amount: Decimal
#     created_at: datetime

#     # ← THIS is the fixed line. Was `dict | None` before; now it's a
#     # proper nested Pydantic model with from_attributes=True, which
#     # lets Pydantic read the `User` ORM object's attributes directly.
#     user: PayslipUserInfo | None = None


# # =====================================================================
# # Payroll Forms
# # =====================================================================
# class PayrollFormCreate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     form_type: str = Field(validation_alias="formType")
#     financial_year: str = Field(validation_alias="financialYear")
#     created_for_id: int = Field(validation_alias="createdForId")


# class PayrollFormRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     form_type: str
#     financial_year: str
#     created_by_id: int | None = None
#     created_for_id: int
#     created_on: date
#     file_url: str | None = None
#     status: str


# # =====================================================================
# # Settlements
# # =====================================================================
# class SettlementCreate(BaseModel):
#     model_config = ConfigDict(populate_by_name=True, extra="ignore")
#     user_id: int = Field(validation_alias="userId")
#     pay_period_start: date | None = Field(default=None, validation_alias="payPeriodStart")
#     pay_period_end: date | None = Field(default=None, validation_alias="payPeriodEnd")
#     gross: Decimal = 0
#     income_tax: Decimal = Field(default=0, validation_alias="incomeTax")
#     surcharge: Decimal = 0
#     cess: Decimal = 0
#     net_amount: Decimal = Field(default=0, validation_alias="netAmount")
#     notes: str | None = None


# class SettlementRead(SettlementCreate):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)
#     id: int
#     run_date: date
#     status: str
#     created_at: datetime
    
    
    

# # =====================================================================
# # Salary Structure (read-only projection from batch member / latest payslip)
# # =====================================================================
# class SalaryComponent(BaseModel):
#     component: str
#     monthly: float
#     yearly: float


# class SalaryTotals(BaseModel):
#     monthly: float = 0
#     yearly: float = 0


# class SalaryStructureRead(BaseModel):
#     model_config = ConfigDict(populate_by_name=True)

#     employeeId: str | None = None
#     employeeName: str | None = None
#     designation: str | None = None
#     effectiveDate: str | None = None  # ISO date
#     components: list[SalaryComponent] = []
#     totals: SalaryTotals = SalaryTotals()




# app/schemas/payroll.py
from __future__ import annotations
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def _numeric_or_zero(value):
    if value is None or (isinstance(value, str) and not value.strip()):
        return 0.0
    try:
        float(value)
    except (TypeError, ValueError):
        return 0.0
    return value


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# Settings
class PayrollSettingsRead(ORM):
    id: int
    frequency: str
    pay_period_start_day: int
    pay_period_end_day: int
    pay_days_basis: str
    include_weekly_offs: bool
    include_holidays: bool
    currency: str
    pf_enabled: bool
    pf_employee_rate: float
    pf_employer_rate: float
    pf_wage_ceiling: float
    pf_on_actual_basic: bool
    esi_enabled: bool
    esi_employee_rate: float
    esi_employer_rate: float
    esi_wage_ceiling: float
    pt_enabled: bool
    pt_state: Optional[str] = None
    pt_slabs_json: Optional[str] = None
    tds_enabled: bool
    tds_regime: str
    tds_calculation: str
    basic_percentage: int
    lop_enabled: bool
    rounding_type: str


class PayrollSettingsUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")
    frequency: Optional[str] = None
    pay_period_start_day: Optional[int] = None
    pay_period_end_day: Optional[int] = None
    pay_days_basis: Optional[str] = None
    include_weekly_offs: Optional[bool] = None
    include_holidays: Optional[bool] = None
    currency: Optional[str] = None
    pf_enabled: Optional[bool] = None
    pf_employee_rate: Optional[float] = Field(default=None, ge=0, le=100, allow_inf_nan=False)
    pf_employer_rate: Optional[float] = Field(default=None, ge=0, le=100, allow_inf_nan=False)
    pf_wage_ceiling: Optional[float] = Field(default=None, ge=0, le=9999999999.99, allow_inf_nan=False)
    pf_on_actual_basic: Optional[bool] = None
    esi_enabled: Optional[bool] = None
    esi_employee_rate: Optional[float] = None
    esi_employer_rate: Optional[float] = None
    esi_wage_ceiling: Optional[float] = None
    pt_enabled: Optional[bool] = None
    pt_state: Optional[str] = None
    pt_slabs_json: Optional[str] = None
    tds_enabled: Optional[bool] = None
    tds_regime: Optional[str] = None
    tds_calculation: Optional[str] = None
    basic_percentage: Optional[int] = None
    lop_enabled: Optional[bool] = None
    rounding_type: Optional[str] = None

    @field_validator("pf_enabled", "pf_employee_rate", "pf_employer_rate", "pf_wage_ceiling", "pf_on_actual_basic")
    @classmethod
    def _pf_fields_not_null(cls, value):
        if value is None:
            raise ValueError("PF settings cannot be null")
        return value


class PFAllocationPreviewIn(BaseModel):
    period_start: date
    period_end: date
    rule_effective_from: date
    rule_effective_to: date
    pf_wages: Decimal = Field(ge=0, le=9999999999.99, allow_inf_nan=False)
    eps_wages: Decimal = Field(ge=0, le=9999999999.99, allow_inf_nan=False)
    employee_rate: Decimal = Field(ge=0, le=100, allow_inf_nan=False)
    employer_rate: Decimal = Field(ge=0, le=100, allow_inf_nan=False)
    eps_rate: Decimal = Field(ge=0, le=100, allow_inf_nan=False)
    eps_applicable: bool

    @model_validator(mode="after")
    def validate_period_and_wages(self):
        if self.period_end < self.period_start:
            raise ValueError("Period end must not precede period start")
        if self.rule_effective_to < self.rule_effective_from:
            raise ValueError("Rule end must not precede rule start")
        if not (self.rule_effective_from <= self.period_start <= self.period_end <= self.rule_effective_to):
            raise ValueError("One rule must cover the entire period; split the calculation at rule changes")
        if self.eps_wages > self.pf_wages:
            raise ValueError("EPS wages cannot exceed PF wages")
        if not self.eps_applicable and self.eps_wages != 0:
            raise ValueError("EPS wages must be zero when EPS is not applicable")
        return self


class PFAllocationPreviewRead(BaseModel):
    employee_pf: Decimal
    employer_total: Decimal
    employer_epf: Decimal
    employer_eps: Decimal


class PFStatutoryRuleCreate(BaseModel):
    effective_from: date
    effective_to: date
    employee_rate: Decimal = Field(ge=0, le=100, decimal_places=2, allow_inf_nan=False)
    employer_rate: Decimal = Field(ge=0, le=100, decimal_places=2, allow_inf_nan=False)
    eps_rate: Decimal = Field(ge=0, le=100, decimal_places=2, allow_inf_nan=False)
    pf_wage_ceiling: Decimal = Field(ge=0, le=9999999999.99, decimal_places=2, allow_inf_nan=False)
    eps_wage_ceiling: Decimal = Field(ge=0, le=9999999999.99, decimal_places=2, allow_inf_nan=False)
    pf_on_actual_basic: bool

    @model_validator(mode="after")
    def validate_rule(self):
        if self.effective_to < self.effective_from:
            raise ValueError("Rule end must not precede rule start")
        if self.eps_rate > self.employer_rate:
            raise ValueError("EPS rate cannot exceed the employer rate")
        return self


class PFStatutoryRuleRead(PFStatutoryRuleCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_by_id: Optional[int] = None
    created_at: datetime


class PFMembershipCreate(BaseModel):
    user_id: int = Field(gt=0)
    effective_from: date
    effective_to: date
    pf_applicable: bool
    eps_applicable: bool

    @model_validator(mode="after")
    def validate_membership(self):
        if self.effective_to < self.effective_from:
            raise ValueError("Membership end must not precede membership start")
        if self.eps_applicable and not self.pf_applicable:
            raise ValueError("EPS cannot apply when PF does not apply")
        return self


class PFMembershipRead(PFMembershipCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_by_id: Optional[int] = None
    created_at: datetime


class PFRunAllocationRead(ORM):
    user_id: int
    rule_id: int
    membership_id: int
    uan: Optional[str] = None
    pf_wages: Decimal
    eps_wages: Decimal
    employee_pf: Decimal
    employer_epf: Decimal
    employer_eps: Decimal


class PFSavedRulePreviewIn(BaseModel):
    period_start: date
    period_end: date
    pf_wages: Decimal = Field(ge=0, le=9999999999.99, allow_inf_nan=False)
    eps_wages: Decimal = Field(ge=0, le=9999999999.99, allow_inf_nan=False)
    eps_applicable: bool

    @model_validator(mode="after")
    def validate_preview(self):
        if self.period_end < self.period_start:
            raise ValueError("Period end must not precede period start")
        if self.eps_wages > self.pf_wages:
            raise ValueError("EPS wages cannot exceed PF wages")
        if not self.eps_applicable and self.eps_wages != 0:
            raise ValueError("EPS wages must be zero when EPS is not applicable")
        return self


class EPFOPaymentCreate(BaseModel):
    wage_month: date
    challan_reference: str = Field(min_length=1, max_length=120)
    filing_reference: Optional[str] = Field(default=None, max_length=120)
    amount: Decimal = Field(gt=0, le=999999999999.99, decimal_places=2, allow_inf_nan=False)
    paid_on: date

    @field_validator("challan_reference", "filing_reference")
    @classmethod
    def validate_reference(cls, value):
        if value is None:
            return None
        value = value.strip().upper()
        if not value or not value.isascii() or not all(c.isalnum() or c in "-/" for c in value):
            raise ValueError("Reference must contain only letters, numbers, hyphens or slashes")
        return value

    @model_validator(mode="after")
    def validate_dates(self):
        if self.wage_month.day != 1:
            raise ValueError("Wage month must be the first day of the month")
        if self.paid_on > date.today():
            raise ValueError("Payment date cannot be in the future")
        return self


class EPFOPaymentVoid(BaseModel):
    reason: str = Field(min_length=5, max_length=500)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value):
        value = value.strip()
        if len(value) < 5:
            raise ValueError("Void reason must have at least five characters")
        return value


class EPFOPaymentRead(EPFOPaymentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_by_id: Optional[int] = None
    created_at: datetime
    voided_by_id: Optional[int] = None
    voided_at: Optional[datetime] = None
    void_reason: Optional[str] = None


class PaySlipSettingRead(ORM):
    id: int
    show_date_of_joining: bool
    show_department: bool
    show_ytd_amounts: bool
    show_address_info: bool
    show_it_declaration: bool
    show_aadhaar: bool
    show_bank_information: bool
    show_pan: bool
    show_payment_method: bool
    show_esi: bool
    show_paid_days: bool
    show_pf: bool
    show_leave_balance: bool
    show_pf_uan: bool
    show_additional_income_tax: bool
    show_tax_regime: bool
    show_masked_numbers: bool
    show_loss_of_pay_days: bool


class PaySlipSettingUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")
    show_date_of_joining: Optional[bool] = None
    show_department: Optional[bool] = None
    show_ytd_amounts: Optional[bool] = None
    show_address_info: Optional[bool] = None
    show_it_declaration: Optional[bool] = None
    show_aadhaar: Optional[bool] = None
    show_bank_information: Optional[bool] = None
    show_pan: Optional[bool] = None
    show_payment_method: Optional[bool] = None
    show_esi: Optional[bool] = None
    show_paid_days: Optional[bool] = None
    show_pf: Optional[bool] = None
    show_leave_balance: Optional[bool] = None
    show_pf_uan: Optional[bool] = None
    show_additional_income_tax: Optional[bool] = None
    show_tax_regime: Optional[bool] = None
    show_masked_numbers: Optional[bool] = None
    show_loss_of_pay_days: Optional[bool] = None


# Components
class ComponentCreate(BaseModel):
    code: str
    name: str
    kind: str = Field(pattern="^(earning|deduction)$")
    category: Optional[str] = None
    calc_type: str = "fixed"
    value: float = 0
    taxable: bool = True
    part_of_pf: bool = False
    part_of_esi: bool = False
    part_of_pt: bool = True
    part_of_lop: bool = False
    is_statutory: bool = False
    display_order: int = 0


class ComponentUpdate(ComponentCreate):
    code: Optional[str] = None
    name: Optional[str] = None
    kind: Optional[str] = Field(default=None, pattern="^(earning|deduction)$")
    is_active: Optional[bool] = None


class ComponentRead(ORM):
    id: int
    code: str
    name: str
    kind: str
    category: Optional[str] = None
    calc_type: str
    value: float
    taxable: bool
    part_of_pf: bool
    part_of_esi: bool
    part_of_pt: bool
    part_of_lop: bool
    is_statutory: bool
    display_order: int
    is_active: bool


# Batches
class BatchMemberIn(BaseModel):
    user_id: int
    monthly_basic: float = 0
    monthly_hra: float = 0
    monthly_allowances: float = 0
    joined_on: Optional[date] = None


class BatchCreate(BaseModel):
    name: str
    description: Optional[str] = None
    status: str = "Active"
    members: list[BatchMemberIn] = []


class BatchUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    members: Optional[list[BatchMemberIn]] = None


class BatchMemberRead(ORM):
    id: int
    user_id: int
    monthly_basic: float
    monthly_hra: float
    monthly_allowances: float
    joined_on: Optional[date] = None
    name: Optional[str] = None
    email: Optional[str] = None


class BatchRead(ORM):
    id: int
    name: str
    description: Optional[str] = None
    status: str
    member_count: int = 0
    created_at: datetime
    last_payroll_run_at: Optional[datetime] = None
    members: list[BatchMemberRead] = []


# Runs
class RunPreviewIn(BaseModel):
    batch_id: int
    pay_period_start: date
    pay_period_end: date
    payroll_type: str = "Monthly"
    use_effective_pf_rules: bool = False


class RunCreateIn(RunPreviewIn):
    notes: Optional[str] = None
    preview_fingerprint: Optional[str] = Field(default=None, pattern=r"^[0-9a-f]{64}$")

    @model_validator(mode="after")
    def require_effective_pf_preview(self):
        if self.use_effective_pf_rules and not self.preview_fingerprint:
            raise ValueError("Preview the effective PF calculation before creating the run")
        return self


class PayslipEmployeeRead(ORM):
    name: str
    employee_id: Optional[str] = None
    designation: Optional[str] = None
    department: Optional[str] = None
    pan_number: Optional[str] = None
    uan: Optional[str] = None
    pf_account_number: Optional[str] = None


class PFAccountUpsert(BaseModel):
    uan: Optional[str] = None
    pf_account_number: Optional[str] = None
    opening_balance: float = Field(default=0, ge=0, allow_inf_nan=False)
    opening_balance_as_of: Optional[date] = None

    @field_validator("uan")
    @classmethod
    def _uan(cls, v):
        v = (v or "").strip()
        if not v:
            return None
        if not (v.isascii() and v.isdigit() and len(v) == 12):
            raise ValueError("UAN must be exactly 12 digits")
        return v

    @field_validator("pf_account_number")
    @classmethod
    def _pf_no(cls, v):
        v = (v or "").strip()
        if len(v) > 40:
            raise ValueError("PF account number is too long")
        return v or None

    @model_validator(mode="after")
    def _opening_balance_date(self):
        if self.opening_balance > 0 and not self.opening_balance_as_of:
            raise ValueError("An as-of date is required for a nonzero opening balance")
        if self.opening_balance_as_of and self.opening_balance_as_of > date.today():
            raise ValueError("Opening balance date cannot be in the future")
        return self


class PFAccountRead(BaseModel):
    user_id: int
    name: str
    employee_id: Optional[str] = None
    uan: Optional[str] = None
    pf_account_number: Optional[str] = None
    opening_balance: float = 0
    opening_balance_as_of: Optional[date] = None
    employee_contribution: float = 0
    employer_contribution: float = 0
    total_balance: Optional[float] = None
    balance_warning: Optional[str] = None


class PayslipRead(ORM):
    id: int
    payroll_run_id: int
    user_id: int
    user: Optional[PayslipEmployeeRead] = None
    basic: float
    hra: float
    allowances: float
    bonus: float
    arrears: float
    actual_gross: float
    gross: float
    pf_employee: float
    pf_employer: float
    esi_employee: float
    esi_employer: float
    professional_tax: float
    income_tax: float
    loan_repayment: float
    other_deductions: float
    lop_days: float
    lop_amount: float
    paid_days: float
    total_working_days: float
    total_deductions: float
    net_amount: float
    status: str
    earnings_json: Optional[str] = None
    deductions_json: Optional[str] = None
    created_at: datetime

    @field_validator(
        "basic", "hra", "allowances", "bonus", "arrears", "actual_gross",
        "gross", "pf_employee", "pf_employer", "esi_employee", "esi_employer",
        "professional_tax", "income_tax", "loan_repayment", "other_deductions",
        "lop_days", "lop_amount", "paid_days", "total_working_days",
        "total_deductions", "net_amount",
        mode="before",
    )
    @classmethod
    def normalize_payslip_numbers(cls, value):
        return _numeric_or_zero(value)


class RunRead(ORM):
    id: int
    batch_id: Optional[int]
    pay_period_start: date
    pay_period_end: date
    payroll_type: str
    status: str
    total_employees: int
    total_gross: float
    total_deductions: float
    total_net: float
    total_tds: float
    total_pf: float
    total_esi: float
    total_pt: float
    started_at: datetime
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None

    @field_validator(
        "total_employees", "total_gross", "total_deductions", "total_net",
        "total_tds", "total_pf", "total_esi", "total_pt",
        mode="before",
    )
    @classmethod
    def normalize_run_numbers(cls, value):
        return _numeric_or_zero(value)


# Employee salary
class EmployeeSalaryUpsert(BaseModel):
    user_id: int
    effective_from: date
    ctc: float = 0
    monthly_gross: float = 0
    basic: float = 0
    hra: float = 0
    components: list[dict[str, Any]] = []


class EmployeeSalaryRead(ORM):
    id: int
    user_id: int
    effective_from: date
    ctc: float
    monthly_gross: float
    basic: float
    hra: float
    is_current: bool
    name: Optional[str] = None
    employee_id: Optional[str] = None
    designation: Optional[str] = None
    components: list[dict[str, Any]] = []


# Adjustments
class AdjustmentCreate(BaseModel):
    user_id: int
    kind: str = Field(pattern="^(bonus|arrear|deduction|reimbursement)$")
    amount: float
    note: Optional[str] = None
    effective_date: Optional[date] = None


class AdjustmentRead(ORM):
    id: int
    user_id: int
    kind: str
    amount: float
    note: Optional[str] = None
    effective_date: date
    status: str
    name: Optional[str] = None
