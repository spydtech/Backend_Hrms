# # app/services/billing_calculator.py
# from __future__ import annotations

# from dataclasses import dataclass, field
# from decimal import Decimal

# from sqlalchemy import func, select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.exceptions import BadRequestError
# from app.models.billing import SubscriptionPlan
# from app.models.user import User, UserRole


# TAX_RATE = Decimal("0.18")  # 18% GST (India)


# @dataclass
# class BillingLine:
#     description: str
#     quantity: float
#     unit_price: float
#     amount: float

#     def to_dict(self) -> dict:
#         return {
#             "description": self.description,
#             "quantity": self.quantity,
#             "unit_price": round(self.unit_price, 2),
#             "amount": round(self.amount, 2),
#         }


# @dataclass
# class BillingQuote:
#     lines: list[BillingLine] = field(default_factory=list)
#     subtotal: Decimal = Decimal("0")
#     tax: Decimal = Decimal("0")
#     total: Decimal = Decimal("0")
#     employee_count: int = 0
#     extra_seats: int = 0
#     selected_services: list[str] = field(default_factory=list)

#     def to_dict(self) -> dict:
#         return {
#             "line_items": [l.to_dict() for l in self.lines],
#             "subtotal": float(self.subtotal),
#             "tax": float(self.tax),
#             "total": float(self.total),
#             "employee_count": self.employee_count,
#             "extra_seats": self.extra_seats,
#             "selected_services": self.selected_services,
#         }


# class BillingCalculator:
#     """
#     Computes a full invoice quote given:
#       - plan
#       - current employee count in the company
#       - optional add-on service keys

#     Supports three pricing modes:
#       1. Flat price       — base price only
#       2. Per-user pricing — base covers N seats; extras billed per seat
#       3. Add-ons          — each service key has its own price
#     """

#     def __init__(self, session: AsyncSession):
#         self.session = session

#     async def count_employees(self, company_id: int) -> int:
#         """Count only active, non-admin employees for billing."""
#         stmt = select(func.count(User.id)).where(
#             User.company_id == company_id,
#             User.is_active.is_(True),
#             User.role.notin_([UserRole.super_admin]),
#         )
#         return int((await self.session.execute(stmt)).scalar_one() or 0)

#     async def quote(
#         self,
#         plan: SubscriptionPlan,
#         company_id: int,
#         extra_employee_count: int | None = None,
#         selected_services: list[str] | None = None,
#     ) -> BillingQuote:
#         if not plan:
#             raise BadRequestError("Plan is required for billing")
#         if not plan.is_active:
#             raise BadRequestError("Plan is inactive")

#         q = BillingQuote()

#         # ── 1. Employee count ─────────────────────────────
#         employee_count = (
#             extra_employee_count
#             if extra_employee_count is not None
#             else await self.count_employees(company_id)
#         )
#         q.employee_count = employee_count

#         if plan.max_employees and employee_count > plan.max_employees:
#             raise BadRequestError(
#                 f"Plan '{plan.name}' allows max {plan.max_employees} employees "
#                 f"(you have {employee_count}). Please upgrade."
#             )

#         # ── 2. Base plan line ─────────────────────────────
#         base_price = Decimal(plan.price or 0)
#         q.lines.append(
#             BillingLine(
#                 description=f"{plan.name} plan ({plan.interval.value})",
#                 quantity=1,
#                 unit_price=float(base_price),
#                 amount=float(base_price),
#             )
#         )

#         # ── 3. Per-user overage ───────────────────────────
#         if plan.per_user_pricing and plan.per_employee_price > 0:
#             included = max(int(plan.included_employees or 0), 0)
#             extra = max(employee_count - included, 0)
#             q.extra_seats = extra
#             if extra > 0:
#                 seat_price = Decimal(plan.per_employee_price)
#                 q.lines.append(
#                     BillingLine(
#                         description=(
#                             f"Additional employees beyond {included} "
#                             f"({extra} × ₹{seat_price})"
#                         ),
#                         quantity=extra,
#                         unit_price=float(seat_price),
#                         amount=float(seat_price * extra),
#                     )
#                 )

#         # ── 4. Add-on services ────────────────────────────
#         svc_prices = plan.service_prices or {}
#         selected = list(dict.fromkeys(selected_services or []))
#         q.selected_services = selected

#         for key in selected:
#             if key not in svc_prices:
#                 raise BadRequestError(
#                     f"Service '{key}' is not available on plan '{plan.name}'"
#                 )
#             price = Decimal(str(svc_prices[key]))
#             q.lines.append(
#                 BillingLine(
#                     description=f"Add-on: {key.title()} service",
#                     quantity=1,
#                     unit_price=float(price),
#                     amount=float(price),
#                 )
#             )

#         # ── 5. Totals ─────────────────────────────────────
#         q.subtotal = sum((Decimal(str(l.amount)) for l in q.lines), Decimal("0"))
#         q.tax = (q.subtotal * TAX_RATE).quantize(Decimal("0.01"))
#         q.total = (q.subtotal + q.tax).quantize(Decimal("0.01"))
#         return q



