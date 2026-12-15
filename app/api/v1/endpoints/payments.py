# # app/api/v1/endpoints/payments.py
# import json
# from datetime import date, timedelta

# from fastapi import APIRouter, Request, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession, CurrentCompany
# from app.core.config import settings
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import CompanySubscription, SubscriptionPlan, SubscriptionStatus
# from app.models.payment import RazorpayPayment, PaymentStatus
# from app.services.razorpay_service import RazorpayService

# router = APIRouter(prefix="/payments", tags=["payments"])


# @router.post("/create-order", status_code=status.HTTP_201_CREATED)
# async def create_payment_order(
#     plan_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     """Create a Razorpay order for a subscription plan."""
#     plan = await session.get(SubscriptionPlan, plan_id)
#     if not plan or not plan.is_active:
#         raise NotFoundError("Plan not found or inactive")

#     amount = float(plan.price)
#     notes = {"company_id": str(company.id), "plan_id": str(plan.id)}

#     service = RazorpayService()
#     try:
#         order = service.create_order(amount_inr=amount, notes=notes)
#     except Exception as exc:
#         raise BadRequestError(f"Could not create payment order: {exc}")

#     payment = RazorpayPayment(
#         company_id=company.id,
#         razorpay_order_id=order["id"],
#         plan_id=plan.id,
#         amount=amount,
#         currency=plan.currency,
#         status=PaymentStatus.pending,
#     )
#     session.add(payment)
#     await session.commit()

#     return {
#         "order_id": order["id"],
#         "amount": order["amount"],
#         "currency": order["currency"],
#         "key_id": settings.RAZORPAY_KEY_ID,
#     }


# @router.post("/webhook", status_code=status.HTTP_200_OK)
# async def razorpay_webhook(request: Request, session: DbSession):
#     """Handle Razorpay webhooks to confirm payments and activate plans."""
#     raw_body = await request.body()
#     signature = request.headers.get("X-Razorpay-Signature")
#     if not signature:
#         raise BadRequestError("Missing signature header")

#     service = RazorpayService()
#     if not service.verify_webhook_signature(raw_body, signature):
#         raise BadRequestError("Invalid webhook signature")

#     try:
#         event = json.loads(raw_body)
#     except json.JSONDecodeError:
#         raise BadRequestError("Invalid JSON payload")

#     event_type = event.get("event")
#     event_id = event.get("id")

#     existing = await session.execute(
#         select(RazorpayPayment).where(RazorpayPayment.webhook_event_id == event_id)
#     )
#     if existing.scalar_one_or_none():
#         return {"status": "already_processed"}

#     if event_type == "order.paid":
#         payload = event["payload"]
#         order_entity = payload.get("order", {}).get("entity", {})
#         payment_entity = payload.get("payment", {}).get("entity", {})
#         razorpay_order_id = order_entity.get("id")
#         razorpay_payment_id = payment_entity.get("id")

#         result = await session.execute(
#             select(RazorpayPayment).where(
#                 RazorpayPayment.razorpay_order_id == razorpay_order_id
#             )
#         )
#         payment = result.scalar_one_or_none()
#         if not payment:
#             raise NotFoundError("Payment record not found")

#         payment.razorpay_payment_id = razorpay_payment_id
#         payment.webhook_event_id = event_id
#         payment.raw_payload = event
#         payment.status = PaymentStatus.paid

#         plan = await session.get(SubscriptionPlan, payment.plan_id)
#         if not plan:
#             raise NotFoundError("Plan not found")

#         sub = await session.execute(
#             select(CompanySubscription).where(
#                 CompanySubscription.company_id == payment.company_id
#             )
#         )
#         subscription = sub.scalar_one_or_none()
#         today = date.today()
#         period_end = today + timedelta(
#             days=365 if plan.interval.value == "yearly" else 30
#         )

#         if subscription:
#             subscription.plan_id = plan.id
#             subscription.status = SubscriptionStatus.active
#             subscription.current_period_start = today
#             subscription.current_period_end = period_end
#         else:
#             subscription = CompanySubscription(
#                 company_id=payment.company_id,
#                 plan_id=plan.id,
#                 status=SubscriptionStatus.active,
#                 current_period_start=today,
#                 current_period_end=period_end,
#             )
#             session.add(subscription)

