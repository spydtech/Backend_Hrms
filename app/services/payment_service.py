# # app/services/payment_service.py
# from datetime import datetime, timedelta
# from decimal import Decimal

# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import (
#     Invoice, InvoiceStatus, Payment, PaymentStatus, Subscription,
#     SubscriptionPlan, SubscriptionStatus,
# )


# class PaymentService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     async def apply_successful_payment(
#         self,
#         *,
#         invoice_id: int,
#         razorpay_order_id: str | None = None,
#         razorpay_payment_id: str | None = None,
#         amount: Decimal | None = None,
#         reference: str | None = None,
#         method: str = "razorpay",
#     ) -> Payment:
#         invoice = await self.session.get(Invoice, invoice_id)
#         if not invoice:
#             raise NotFoundError("Invoice not found")

#         # idempotency: same razorpay_payment_id already applied?
#         if razorpay_payment_id:
#             existing = (
#                 await self.session.execute(
#                     select(Payment).where(
#                         Payment.razorpay_payment_id == razorpay_payment_id,
#                         Payment.status == PaymentStatus.succeeded,
#                     )
#                 )
#             ).scalar_one_or_none()
#             if existing:
#                 return existing

#         remaining = Decimal(invoice.total) - Decimal(invoice.amount_paid)
#         pay_amount = Decimal(amount) if amount is not None else remaining
#         if pay_amount <= 0:
#             raise BadRequestError("Nothing left to pay on this invoice")
#         if pay_amount > remaining:
#             pay_amount = remaining

#         payment = Payment(
#             company_id=invoice.company_id,
#             invoice_id=invoice.id,
#             amount=pay_amount,
#             currency=invoice.currency,
#             method=method,
#             status=PaymentStatus.succeeded,
#             reference=reference,
#             razorpay_order_id=razorpay_order_id,
#             razorpay_payment_id=razorpay_payment_id,
#         )
#         self.session.add(payment)

#         invoice.amount_paid = Decimal(invoice.amount_paid) + pay_amount
#         if Decimal(invoice.amount_paid) >= Decimal(invoice.total):
#             invoice.status = InvoiceStatus.paid
#             invoice.paid_at = datetime.utcnow()

#         # Activate subscription if it was pending/trialing
#         if invoice.subscription_id:
#             sub = await self.session.get(Subscription, invoice.subscription_id)
#             if sub and sub.status in (
#                 SubscriptionStatus.trialing,
#                 SubscriptionStatus.past_due,
#             ):
#                 now = datetime.utcnow()
#                 plan = await self.session.get(SubscriptionPlan, sub.plan_id)
#                 days = 365 if plan and plan.interval.value == "yearly" else 30
#                 sub.status = SubscriptionStatus.active
#                 sub.current_period_start = now
#                 sub.current_period_end = now + timedelta(days=days)
#                 sub.trial_ends_at = None

#         await self.session.flush()
#         return payment






# # app/services/payment_service.py
# from __future__ import annotations

# from datetime import datetime, timedelta
# from decimal import Decimal

# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import (
#     BillingInterval,
#     CompanySubscription,
#     Invoice,
#     InvoiceStatus,
#     Payment,
#     PaymentStatus,
#     SubscriptionPlan,
#     SubscriptionStatus,
# )


# def _period_delta(plan: SubscriptionPlan) -> timedelta:
#     if plan.interval == BillingInterval.yearly:
#         return timedelta(days=365)
#     if plan.interval == BillingInterval.quarterly:
#         return timedelta(days=90)
#     return timedelta(days=30)


# class PaymentService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     async def apply_successful_payment(
#         self,
#         *,
#         invoice_id: int,
#         razorpay_order_id: str | None = None,
#         razorpay_payment_id: str | None = None,
#         razorpay_signature: str | None = None,
#         amount: Decimal | None = None,
#         method: str = "razorpay",
#         reference: str | None = None,
#         metadata: dict | None = None,
#     ) -> Payment:
#         invoice = await self.session.get(Invoice, invoice_id)
#         if not invoice:
#             raise NotFoundError("Invoice not found")
#         if invoice.status == InvoiceStatus.void:
#             raise BadRequestError("Cannot pay a voided invoice")