# app/services/billing_calculator.py
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import BadRequestError
from app.models.billing import ServiceCode, SubscriptionPlan
from app.models.user import User, UserRole


@dataclass
class Quote:
    plan_id: int
    employee_count: int
    included_employees: int
    per_employee_price: Decimal
    seats_billable: int
    base_price: Decimal
    extra_employee_cost: Decimal
    plan_subtotal: Decimal
    service_subtotal: Decimal
    subtotal: Decimal
    tax: Decimal
    total: Decimal
    currency: str
    interval: str
    per_user_pricing: bool
    selected_services: list[str] = field(default_factory=list)
    line_items: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "plan_id": self.plan_id,
            "employee_count": self.employee_count,
            "included_employees": self.included_employees,
            "per_employee_price": float(self.per_employee_price),
            "seats_billable": self.seats_billable,
            "base_price": float(self.base_price),
            "extra_employee_cost": float(self.extra_employee_cost),
            "plan_subtotal": float(self.plan_subtotal),
            "service_subtotal": float(self.service_subtotal),
            "service_cost": float(self.service_subtotal),
            "subtotal": float(self.subtotal),
            "tax": float(self.tax),
            "total": float(self.total),
            "currency": self.currency,
            "interval": self.interval,
            "per_user_pricing": self.per_user_pricing,
            "selected_services": self.selected_services,
            "line_items": self.line_items,
        }


class BillingCalculator:
    TAX_RATE = Decimal("0.00")

    def __init__(self, session: AsyncSession):
        self.session = session

    async def count_employees(self, company_id: int) -> int:
        res = await self.session.execute(
            select(func.count(User.id)).where(
                User.company_id == company_id, User.is_active == True,  # noqa: E712
                User.role.notin_(
                    (
                        UserRole.super_admin,
                        UserRole.company_admin,
                        UserRole.admin,
                        UserRole.hr_admin,
                    )
                ),
            )
        )
        return int(res.scalar() or 0)

    async def quote(
        self,
        plan: SubscriptionPlan,
        company_id: int,
        selected_services: list[str] | None = None,
        employee_count: int | None = None,
    ) -> Quote:
        if not plan or not plan.is_active:
            raise BadRequestError("Plan is not available for billing")

        employee_count = (
            await self.count_employees(company_id)
            if employee_count is None
            else employee_count
        )
        if employee_count < 0:
            raise BadRequestError("Employee count cannot be negative")
        if plan.max_employees and employee_count > plan.max_employees:
            raise BadRequestError(
                f"Plan '{plan.name}' allows at most {plan.max_employees} employees"
            )

        included = int(plan.included_employees or 0)
        per_user_pricing = bool(plan.per_user_pricing)
        billing_interval = (
            plan.interval.value
            if hasattr(plan.interval, "value")
            else str(plan.interval)
        )
        billable = max(0, employee_count - included) if per_user_pricing else 0
        per_price = Decimal(plan.per_employee_price or 0)
        base_price = Decimal(plan.price or 0)
        extra_employee_cost = per_price * billable
        plan_subtotal = base_price + extra_employee_cost

        services = list(selected_services or [])
        if "core_hr" not in services:
            services.insert(0, "core_hr")
        services = list(dict.fromkeys(services))

        prices = plan.service_prices or {}
        service_lines: list[dict] = []
        service_subtotal = Decimal("0")
        for code in services:
            if code not in {service.value for service in ServiceCode}:
                raise BadRequestError(f"Unknown service '{code}'")
            if code != ServiceCode.CORE_HR.value and code not in prices:
                raise BadRequestError(
                    f"Service '{code}' is not available on plan '{plan.name}'"
                )
            amt = (
                Decimal("0")
                if code == ServiceCode.CORE_HR.value
                else Decimal(str(prices.get(code, 0) or 0))
            )
            service_subtotal += amt
            service_lines.append({"code": code, "amount": float(amt)})

        subtotal = plan_subtotal + service_subtotal
        tax = (subtotal * self.TAX_RATE).quantize(Decimal("0.01"))
        total = subtotal + tax

        line_items = []
        if base_price:
            line_items.append({
                "label": f"{plan.name} base fee ({billing_interval})",
                "amount": float(base_price),
            })
        if per_user_pricing and billable:
            line_items.append({
                "label": (
                    f"{billable} additional employee(s) @ {per_price} "
                    f"per {billing_interval}"
                ),
                "amount": float(extra_employee_cost),
            })
        line_items.extend(
            {"label": f"Add-on: {line['code']}", "amount": line["amount"]}
            for line in service_lines
            if line["amount"] > 0
        )

        return Quote(
            plan_id=plan.id,
            employee_count=employee_count,
            included_employees=included,
            per_employee_price=per_price,
            seats_billable=billable,
            base_price=base_price,
            extra_employee_cost=extra_employee_cost,
            plan_subtotal=plan_subtotal,
            service_subtotal=service_subtotal,
            subtotal=subtotal,
            tax=tax,
            total=total,
            currency=plan.currency or "INR",
            interval=billing_interval,
            per_user_pricing=per_user_pricing,
            selected_services=services,
            line_items=line_items,
        )