#         await session.commit()
#         return {"status": "success"}

#     if event_type == "payment.failed":
#         payload = event["payload"]
#         order_id = payload.get("order", {}).get("entity", {}).get("id")
#         result = await session.execute(
#             select(RazorpayPayment).where(RazorpayPayment.razorpay_order_id == order_id)
#         )
#         payment = result.scalar_one_or_none()
#         if payment:
#             payment.status = PaymentStatus.failed
#             payment.webhook_event_id = event_id
#             payment.raw_payload = event
#             await session.commit()
#         return {"status": "failed"}

#     return {"status": "unhandled"}




# from __future__ import annotations

# import logging

# from fastapi import APIRouter

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.core.config import settings
# from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
# from app.models.billing import SubscriptionPlan
# from app.models.user import UserRole
# from app.schemas.payment import VerifyPaymentRequest
# from app.services.platform_service import PlatformService
# from app.services.razorpay_service import RazorpayService

# logger = logging.getLogger(__name__)

# router = APIRouter(prefix="/payments", tags=["Payments"])


# @router.post("/create-order")
# async def create_order(
#     plan_id: int,
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     session: DbSession,
# ):
#     if current_user.role == UserRole.super_admin:
#         raise ForbiddenError(
#             "Super admin cannot pay on behalf of a company. "
#             "The Company Admin must pay."
#         )
#     if current_user.company_id != company.id:
#         raise ForbiddenError("You can only pay for your own company")

#     plan = await session.get(SubscriptionPlan, plan_id)
#     if not plan or not plan.is_active:
#         raise NotFoundError("Plan not found or inactive")

#     rz = RazorpayService()
#     order = rz.create_order(
#         amount_inr=float(plan.price),
#         currency=plan.currency or "INR",
#         notes={
#             "company_id": str(company.id),
#             "plan_id": str(plan.id),
#             "plan_code": plan.code,
#             "user_id": str(current_user.id),
#         },
#     )

#     return {
#         "order_id": order["id"],
#         "amount": order["amount"],
#         "currency": order["currency"],
#         "key_id": settings.RAZORPAY_KEY_ID,
#         "plan_id": plan.id,
#         "company_id": company.id,
#     }


# @router.post("/verify")
# async def verify_payment(
#     payload: VerifyPaymentRequest,
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     session: DbSession,
# ):
#     if current_user.role == UserRole.super_admin:
#         raise ForbiddenError("Super admin cannot verify company payments")
#     if current_user.company_id != company.id:
#         raise ForbiddenError("You can only verify payments for your own company")

#     rz = RazorpayService()

#     if not rz.verify_payment_signature(
#         payload.razorpay_order_id,
#         payload.razorpay_payment_id,
#         payload.razorpay_signature,
#     ):
#         raise BadRequestError("Invalid Razorpay signature")

#     try:
#         order = rz.fetch_order(payload.razorpay_order_id)
#     except Exception as exc:
#         raise BadRequestError(f"Could not fetch order: {exc}")

#     notes = order.get("notes") or {}
#     plan_id = int(notes.get("plan_id", 0))
#     if not plan_id:
#         raise BadRequestError("Order missing plan_id in notes")

#     svc = PlatformService(session)

#     await svc.assign_subscription(
#         company_id=company.id,
#         plan_id=plan_id,
#         trial=False,
#         paid=True,
#         razorpay_payment_id=payload.razorpay_payment_id,
#         razorpay_order_id=payload.razorpay_order_id,
#     )

#     amount_rupees = float(order["amount"]) / 100.0
#     await svc.record_payment(
#         company_id=company.id,
#         invoice_id=None,
#         amount=amount_rupees,
#         method="razorpay",
#         reference=payload.razorpay_payment_id,
#         metadata={
#             "order_id": payload.razorpay_order_id,
#             "plan_id": plan_id,
#         },
#     )

#     await session.commit()

#     return {
#         "status": "success",
#         "subscription_activated": True,
#         "payment_id": payload.razorpay_payment_id,
#     }






# # app/api/v1/payments.py
# from __future__ import annotations

