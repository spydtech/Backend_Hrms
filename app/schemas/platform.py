# # from datetime import date, datetime
# # from pydantic import BaseModel, ConfigDict, EmailStr, Field
# # from app.models.billing import BillingInterval, InvoiceStatus, PaymentMethod, PaymentStatus, SubscriptionStatus

# # class CompanyCreate(BaseModel):
# #     name: str = Field(min_length=2, max_length=150)
# #     slug: str = Field(min_length=2, max_length=64, pattern=r"^[a-z0-9-]+$")
# #     domain: str | None = None
# #     legal_name: str | None = None
# #     logo_url: str | None = None
# #     primary_color: str | None = "#3186ff"
# #     primary_soft_color: str | None = "#dcf1ff"
# #     primary_hover_color: str | None = "#1f6fe0"
# #     timezone: str = "Asia/Kolkata"
# #     currency: str = "INR"
# #     country: str = "IN"
# #     billing_email: EmailStr | None = None
# #     billing_phone: str | None = None
# #     plan_id: int | None = None
# #     owner_name: str | None = None
# #     owner_email: EmailStr | None = None
# #     owner_password: str | None = Field(default=None, min_length=6, max_length=128)

# # class CompanyUpdate(BaseModel):
# #     name: str | None = Field(default=None, min_length=2, max_length=150)
# #     legal_name: str | None = None
# #     domain: str | None = None
# #     logo_url: str | None = None
# #     primary_color: str | None = None
# #     primary_soft_color: str | None = None
# #     primary_hover_color: str | None = None
# #     timezone: str | None = None
# #     currency: str | None = None
# #     country: str | None = None
# #     billing_email: EmailStr | None = None
# #     billing_phone: str | None = None
# #     is_active: bool | None = None

# # class CompanyRead(BaseModel):
# #     model_config = ConfigDict(from_attributes=True)
# #     id: int
# #     name: str
# #     slug: str
# #     domain: str | None
# #     legal_name: str | None
# #     logo_url: str | None
# #     primary_color: str
# #     primary_soft_color: str
# #     primary_hover_color: str
# #     timezone: str
# #     currency: str
# #     country: str
# #     billing_email: str | None
# #     billing_phone: str | None
# #     is_active: bool
# #     created_at: datetime

# # class PlanCreate(BaseModel):
# #     name: str
# #     code: str
# #     description: str | None = None
# #     price: float = 0
# #     currency: str = "INR"
# #     interval: BillingInterval = BillingInterval.monthly
# #     max_employees: int = 10
# #     max_admins: int = 2
# #     features: dict = Field(default_factory=dict)
# #     trial_days: int = 14

# # class PlanUpdate(BaseModel):
# #     name: str | None = None
# #     description: str | None = None
# #     price: float | None = None
# #     currency: str | None = None
# #     interval: BillingInterval | None = None
# #     max_employees: int | None = None
# #     max_admins: int | None = None
# #     features: dict | None = None
# #     trial_days: int | None = None
# #     is_active: bool | None = None

# # class PlanRead(BaseModel):
# #     model_config = ConfigDict(from_attributes=True)
# #     id: int
# #     name: str
# #     code: str
# #     description: str | None
# #     price: float
# #     currency: str
# #     interval: BillingInterval
# #     max_employees: int
# #     max_admins: int
# #     features: dict
# #     trial_days: int
# #     is_active: bool
# #     created_at: datetime

# # class SubscriptionAssign(BaseModel):
# #     plan_id: int
# #     trial: bool = True
# #     trial_days: int | None = None
# #     current_period_start: date | None = None
# #     current_period_end: date | None = None

# # class SubscriptionUpdate(BaseModel):
# #     plan_id: int | None = None
# #     status: SubscriptionStatus | None = None
# #     cancel_at_period_end: bool | None = None
# #     current_period_end: date | None = None