#         # ── Idempotency: same Razorpay payment applied twice? ──
#         if razorpay_payment_id:
#             existing = (
#                 await self.session.execute(
#                     select(Payment).where(
#                         Payment.razorpay_payment_id == razorpay_payment_id,
#                         Payment.status == PaymentStatus.succeeded,
#                     )
#                 )
#             ).scalar_one_or_none()
#             if existing:
#                 return existing

#         remaining = Decimal(invoice.total) - Decimal(invoice.amount_paid)
#         if remaining <= 0:
#             raise BadRequestError("Invoice already fully paid")
#         pay_amount = Decimal(amount) if amount is not None else remaining
#         if pay_amount <= 0:
#             raise BadRequestError("Payment amount must be > 0")
#         if pay_amount > remaining:
#             pay_amount = remaining

#         payment = Payment(
#             company_id=invoice.company_id,
#             invoice_id=invoice.id,
#             amount=pay_amount,
#             currency=invoice.currency,
#             method=method,
#             status=PaymentStatus.succeeded,
#             razorpay_order_id=razorpay_order_id,
#             razorpay_payment_id=razorpay_payment_id,
#             razorpay_signature=razorpay_signature,
#             reference=reference,
#             meta=metadata or {},
#             paid_at=datetime.utcnow(),
#         )
#         self.session.add(payment)

#         invoice.amount_paid = Decimal(invoice.amount_paid) + pay_amount
#         if Decimal(invoice.amount_paid) >= Decimal(invoice.total):
#             invoice.status = InvoiceStatus.paid
#             invoice.paid_at = datetime.utcnow()
#         else:
#             invoice.status = InvoiceStatus.partial

#         # ── Activate / renew subscription ─────────────────
#         if invoice.subscription_id:
#             sub = await self.session.get(CompanySubscription, invoice.subscription_id)
#             if sub:
#                 plan = await self.session.get(SubscriptionPlan, sub.plan_id)
#                 now = datetime.utcnow()
#                 sub.status = SubscriptionStatus.active
#                 sub.current_period_start = now
#                 sub.current_period_end = now + _period_delta(plan) if plan else now + timedelta(days=30)
#                 sub.trial_ends_at = None
#                 sub.last_payment_id = razorpay_payment_id
#                 sub.last_order_id = razorpay_order_id
#                 # Clear past_due flag by resetting period start

#         await self.session.flush()
#         return payment




# app/services/payment_service.py
from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import NotFoundError
from app.models.billing import Invoice, InvoiceStatus, Payment, PaymentStatus


class PaymentService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def apply_successful_payment(
        self,
        *,
        invoice_id: int,
        razorpay_order_id: str | None,
        razorpay_payment_id: str | None,
        razorpay_signature: str | None,
        method: str = "razorpay",
        metadata: dict | None = None,
    ) -> Payment:
        invoice = await self.session.get(Invoice, invoice_id)
        if not invoice:
            raise NotFoundError("Invoice not found")

        if razorpay_payment_id:
            existing = (
                await self.session.execute(
                    select(Payment).where(Payment.razorpay_payment_id == razorpay_payment_id)
                )
            ).scalar_one_or_none()
            if existing:
                return existing

        due = Decimal(invoice.total) - Decimal(invoice.amount_paid)

        payment = Payment(
            company_id=invoice.company_id,
            invoice_id=invoice.id,
            amount=due,
            currency=invoice.currency,
            method=method,
            status=PaymentStatus.succeeded,
            razorpay_order_id=razorpay_order_id,
            razorpay_payment_id=razorpay_payment_id,
            razorpay_signature=razorpay_signature,
            meta=metadata or {},
            paid_at=datetime.utcnow(),
        )
        self.session.add(payment)

        invoice.amount_paid = Decimal(invoice.amount_paid) + due
        invoice.status = (
            InvoiceStatus.paid
            if invoice.amount_paid >= invoice.total
            else InvoiceStatus.partial
        )
        if invoice.status == InvoiceStatus.paid:
            invoice.paid_at = datetime.utcnow()

        await self.session.flush()
        return payment