# from decimal import Decimal

# from fastapi import APIRouter, Query
# from pydantic import BaseModel, Field
# from sqlalchemy import select

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.core.config import settings
# from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
# from app.models.billing import Invoice, InvoiceStatus, SubscriptionPlan
# from app.models.user import UserRole
# from app.schemas.payment import VerifyPaymentRequest
# from app.services.billing_calculator import BillingCalculator
# from app.services.invoice_service import InvoiceService
# from app.services.payment_service import PaymentService
# from app.services.platform_service import PlatformService
# from app.services.razorpay_service import RazorpayService

# router = APIRouter(prefix="/payments", tags=["Payments"])


# class PreviewRequest(BaseModel):
#     plan_id: int
#     selected_services: list[str] = Field(default_factory=list)


# @router.post("/preview")
# async def preview_billing(
#     payload: PreviewRequest,
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     session: DbSession,
# ):
#     """Return an itemized quote BEFORE creating an order."""
#     plan = await session.get(SubscriptionPlan, payload.plan_id)
#     if not plan or not plan.is_active:
#         raise NotFoundError("Plan not found or inactive")
#     quote = await BillingCalculator(session).quote(
#         plan=plan,
#         company_id=company.id,
#         selected_services=payload.selected_services,
#     )
#     return {"plan_id": plan.id, "quote": quote.to_dict()}


# @router.post("/create-order")
# async def create_order(
#     payload: PreviewRequest,
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     session: DbSession,
# ):
#     if current_user.role == UserRole.super_admin:
#         raise ForbiddenError("Super admin cannot pay on behalf of a company")
#     if current_user.company_id != company.id:
#         raise ForbiddenError("You can only pay for your own company")

#     plan = await session.get(SubscriptionPlan, payload.plan_id)
#     if not plan or not plan.is_active:
#         raise NotFoundError("Plan not found or inactive")

#     quote = await BillingCalculator(session).quote(
#         plan=plan,
#         company_id=company.id,
#         selected_services=payload.selected_services,
#     )
#     if quote.total <= 0:
#         raise BadRequestError("Total amount must be > 0")

#     rz = RazorpayService()
#     order = rz.create_order(
#         amount_inr=float(quote.total),
#         currency=plan.currency or "INR",
#         notes={
#             "company_id": str(company.id),
#             "plan_id": str(plan.id),
#             "plan_code": plan.code,
#             "user_id": str(current_user.id),
#             "services": ",".join(quote.selected_services),
#             "employee_count": str(quote.employee_count),
#         },
#     )

#     return {
#         "order_id": order["id"],
#         "amount": order["amount"],
#         "currency": order["currency"],
#         "key_id": settings.RAZORPAY_KEY_ID,
#         "plan_id": plan.id,
#         "company_id": company.id,
#         "quote": quote.to_dict(),
#     }


# @router.post("/verify")
# async def verify_payment(
#     payload: VerifyPaymentRequest,
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     session: DbSession,
# ):
#     if current_user.role == UserRole.super_admin:
#         raise ForbiddenError("Super admin cannot verify company payments")
#     if current_user.company_id != company.id:
#         raise ForbiddenError("You can only verify payments for your own company")

#     rz = RazorpayService()
#     if not rz.verify_payment_signature(
#         payload.razorpay_order_id,
#         payload.razorpay_payment_id,
#         payload.razorpay_signature,
#     ):
#         raise BadRequestError("Invalid Razorpay signature")

#     # ── Fetch authoritative order + payment details ─────
#     order = rz.fetch_order(payload.razorpay_order_id)
#     payment = rz.fetch_payment(payload.razorpay_payment_id)

#     if payment.get("status") != "captured":
#         raise BadRequestError(
#             f"Payment not captured (status={payment.get('status')}). "
#             "Wait a few seconds or check webhook."
#         )
#     if payment.get("order_id") != payload.razorpay_order_id:
#         raise BadRequestError("Payment/order mismatch")

#     notes = order.get("notes") or {}
#     plan_id = int(notes.get("plan_id", 0))
#     if not plan_id:
#         raise BadRequestError("Order missing plan_id in notes")