# # class SubscriptionRead(BaseModel):
# #     model_config = ConfigDict(from_attributes=True)
# #     id: int
# #     company_id: int
# #     plan_id: int
# #     status: SubscriptionStatus
# #     started_at: datetime
# #     trial_ends_at: date | None
# #     current_period_start: date
# #     current_period_end: date
# #     cancel_at_period_end: bool
# #     plan: PlanRead

# # class InvoiceRead(BaseModel):
# #     model_config = ConfigDict(from_attributes=True)
# #     id: int
# #     number: str
# #     company_id: int
# #     subscription_id: int | None
# #     status: InvoiceStatus
# #     currency: str
# #     subtotal: float
# #     tax: float
# #     total: float
# #     amount_paid: float
# #     line_items: list[dict]
# #     notes: str | None
# #     issued_at: datetime
# #     due_at: date | None
# #     paid_at: datetime | None

# # class PaymentCreate(BaseModel):
# #     invoice_id: int
# #     amount: float
# #     method: PaymentMethod = PaymentMethod.manual
# #     reference: str | None = None
# #     notes: str | None = None

# # class PaymentRead(BaseModel):
# #     model_config = ConfigDict(from_attributes=True)
# #     id: int
# #     invoice_id: int
# #     company_id: int
# #     amount: float
# #     currency: str
# #     method: PaymentMethod
# #     status: PaymentStatus
# #     reference: str | None
# #     notes: str | None
# #     created_at: datetime

# # class PlatformStats(BaseModel):
# #     total_companies: int
# #     active_companies: int
# #     trialing: int
# #     past_due: int
# #     mrr: float
# #     arr: float
# #     total_invoiced: float
# #     total_paid: float
# #     outstanding: float



# from datetime import date, datetime
# from pydantic import BaseModel, ConfigDict, EmailStr, Field
# from app.models.billing import BillingInterval, InvoiceStatus, PaymentMethod, PaymentStatus, SubscriptionStatus

# class CompanyCreate(BaseModel):
#     name: str = Field(min_length=2, max_length=150)
#     slug: str = Field(min_length=2, max_length=64, pattern=r"^[a-z0-9-]+$")
#     domain: str | None = None
#     legal_name: str | None = None
#     logo_url: str | None = None
#     primary_color: str | None = "#3186ff"
#     primary_soft_color: str | None = "#dcf1ff"
#     primary_hover_color: str | None = "#1f6fe0"
#     timezone: str = "Asia/Kolkata"
#     currency: str = "INR"
#     country: str = "IN"
#     billing_email: EmailStr | None = None
#     billing_phone: str | None = None
#     plan_id: int | None = None
    
#     # Company Admin (Admin Role)
#     owner_name: str | None = None
#     owner_email: EmailStr | None = None
#     owner_password: str | None = Field(default=None, min_length=6, max_length=128)
    
#     # HR Admin (HR Role)
#     hr_name: str | None = None
#     hr_email: EmailStr | None = None
#     hr_password: str | None = Field(default=None, min_length=6, max_length=128)

# class CompanyUpdate(BaseModel):
#     name: str | None = Field(default=None, min_length=2, max_length=150)
#     legal_name: str | None = None
#     domain: str | None = None
#     logo_url: str | None = None
#     primary_color: str | None = None
#     primary_soft_color: str | None = None
#     primary_hover_color: str | None = None
#     timezone: str | None = None
#     currency: str | None = None
#     country: str | None = None
#     billing_email: EmailStr | None = None
#     billing_phone: str | None = None
#     is_active: bool | None = None

# class CompanyRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id: int
#     name: str
#     slug: str
#     domain: str | None
#     legal_name: str | None
#     logo_url: str | None
#     primary_color: str
#     primary_soft_color: str
#     primary_hover_color: str
#     timezone: str
#     currency: str
#     country: str
#     billing_email: str | None
#     billing_phone: str | None
#     is_active: bool
#     created_at: datetime

