# # app/services/invoice_service.py
# from __future__ import annotations

# import re
# from datetime import datetime, timedelta
# from decimal import Decimal

# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.models.billing import (
#     CompanySubscription, Invoice, InvoiceStatus, SubscriptionPlan,
# )
# from app.services.billing_calculator import BillingCalculator


# class InvoiceService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     async def next_number(self) -> str:
#         year = datetime.utcnow().year
#         prefix = f"INV-{year}-"
#         last = (
#             await self.session.execute(
#                 select(Invoice.number)
#                 .where(Invoice.number.like(f"{prefix}%"))
#                 .order_by(Invoice.id.desc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()
#         seq = 1
#         if last:
#             m = re.search(r"(\d+)$", last)
#             if m:
#                 seq = int(m.group(1)) + 1
#         return f"{prefix}{seq:05d}"

#     async def create_for_subscription(
#         self,
#         *,
#         company_id: int,
#         plan: SubscriptionPlan,
#         subscription: CompanySubscription | None,
#         selected_services: list[str] | None = None,
#         employee_count: int | None = None,
#         due_in_days: int = 7,
#         notes: str | None = None,
#     ) -> Invoice:
#         """Generate an invoice for a plan + add-ons + per-user seats."""
#         quote = await BillingCalculator(self.session).quote(
#             plan=plan,
#             company_id=company_id,
#             extra_employee_count=employee_count,
#             selected_services=selected_services,
#         )

#         if quote.total <= 0:
#             raise ValueError("Invoice total must be > 0")

#         invoice = Invoice(
#             number=await self.next_number(),
#             company_id=company_id,
#             subscription_id=subscription.id if subscription else None,
#             status=InvoiceStatus.open,
#             currency=plan.currency or "INR",
#             subtotal=quote.subtotal,
#             tax=quote.tax,
#             total=quote.total,
#             amount_paid=Decimal("0"),
#             line_items=[l.to_dict() for l in quote.lines],
#             issued_at=datetime.utcnow(),
#             due_at=datetime.utcnow() + timedelta(days=due_in_days),
#             notes=notes,
#         )
#         self.session.add(invoice)
#         await self.session.flush()

#         if subscription:
#             subscription.billed_seats = quote.employee_count
#             subscription.selected_services = quote.selected_services
#             await self.session.flush()

#         return invoice




# app/services/invoice_service.py
from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.billing import (
    CompanySubscription, Invoice, InvoiceStatus, SubscriptionPlan,
)
from app.services.billing_calculator import BillingCalculator


class InvoiceService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def _next_number(self) -> str:
        year = datetime.utcnow().year
        res = await self.session.execute(
            select(Invoice.number).where(Invoice.number.like(f"INV-{year}-%"))
        )
        nums = [int(n.split("-")[-1]) for (n,) in res.all() if n and n.split("-")[-1].isdigit()]
        nxt = (max(nums) + 1) if nums else 1
        return f"INV-{year}-{nxt:05d}"

    async def create_for_subscription(
        self,
        *,
        company_id: int,
        plan: SubscriptionPlan,
        subscription: CompanySubscription,
        selected_services: list[str] | None = None,
        employee_count: int | None = None,
        due_in_days: int = 0,
        notes: str | None = None,
    ) -> Invoice:
        quote = await BillingCalculator(self.session).quote(
            plan=plan,
            company_id=company_id,
            selected_services=selected_services,
            employee_count=employee_count,
        )
        invoice = Invoice(
            number=await self._next_number(),
            company_id=company_id,
            subscription_id=subscription.id,
            status=InvoiceStatus.open,
            currency=plan.currency or "INR",
            subtotal=quote.plan_subtotal + quote.service_subtotal,
            tax=quote.total - (quote.plan_subtotal + quote.service_subtotal),
            total=quote.total,
            amount_paid=Decimal("0"),
            line_items=quote.line_items,
            issued_at=datetime.utcnow(),
            due_at=datetime.utcnow() + timedelta(days=due_in_days),
            notes=notes,
        )
        self.session.add(invoice)
        await self.session.flush()
        subscription.billed_seats = quote.employee_count
        subscription.selected_services = quote.selected_services
        return invoice