#     services_str = notes.get("services") or ""
#     selected_services = [s for s in services_str.split(",") if s]

#     # ── Idempotency at the payment level ────────────────
#     existing = (
#         await session.execute(
#             select(__import__("app.models.billing", fromlist=["Payment"]).Payment)
#             .where(
#                 __import__("app.models.billing", fromlist=["Payment"]).Payment.razorpay_payment_id
#                 == payload.razorpay_payment_id
#             )
#         )
#     ).scalar_one_or_none()
#     if existing:
#         return {"status": "already_processed", "payment_id": existing.id}

#     # ── Assign subscription, create invoice, apply payment ──
#     plan = await session.get(SubscriptionPlan, plan_id)
#     if not plan:
#         raise NotFoundError("Plan not found")

#     svc = PlatformService(session)
#     sub = await svc.assign_subscription(
#         company_id=company.id,
#         plan_id=plan_id,
#         trial=False,
#         paid=True,
#         razorpay_payment_id=payload.razorpay_payment_id,
#         razorpay_order_id=payload.razorpay_order_id,
#     )
#     sub.selected_services = selected_services

#     invoice = await InvoiceService(session).create_for_subscription(
#         company_id=company.id,
#         plan=plan,
#         subscription=sub,
#         selected_services=selected_services,
#         employee_count=int(notes.get("employee_count") or 0) or None,
#         due_in_days=0,
#         notes=f"Razorpay order {payload.razorpay_order_id}",
#     )

#     ps = PaymentService(session)
#     await ps.apply_successful_payment(
#         invoice_id=invoice.id,
#         razorpay_order_id=payload.razorpay_order_id,
#         razorpay_payment_id=payload.razorpay_payment_id,
#         razorpay_signature=payload.razorpay_signature,
#         method="razorpay",
#         metadata={"order_id": payload.razorpay_order_id, "plan_id": plan_id},
#     )

#     await session.commit()
#     return {
#         "status": "success",
#         "subscription_activated": True,
#         "payment_id": payload.razorpay_payment_id,
#         "invoice_id": invoice.id,
#         "invoice_number": invoice.number,
#     }






# app/api/v1/payments.py
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.api.deps import BillingCompany, CurrentCompany, CurrentUser, DbSession
from app.core.config import settings
from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.models.billing import CompanySubscription, Payment, ServiceCode, SubscriptionPlan
from app.models.company_module_access import CompanyModuleAccess
from app.models.user import UserRole
from app.schemas.payment import VerifyPaymentRequest
from app.services.billing_calculator import BillingCalculator
from app.services.billing_invoice_delivery import deliver_issued_invoice
from app.services.invoice_service import InvoiceService
from app.services.payment_service import PaymentService
from app.services.platform_service import PlatformService
from app.services.razorpay_service import RazorpayService

router = APIRouter(prefix="/payments", tags=["Payments"])


class PreviewRequest(BaseModel):
    plan_id: int
    selected_services: list[ServiceCode] = Field(default_factory=list)