# class PlanCreate(BaseModel):
#     name: str
#     code: str
#     description: str | None = None
#     price: float = 0
#     currency: str = "INR"
#     interval: BillingInterval = BillingInterval.monthly
#     max_employees: int = 10
#     max_admins: int = 2
#     features: dict = Field(default_factory=dict)
#     trial_days: int = 14

# class PlanUpdate(BaseModel):
#     name: str | None = None
#     description: str | None = None
#     price: float | None = None
#     currency: str | None = None
#     interval: BillingInterval | None = None
#     max_employees: int | None = None
#     max_admins: int | None = None
#     features: dict | None = None
#     trial_days: int | None = None
#     is_active: bool | None = None

# class PlanRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id: int
#     name: str
#     code: str
#     description: str | None
#     price: float
#     currency: str
#     interval: BillingInterval
#     max_employees: int
#     max_admins: int
#     features: dict
#     trial_days: int
#     is_active: bool
#     created_at: datetime

# class SubscriptionAssign(BaseModel):
#     plan_id: int
#     trial: bool = True
#     trial_days: int | None = None
#     current_period_start: date | None = None
#     current_period_end: date | None = None

# class SubscriptionUpdate(BaseModel):
#     plan_id: int | None = None
#     status: SubscriptionStatus | None = None
#     cancel_at_period_end: bool | None = None
#     current_period_end: date | None = None

# class SubscriptionRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id: int
#     company_id: int
#     plan_id: int
#     status: SubscriptionStatus
#     started_at: datetime
#     trial_ends_at: date | None
#     current_period_start: date
#     current_period_end: date
#     cancel_at_period_end: bool
#     plan: PlanRead

# class InvoiceRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id: int
#     number: str
#     company_id: int
#     subscription_id: int | None
#     status: InvoiceStatus
#     currency: str
#     subtotal: float
#     tax: float
#     total: float
#     amount_paid: float
#     line_items: list[dict]
#     notes: str | None
#     issued_at: datetime
#     due_at: date | None
#     paid_at: datetime | None

# class PaymentCreate(BaseModel):
#     invoice_id: int
#     amount: float
#     method: PaymentMethod = PaymentMethod.manual
#     reference: str | None = None
#     notes: str | None = None

# class PaymentRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id: int
#     invoice_id: int
#     company_id: int
#     amount: float
#     currency: str
#     method: PaymentMethod
#     status: PaymentStatus
#     reference: str | None
#     notes: str | None
#     created_at: datetime

# class PlatformStats(BaseModel):
#     total_companies: int
#     active_companies: int
#     trialing: int
#     past_due: int
#     mrr: float
#     arr: float
#     total_invoiced: float
#     total_paid: float
#     outstanding: float









# # app/schemas/platform.py
# from datetime import datetime
# from decimal import Decimal
# from pydantic import BaseModel, EmailStr, Field, ConfigDict


# class AssignSubscriptionRequest(BaseModel):
#     plan_id: int
#     trial: bool = False


# class UpdateSubscriptionRequest(BaseModel):
#     plan_id: int | None = None
#     cancel_at_period_end: bool | None = None


# class RecordPaymentRequest(BaseModel):
#     invoice_id: int | None = None
#     company_id: int | None = None
#     amount: float = Field(..., gt=0)
#     method: str = "manual"
#     reference: str | None = None
#     metadata: dict | None = None


# class CreateCompanyRequest(BaseModel):
#     name: str
#     slug: str
#     domain: str | None = None
#     billing_email: EmailStr | None = None
#     billing_phone: str | None = None
#     timezone: str = "Asia/Kolkata"
#     currency: str = "INR"
#     plan_id: int | None = None
#     owner_name: str | None = None
#     owner_email: EmailStr | None = None
#     owner_password: str | None = None
#     hr_name: str | None = None
#     hr_email: EmailStr | None = None
#     hr_password: str | None = None


# class UpdateCompanyRequest(BaseModel):
#     name: str | None = None
#     legal_name: str | None = None
#     domain: str | None = None
#     billing_email: EmailStr | None = None
#     billing_phone: str | None = None
#     timezone: str | None = None
#     currency: str | None = None
#     is_active: bool | None = None


# # ─────────────────────────────────────────────────────────────
# # Response schemas
# # ─────────────────────────────────────────────────────────────

# class CompanyOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     name: str
#     legal_name: str | None = None
#     slug: str
#     domain: str | None = None
#     timezone: str
#     currency: str
#     is_active: bool
#     billing_email: str | None = None
#     billing_phone: str | None = None
#     created_at: datetime | None = None
#     updated_at: datetime | None = None


# class PlanOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     name: str
#     code: str
#     price: Decimal
#     currency: str
#     interval: str
#     trial_days: int
#     max_employees: int
#     max_admins: int
#     features: dict | None = None
#     description: str | None = None
#     is_active: bool


# class CompanySubscriptionOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     company_id: int
#     plan_id: int
#     status: str
#     current_period_start: datetime | None = None
#     current_period_end: datetime | None = None
#     trial_ends_at: datetime | None = None
#     cancel_at_period_end: bool
#     created_at: datetime | None = None
#     plan: PlanOut | None = None


# class CompanyWithSubscriptionOut(CompanyOut):
#     subscription: CompanySubscriptionOut | None = None


# class CompanyListOut(BaseModel):
#     items: list[CompanyWithSubscriptionOut]
#     page: int
#     size: int
#     total: int = 0




# # app/schemas/platform.py
# from __future__ import annotations

# from datetime import datetime
# from decimal import Decimal

# from pydantic import BaseModel, ConfigDict, Field


# # ─────────────────────────────────────────────────────────────
# # Requests
# # ─────────────────────────────────────────────────────────────
# class CreateCompanyRequest(BaseModel):
#     name: str
#     slug: str
#     domain: str | None = None
#     billing_email: str | None = None
#     billing_phone: str | None = None
#     timezone: str = "Asia/Kolkata"
#     currency: str = "INR"

#     # Owner (Admin user) — created alongside the company
#     owner_name: str | None = None
#     owner_email: str | None = None
#     owner_password: str | None = None

#     # HR user (optional)
#     hr_name: str | None = None
#     hr_email: str | None = None
#     hr_password: str | None = None

#     # Plan & services
#     plan_id: int | None = None
#     selected_services: list[str] = Field(default_factory=list)


# class UpdateCompanyRequest(BaseModel):
#     name: str | None = None
#     domain: str | None = None
#     billing_email: str | None = None
#     billing_phone: str | None = None
#     timezone: str | None = None
#     currency: str | None = None
#     is_active: bool | None = None


# class AssignSubscriptionRequest(BaseModel):
#     plan_id: int
#     trial: bool = True
#     selected_services: list[str] = Field(default_factory=list)


# class UpdateSubscriptionRequest(BaseModel):
#     cancel_at_period_end: bool = False


# class RecordPaymentRequest(BaseModel):
#     company_id: int
#     invoice_id: int | None = None
#     amount: float
#     method: str = "manual"
#     reference: str | None = None
#     metadata: dict | None = None


# # ─────────────────────────────────────────────────────────────
# # Response models
# # ─────────────────────────────────────────────────────────────
# class SubscriptionPlanOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     name: str
#     code: str
#     description: str | None = None
#     price: Decimal
#     currency: str
#     interval: str
#     per_user_pricing: bool = False
#     included_employees: int = 0
#     per_employee_price: Decimal = Decimal("0")
#     max_employees: int
#     max_admins: int
#     trial_days: int
#     service_prices: dict = Field(default_factory=dict)
#     features: dict = Field(default_factory=dict)
#     is_active: bool


# class CompanySubscriptionOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     company_id: int
#     plan_id: int
#     status: str
#     current_period_start: datetime
#     current_period_end: datetime
#     trial_ends_at: datetime | None = None
#     billed_seats: int = 0
#     selected_services: list[str] = Field(default_factory=list)
#     cancel_at_period_end: bool = False
#     plan: SubscriptionPlanOut | None = None