async def _ensure_module_approval(session, company_id: int, selected_services: list[str]) -> None:
    subscription = (
        await session.execute(
            select(CompanySubscription)
            .where(CompanySubscription.company_id == company_id)
            .order_by(CompanySubscription.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    current_services = set(subscription.selected_services or []) if subscription else set()
    requested_services = set(selected_services) | {"core_hr"}
    additions = requested_services - current_services - {"core_hr"}
    removed = current_services - requested_services - {"core_hr"}
    if removed:
        raise BadRequestError(
            "Active modules cannot be removed through checkout. Contact the Super Admin."
        )
    if not additions:
        return

    approved = set(
        (
            await session.execute(
                select(CompanyModuleAccess.service_code).where(
                    CompanyModuleAccess.company_id == company_id,
                    CompanyModuleAccess.service_code.in_(additions),
                    CompanyModuleAccess.status == "approved",
                )
            )
        ).scalars().all()
    )
    missing = sorted(additions - approved)
    if missing:
        raise ForbiddenError(
            f"Super Admin approval is required before activating modules: {', '.join(missing)}"
        )


def _ensure_paid_quote_matches_order(quote, order: dict) -> None:
    if (
        quote.total * 100 != int(order.get("amount") or 0)
        or quote.currency != order.get("currency")
    ):
        raise BadRequestError(
            "The plan price changed after checkout. Contact support to reconcile your payment."
        )


@router.post("/preview")
async def preview_billing(
    payload: PreviewRequest,
    company: BillingCompany,
    current_user: CurrentUser,
    session: DbSession,
):
    plan = await session.get(SubscriptionPlan, payload.plan_id)
    if not plan or not plan.is_active:
        raise NotFoundError("Plan not found or inactive")
    await _ensure_module_approval(session, company.id, payload.selected_services)
    quote = await BillingCalculator(session).quote(
        plan=plan, company_id=company.id, selected_services=payload.selected_services,
    )
    return {"plan_id": plan.id, "quote": quote.to_dict()}


@router.post("/create-order")
async def create_order(
    payload: PreviewRequest,
    company: BillingCompany,
    current_user: CurrentUser,
    session: DbSession,
):
    if current_user.role == UserRole.super_admin:
        raise ForbiddenError("Super admin cannot pay on behalf of a company")
    if current_user.company_id != company.id:
        raise ForbiddenError("You can only pay for your own company")

    plan = await session.get(SubscriptionPlan, payload.plan_id)
    if not plan or not plan.is_active:
        raise NotFoundError("Plan not found or inactive")

    await _ensure_module_approval(session, company.id, payload.selected_services)
    quote = await BillingCalculator(session).quote(
        plan=plan, company_id=company.id, selected_services=payload.selected_services,
    )
    if quote.total <= 0:
        raise BadRequestError("Total amount must be > 0")

    order = RazorpayService().create_order(
        amount_inr=float(quote.total),
        currency=plan.currency or "INR",
        notes={
            "company_id": str(company.id),
            "plan_id": str(plan.id),
            "services": ",".join(quote.selected_services),
            "employee_count": str(quote.employee_count),
        },
    )
    return {
        "order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "key_id": settings.RAZORPAY_KEY_ID,
        "plan_id": plan.id,
        "company_id": company.id,
        "quote": quote.to_dict(),
    }


@router.post("/verify")
async def verify_payment(
    payload: VerifyPaymentRequest,
    company: BillingCompany,
    current_user: CurrentUser,
    session: DbSession,
):
    if current_user.role == UserRole.super_admin:
        raise ForbiddenError("Super admin cannot verify company payments")
    if current_user.company_id != company.id:
        raise ForbiddenError("You can only verify payments for your own company")

    rz = RazorpayService()
    if not rz.verify_payment_signature(
        payload.razorpay_order_id, payload.razorpay_payment_id, payload.razorpay_signature,
    ):
        raise BadRequestError("Invalid Razorpay signature")

    existing = (
        await session.execute(
            select(Payment).where(Payment.razorpay_payment_id == payload.razorpay_payment_id)
        )
    ).scalar_one_or_none()
    if existing:
        return {"status": "already_processed", "payment_id": existing.id}

    order = rz.fetch_order(payload.razorpay_order_id)
    payment = rz.fetch_payment(payload.razorpay_payment_id)

    if payment.get("status") != "captured":
        raise BadRequestError(f"Payment not captured (status={payment.get('status')}).")
    if payment.get("order_id") != payload.razorpay_order_id:
        raise BadRequestError("Payment/order mismatch")

    if int(payment.get("amount") or 0) < int(order.get("amount") or 0):
        raise BadRequestError("Paid amount less than order amount")

    notes = order.get("notes") or {}
    if str(notes.get("company_id", "")) != str(company.id):
        raise ForbiddenError("Payment order does not belong to your company")
    plan_id = int(notes.get("plan_id", 0))
    if not plan_id:
        raise BadRequestError("Order missing plan_id")
    services = [s for s in (notes.get("services") or "").split(",") if s]
    if "employee_count" not in notes:
        raise BadRequestError("Order missing employee count")
    employee_count = int(notes["employee_count"])

    await _ensure_module_approval(session, company.id, services)

    plan = await session.get(SubscriptionPlan, plan_id)
    if not plan:
        raise NotFoundError("Plan not found")
    quote = await BillingCalculator(session).quote(
        plan=plan,
        company_id=company.id,
        selected_services=services,
        employee_count=employee_count,
    )
    _ensure_paid_quote_matches_order(quote, order)

    svc = PlatformService(session)
    sub = await svc.assign_subscription(
        company_id=company.id,
        plan_id=plan_id,
        paid=True,
        razorpay_payment_id=payload.razorpay_payment_id,
        razorpay_order_id=payload.razorpay_order_id,
        billed_seats=employee_count,
        selected_services=services,
    )

    invoice = await InvoiceService(session).create_for_subscription(
        company_id=company.id,
        plan=plan,
        subscription=sub,
        selected_services=services,
        employee_count=employee_count,
        due_in_days=0,
        notes=f"Razorpay order {payload.razorpay_order_id}",
    )

    await PaymentService(session).apply_successful_payment(
        invoice_id=invoice.id,
        razorpay_order_id=payload.razorpay_order_id,
        razorpay_payment_id=payload.razorpay_payment_id,
        razorpay_signature=payload.razorpay_signature,
        method="razorpay",
        metadata={"order_id": payload.razorpay_order_id, "plan_id": plan_id},
    )

    company.is_active = True
    await session.commit()
    invoice_email = await deliver_issued_invoice(invoice, company)
    return {
        "status": "success",
        "subscription_activated": True,
        "payment_id": payload.razorpay_payment_id,
        "invoice_id": invoice.id,
        "invoice_number": invoice.number,
        "invoice_email": invoice_email,
    }


@router.post("/renew")
async def renew_subscription(
    company: BillingCompany,
    current_user: CurrentUser,
    session: DbSession,
):
    if current_user.role == UserRole.super_admin:
        raise ForbiddenError("Super admin cannot renew on behalf of a company")

    sub = (
        await session.execute(
            select(CompanySubscription)
            .where(CompanySubscription.company_id == company.id)
            .order_by(CompanySubscription.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if not sub:
        raise NotFoundError("No subscription to renew")

    plan = await session.get(SubscriptionPlan, sub.plan_id)
    if not plan:
        raise NotFoundError("Plan not found")

    quote = await BillingCalculator(session).quote(
        plan=plan, company_id=company.id, selected_services=sub.selected_services or [],
    )
    if quote.total <= 0:
        raise BadRequestError("Nothing to charge")

    order = RazorpayService().create_order(
        amount_inr=float(quote.total),
        currency=plan.currency or "INR",
        notes={
            "company_id": str(company.id),
            "plan_id": str(plan.id),
            "services": ",".join(quote.selected_services),
            "employee_count": str(quote.employee_count),
            "renewal": "1",
        },
    )
    return {
        "order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "key_id": settings.RAZORPAY_KEY_ID,
        "quote": quote.to_dict(),
    }


@router.put("/my-services")
async def update_my_services(
    payload: PreviewRequest,
    company: CurrentCompany,
    current_user: CurrentUser,
    session: DbSession,
):
    if current_user.role == UserRole.super_admin:
        raise ForbiddenError("Use /platform/companies/{id}/services")
    if current_user.company_id != company.id:
        raise ForbiddenError("You can only update your own services")

    plan = await session.get(SubscriptionPlan, payload.plan_id)
    if not plan:
        raise NotFoundError("Plan not found")
    quote = await BillingCalculator(session).quote(
        plan=plan, company_id=company.id, selected_services=payload.selected_services,
    )
    return {"quote": quote.to_dict()}


@router.get("/history")
async def payment_history(
    session: DbSession,
    current_user: CurrentUser,
    company: BillingCompany,
):
    rows = (
        await session.execute(
            select(Payment)
            .where(Payment.company_id == company.id)
            .order_by(Payment.created_at.desc())
        )
    ).scalars().all()
    return {
        "data": {
            "items": [
                {
                    "id": p.id,
                    "amount": float(p.amount),
                    "currency": p.currency,
                    "method": p.method,
                    "status": p.status.value if hasattr(p.status, "value") else p.status,
                    "reference": p.reference,
                    "paid_at": p.paid_at,
                    "created_at": p.created_at,
                    "meta": p.meta or {},
                }
                for p in rows
            ]
        }
    }