# class CompanyOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     name: str
#     slug: str
#     domain: str | None = None
#     billing_email: str | None = None
#     billing_phone: str | None = None
#     timezone: str | None = None
#     currency: str | None = None
#     is_active: bool
#     created_at: datetime | None = None


# class CompanyWithSubscriptionOut(CompanyOut):
#     """Company with its current subscription embedded."""
#     subscription: CompanySubscriptionOut | None = None


# class CompanyListOut(BaseModel):
#     items: list[CompanyOut]
#     page: int
#     size: int
#     total: int






# # app/schemas/platform.py
# from __future__ import annotations

# from datetime import datetime
# from decimal import Decimal

# from pydantic import BaseModel, ConfigDict, Field


# # ─────────────────────────────────────────────────────────────
# # Requests
# # ─────────────────────────────────────────────────────────────
# class CreateCompanyRequest(BaseModel):
#     name: str
#     slug: str
#     domain: str | None = None
#     billing_email: str | None = None
#     billing_phone: str | None = None
#     timezone: str = "Asia/Kolkata"
#     currency: str = "INR"

#     # Owner (Company Admin) — always created
#     owner_name: str
#     owner_email: str
#     owner_password: str | None = None  # auto-generated if None

#     # HR (optional)
#     hr_name: str | None = None
#     hr_email: str | None = None
#     hr_password: str | None = None

#     # Plan (required — no trial)
#     plan_id: int
#     employee_count: int = Field(default=1, ge=1)
#     selected_services: list[str] = Field(default_factory=list)


# class UpdateCompanyRequest(BaseModel):
#     name: str | None = None
#     domain: str | None = None
#     billing_email: str | None = None
#     billing_phone: str | None = None
#     timezone: str | None = None
#     currency: str | None = None
#     is_active: bool | None = None


# class AssignSubscriptionRequest(BaseModel):
#     """Kept for backward-compat but trial is removed — always paid via invoice."""
#     plan_id: int
#     trial: bool = False  # deprecated — ignored
#     employee_count: int = Field(default=1, ge=1)
#     selected_services: list[str] = Field(default_factory=list)


# class UpdateSubscriptionRequest(BaseModel):
#     cancel_at_period_end: bool = False


# class RecordPaymentRequest(BaseModel):
#     company_id: int
#     invoice_id: int | None = None
#     amount: float
#     method: str = "manual"
#     reference: str | None = None
#     metadata: dict | None = None


# class PreviewBillingRequest(BaseModel):
#     plan_id: int
#     employee_count: int = Field(default=1, ge=1)
#     selected_services: list[str] = Field(default_factory=list)


# class GenerateInvoiceRequest(BaseModel):
#     selected_services: list[str] = Field(default_factory=list)
#     employee_count: int | None = None


# # ─────────────────────────────────────────────────────────────
# # Response models
# # ─────────────────────────────────────────────────────────────
# class SubscriptionPlanOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     name: str
#     code: str
#     description: str | None = None
#     price: Decimal
#     currency: str
#     interval: str
#     per_user_pricing: bool = False
#     included_employees: int = 0
#     per_employee_price: Decimal = Decimal("0")
#     max_employees: int
#     max_admins: int
#     service_prices: dict = Field(default_factory=dict)
#     features: dict = Field(default_factory=dict)
#     is_active: bool


# class CompanySubscriptionOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     company_id: int
#     plan_id: int
#     status: str
#     current_period_start: datetime
#     current_period_end: datetime
#     billed_seats: int = 0
#     selected_services: list[str] = Field(default_factory=list)
#     cancel_at_period_end: bool = False
#     plan: SubscriptionPlanOut | None = None


# class CompanyOwnerUserOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     email: str
#     name: str | None = None
#     role: str
#     is_active: bool
#     employee_id: str | None = None
#     phone: str | None = None


# class CompanyOut(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     name: str
#     slug: str
#     domain: str | None = None
#     legal_name: str | None = None
#     billing_email: str | None = None
#     billing_phone: str | None = None
#     timezone: str | None = None
#     currency: str | None = None
#     is_active: bool
#     created_at: datetime | None = None


# class CompanyWithSubscriptionOut(CompanyOut):
#     subscription: CompanySubscriptionOut | None = None
#     owner: CompanyOwnerUserOut | None = None


# class CompanyListOut(BaseModel):
#     items: list[CompanyOut]
#     page: int
#     size: int
#     total: int


# class CompanyOwnerResponse(BaseModel):
#     company: CompanyWithSubscriptionOut
#     owner: CompanyOwnerUserOut | None = None


# class BillingQuoteOut(BaseModel):
#     plan_id: int
#     plan_name: str
#     employee_count: int
#     included_employees: int
#     extra_employees: int
#     base_price: float
#     per_employee_price: float
#     extra_employee_cost: float
#     selected_services: list[str]
#     service_cost: float
#     subtotal: float
#     tax: float
#     total: float
#     currency: str
#     line_items: list[dict] = Field(default_factory=list)






# app/schemas/platform.py
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# ── read models ─────────────────────────────────────────────
class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    is_active: bool = True
    created_at: datetime | None = None


class CompanyOwnerUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str | None = None
    is_active: bool = True
    employee_id: str | None = None


class CompanyOwnerResponse(BaseModel):
    company: CompanyOut
    owner: Optional[CompanyOwnerUserOut] = None


class CompanyWithSubscriptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    is_active: bool = True
    created_at: datetime | None = None
    billing_email: str | None = None
    total_users: int = 0
    active_users: int = 0
    subscription: dict | None = None


class CompanyListOut(BaseModel):
    items: list[CompanyWithSubscriptionOut] = []
    page: int = 1
    size: int = 50
    total: int = 0


# ── write models ────────────────────────────────────────────
class CreateCompanyRequest(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    slug: str | None = Field(default=None, max_length=64)
    domain: str | None = None
    billing_email: EmailStr | None = None
    billing_phone: str | None = Field(default=None, max_length=30)
    timezone: str = "Asia/Kolkata"
    currency: str = "INR"
    plan_id: int = Field(gt=0)
    selected_services: list[str] = Field(default_factory=lambda: ["core_hr"])
    admin_name: str | None = Field(default=None, max_length=150)
    admin_email: EmailStr | None = None
    admin_password: str | None = None

    @field_validator("name", "slug", "admin_name", mode="before")
    @classmethod
    def trim_company_values(cls, value):
        return value.strip() if isinstance(value, str) else value


class UpdateCompanyRequest(BaseModel):
    name: str | None = None
    domain: str | None = None
    billing_email: str | None = None
    billing_phone: str | None = None
    timezone: str | None = None
    currency: str | None = None
    is_active: bool | None = None


class AssignSubscriptionRequest(BaseModel):
    plan_id: int
    billed_seats: int | None = None
    selected_services: list[str] = []


class UpdateSubscriptionRequest(BaseModel):
    cancel_at_period_end: bool = True


class GenerateInvoiceRequest(BaseModel):
    plan_id: int | None = None
    selected_services: list[str] = []


class RecordPaymentRequest(BaseModel):
    company_id: int
    invoice_id: int
    amount: float
    method: str = "manual"
    reference: str | None = None
    metadata: dict = {}


class PreviewBillingRequest(BaseModel):
    plan_id: int
    employee_count: int | None = None
    selected_services: list[str] = []


class BillingQuoteOut(BaseModel):
    plan_id: int
    employee_count: int
    included_employees: int
    per_employee_price: float
    seats_billable: int
    base_price: float
    extra_employee_cost: float
    plan_subtotal: float
    service_subtotal: float
    subtotal: float
    tax: float
    total: float
    currency: str
    interval: str
    per_user_pricing: bool
    selected_services: list[str] = []
    line_items: list[dict] = []