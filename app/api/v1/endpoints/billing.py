# # app/api/v1/billing.py
# from decimal import Decimal

# from fastapi import APIRouter, Depends
# from pydantic import BaseModel, Field
# from sqlalchemy import select

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.core.config import settings
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import Invoice, InvoiceStatus, Subscription
# from app.services.payment_service import PaymentService
# from app.services.razorpay_service import RazorpayService

# router = APIRouter(prefix="/billing", tags=["billing"])


# class CreateOrderIn(BaseModel):
#     invoice_id: int


# class VerifyIn(BaseModel):
#     invoice_id: int
#     razorpay_order_id: str
#     razorpay_payment_id: str
#     razorpay_signature: str


# # ── List my company's invoices ─────────────────────────────
# @router.get("/invoices")
# async def my_invoices(
#     session: DbSession, user: CurrentUser, company: CurrentCompany,
#     status: str | None = None,
# ):
#     stmt = select(Invoice).where(Invoice.company_id == company.id)
#     if status:
#         stmt = stmt.where(Invoice.status == status)
#     stmt = stmt.order_by(Invoice.created_at.desc())
#     rows = (await session.execute(stmt)).scalars().all()

#     return {
#         "items": [
#             {
#                 "id": i.id,
#                 "number": i.number,
#                 "status": i.status.value if hasattr(i.status, "value") else i.status,
#                 "currency": i.currency,
#                 "total": float(i.total),
#                 "amount_paid": float(i.amount_paid),
#                 "issued_at": i.issued_at,
#                 "due_at": i.due_at,
#             }
#             for i in rows
#         ]
#     }


# # ── Current subscription ───────────────────────────────────
# @router.get("/subscription")
# async def my_subscription(
#     session: DbSession, user: CurrentUser, company: CurrentCompany,
# ):
#     sub = (
#         await session.execute(
#             select(Subscription).where(Subscription.company_id == company.id)
#         )
#     ).scalar_one_or_none()
#     if not sub:
#         return {"subscription": None}
#     return {
#         "subscription": {
#             "id": sub.id,
#             "plan_id": sub.plan_id,
#             "status": sub.status.value if hasattr(sub.status, "value") else sub.status,
#             "current_period_start": sub.current_period_start,
#             "current_period_end": sub.current_period_end,
#             "trial_ends_at": sub.trial_ends_at,
#         }
#     }


# # ── Create Razorpay order for an invoice ──────────────────
# @router.post("/razorpay/order")
# async def create_razorpay_order(
#     payload: CreateOrderIn,
#     session: DbSession, user: CurrentUser, company: CurrentCompany,
# ):
#     invoice = await session.get(Invoice, payload.invoice_id)
#     if not invoice or invoice.company_id != company.id:
#         raise NotFoundError("Invoice not found")
#     if invoice.status == InvoiceStatus.paid:
#         raise BadRequestError("Invoice already paid")

#     due = Decimal(invoice.total) - Decimal(invoice.amount_paid)
#     if due <= 0:
#         raise BadRequestError("Nothing left to pay")

#     order = RazorpayService().create_order(
#         amount_inr=float(due),
#         currency=invoice.currency,
#         notes={"invoice_id": invoice.id, "company_id": company.id},
#     )
#     return {
#         "order_id": order["id"],
#         "amount": order["amount"],
#         "currency": order["currency"],
#         "key_id": settings.RAZORPAY_KEY_ID,
#     }


# # ── Verify Razorpay signature and apply payment ───────────
# @router.post("/razorpay/verify")
# async def verify_razorpay_payment(
#     payload: VerifyIn,
#     session: DbSession, user: CurrentUser, company: CurrentCompany,
# ):
#     invoice = await session.get(Invoice, payload.invoice_id)
#     if not invoice or invoice.company_id != company.id:
#         raise NotFoundError("Invoice not found")

#     client = RazorpayService().client
#     try:
#         client.utility.verify_payment_signature({
#             "razorpay_order_id": payload.razorpay_order_id,
#             "razorpay_payment_id": payload.razorpay_payment_id,
#             "razorpay_signature": payload.razorpay_signature,
#         })
#     except Exception:
#         raise BadRequestError("Invalid Razorpay signature")

#     payment = await PaymentService(session).apply_successful_payment(
#         invoice_id=invoice.id,
#         razorpay_order_id=payload.razorpay_order_id,
#         razorpay_payment_id=payload.razorpay_payment_id,
#     )
#     await session.commit()
#     return {"ok": True, "payment_id": payment.id}







# # app/api/v1/billing.py
# from __future__ import annotations

# from decimal import Decimal

# from fastapi import APIRouter, Query
# from pydantic import BaseModel

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.core.config import settings
# from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
# from app.models.billing import (
#     CompanySubscription, Invoice, InvoiceStatus, Payment,
# )
# from app.models.user import UserRole
# from app.schemas.payment import VerifyPaymentRequest
# from app.services.payment_service import PaymentService
# from app.services.razorpay_service import RazorpayService

# router = APIRouter(prefix="/billing", tags=["billing"])


# class CreateOrderIn(BaseModel):
#     invoice_id: int


# class VerifyIn(VerifyPaymentRequest):
#     invoice_id: int


# # ── List my company's invoices ──────────────────────────────
# @router.get("/invoices")
# async def my_invoices(
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
#     status: str | None = None,
# ):
#     stmt = (
#         __import__("sqlalchemy").select(Invoice)
#         .where(Invoice.company_id == company.id)
#         .order_by(Invoice.created_at.desc())
#     )
#     if status:
#         stmt = stmt.where(Invoice.status == status)
#     rows = (await session.execute(stmt)).scalars().all()

#     return {
#         "items": [
#             {
#                 "id": i.id,
#                 "number": i.number,
#                 "status": i.status.value if hasattr(i.status, "value") else i.status,
#                 "currency": i.currency,
#                 "subtotal": float(i.subtotal),
#                 "tax": float(i.tax),
#                 "total": float(i.total),
#                 "amount_paid": float(i.amount_paid),
#                 "balance": float(Decimal(i.total) - Decimal(i.amount_paid)),
#                 "line_items": i.line_items or [],
#                 "issued_at": i.issued_at,
#                 "due_at": i.due_at,
#                 "paid_at": i.paid_at,
#             }
#             for i in rows
#         ]
#     }


# # ── Get one invoice (with line items for display) ──────────
# @router.get("/invoices/{invoice_id}")
# async def get_invoice(
#     invoice_id: int,
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
# ):
#     invoice = await session.get(Invoice, invoice_id)
#     if not invoice or invoice.company_id != company.id:
#         raise NotFoundError("Invoice not found")

#     return {
#         "invoice": {
#             "id": invoice.id,
#             "number": invoice.number,
#             "status": invoice.status.value,
#             "currency": invoice.currency,
#             "subtotal": float(invoice.subtotal),
#             "tax": float(invoice.tax),
#             "total": float(invoice.total),
#             "amount_paid": float(invoice.amount_paid),
#             "balance": float(Decimal(invoice.total) - Decimal(invoice.amount_paid)),
#             "line_items": invoice.line_items or [],
#             "issued_at": invoice.issued_at,
#             "due_at": invoice.due_at,
#             "paid_at": invoice.paid_at,
#             "notes": invoice.notes,
#         }
#     }


# # ── Current subscription ───────────────────────────────────
# @router.get("/subscription")
# async def my_subscription(
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
# ):
#     from sqlalchemy import select
#     sub = (
#         await session.execute(
#             select(CompanySubscription)
#             .where(CompanySubscription.company_id == company.id)
#             .order_by(CompanySubscription.id.desc())
#             .limit(1)
#         )
#     ).scalar_one_or_none()
#     if not sub:
#         return {"subscription": None}
#     return {
#         "subscription": {
#             "id": sub.id,
#             "plan_id": sub.plan_id,
#             "status": sub.status.value if hasattr(sub.status, "value") else sub.status,
#             "current_period_start": sub.current_period_start,
#             "current_period_end": sub.current_period_end,
#             "trial_ends_at": sub.trial_ends_at,
#             "billed_seats": sub.billed_seats,
#             "selected_services": sub.selected_services or [],
#             "cancel_at_period_end": sub.cancel_at_period_end,
#         }
#     }


# # ── Create Razorpay order for a specific invoice ───────────
# @router.post("/razorpay/order")
# async def create_razorpay_order(
#     payload: CreateOrderIn,
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
# ):
#     invoice = await session.get(Invoice, payload.invoice_id)
#     if not invoice or invoice.company_id != company.id:
#         raise NotFoundError("Invoice not found")
#     if invoice.status == InvoiceStatus.paid:
#         raise BadRequestError("Invoice already paid")
#     if invoice.status == InvoiceStatus.void:
#         raise BadRequestError("Invoice is void")

#     due = Decimal(invoice.total) - Decimal(invoice.amount_paid)
#     if due <= 0:
#         raise BadRequestError("Nothing left to pay")

#     order = RazorpayService().create_order(
#         amount_inr=float(due),
#         currency=invoice.currency,
#         notes={
#             "invoice_id": str(invoice.id),
#             "company_id": str(company.id),
#         },
#     )
#     return {
#         "order_id": order["id"],
#         "amount": order["amount"],
#         "currency": order["currency"],
#         "key_id": settings.RAZORPAY_KEY_ID,
#         "invoice_id": invoice.id,
#         "invoice_number": invoice.number,
#     }


# # ── Verify Razorpay signature and apply payment ────────────
# @router.post("/razorpay/verify")
# async def verify_razorpay_payment(
#     payload: VerifyIn,
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
# ):
#     invoice = await session.get(Invoice, payload.invoice_id)
#     if not invoice or invoice.company_id != company.id:
#         raise NotFoundError("Invoice not found")

#     rz = RazorpayService()
#     if not rz.verify_payment_signature(
#         payload.razorpay_order_id,
#         payload.razorpay_payment_id,
#         payload.razorpay_signature,
#     ):
#         raise BadRequestError("Invalid Razorpay signature")

#     payment = await PaymentService(session).apply_successful_payment(
#         invoice_id=invoice.id,
#         razorpay_order_id=payload.razorpay_order_id,
#         razorpay_payment_id=payload.razorpay_payment_id,
#         razorpay_signature=payload.razorpay_signature,
#         metadata={"source": "verify"},
#     )
#     await session.commit()
#     return {
#         "ok": True,
#         "payment_id": payment.id,
#         "invoice_status": invoice.status.value,
#         "amount_paid": float(invoice.amount_paid),
#     }




# # app/api/v1/billing.py
# from __future__ import annotations

# from decimal import Decimal

# from fastapi import APIRouter, Query
# from pydantic import BaseModel
# from sqlalchemy import select

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.core.config import settings
# from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
# from app.models.billing import (
#     CompanySubscription,
#     Invoice,
#     InvoiceStatus,
#     Payment,
# )
# from app.models.user import UserRole
# from app.schemas.payment import VerifyPaymentRequest
# from app.services.payment_service import PaymentService
# from app.services.razorpay_service import RazorpayService

# router = APIRouter(prefix="/billing", tags=["billing"])


# class CreateOrderIn(BaseModel):
#     invoice_id: int


# class VerifyIn(VerifyPaymentRequest):
#     invoice_id: int


# # ── List my company's invoices ──────────────────────────────
# @router.get("/invoices")
# async def my_invoices(
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
#     status: str | None = None,
# ):
#     # ✅ Invoice has no 'created_at' — order by 'issued_at'
#     stmt = (
#         select(Invoice)
#         .where(Invoice.company_id == company.id)
#         .order_by(Invoice.issued_at.desc())
#     )
#     if status:
#         stmt = stmt.where(Invoice.status == status)
#     rows = (await session.execute(stmt)).scalars().all()

#     return {
#         "items": [
#             {
#                 "id": i.id,
#                 "number": i.number,
#                 "status": i.status.value if hasattr(i.status, "value") else i.status,
#                 "currency": i.currency,
#                 "subtotal": float(i.subtotal),
#                 "tax": float(i.tax),
#                 "total": float(i.total),
#                 "amount_paid": float(i.amount_paid),
#                 "balance": float(Decimal(i.total) - Decimal(i.amount_paid)),
#                 "line_items": i.line_items or [],
#                 "issued_at": i.issued_at,
#                 "due_at": i.due_at,
#                 "paid_at": i.paid_at,
#             }
#             for i in rows
#         ]
#     }


# # ── Get one invoice (with line items for display) ──────────
# @router.get("/invoices/{invoice_id}")
# async def get_invoice(
#     invoice_id: int,
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
# ):
#     invoice = await session.get(Invoice, invoice_id)
#     if not invoice or invoice.company_id != company.id:
#         raise NotFoundError("Invoice not found")

#     return {
#         "invoice": {
#             "id": invoice.id,
#             "number": invoice.number,
#             "status": invoice.status.value,
#             "currency": invoice.currency,
#             "subtotal": float(invoice.subtotal),
#             "tax": float(invoice.tax),
#             "total": float(invoice.total),
#             "amount_paid": float(invoice.amount_paid),
#             "balance": float(Decimal(invoice.total) - Decimal(invoice.amount_paid)),
#             "line_items": invoice.line_items or [],
#             "issued_at": invoice.issued_at,
#             "due_at": invoice.due_at,
#             "paid_at": invoice.paid_at,
#             "notes": invoice.notes,
#         }
#     }


# # ── Current subscription ───────────────────────────────────
# @router.get("/subscription")
# async def my_subscription(
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
# ):
#     sub = (
#         await session.execute(
#             select(CompanySubscription)
#             .where(CompanySubscription.company_id == company.id)
#             .order_by(CompanySubscription.id.desc())
#             .limit(1)
#         )
#     ).scalar_one_or_none()
#     if not sub:
#         return {"subscription": None}
#     return {
#         "subscription": {
#             "id": sub.id,
#             "plan_id": sub.plan_id,
#             "status": sub.status.value if hasattr(sub.status, "value") else sub.status,
#             "current_period_start": sub.current_period_start,
#             "current_period_end": sub.current_period_end,
#             "trial_ends_at": sub.trial_ends_at,
#             "billed_seats": sub.billed_seats,
#             "selected_services": sub.selected_services or [],
#             "cancel_at_period_end": sub.cancel_at_period_end,
#         }
#     }


# # ── Create Razorpay order for a specific invoice ───────────
# @router.post("/razorpay/order")
# async def create_razorpay_order(
#     payload: CreateOrderIn,
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
# ):
#     invoice = await session.get(Invoice, payload.invoice_id)
#     if not invoice or invoice.company_id != company.id:
#         raise NotFoundError("Invoice not found")
#     if invoice.status == InvoiceStatus.paid:
#         raise BadRequestError("Invoice already paid")
#     if invoice.status == InvoiceStatus.void:
#         raise BadRequestError("Invoice is void")

#     due = Decimal(invoice.total) - Decimal(invoice.amount_paid)
#     if due <= 0:
#         raise BadRequestError("Nothing left to pay")

#     order = RazorpayService().create_order(
#         amount_inr=float(due),
#         currency=invoice.currency,
#         notes={
#             "invoice_id": str(invoice.id),
#             "company_id": str(company.id),
#         },
#     )
#     return {
#         "order_id": order["id"],
#         "amount": order["amount"],
#         "currency": order["currency"],
#         "key_id": settings.RAZORPAY_KEY_ID,
#         "invoice_id": invoice.id,
#         "invoice_number": invoice.number,
#     }


# # ── Verify Razorpay signature and apply payment ────────────
# @router.post("/razorpay/verify")
# async def verify_razorpay_payment(
#     payload: VerifyIn,
#     session: DbSession,
#     user: CurrentUser,
#     company: CurrentCompany,
# ):
#     invoice = await session.get(Invoice, payload.invoice_id)
#     if not invoice or invoice.company_id != company.id:
#         raise NotFoundError("Invoice not found")

#     rz = RazorpayService()
#     if not rz.verify_payment_signature(
#         payload.razorpay_order_id,
#         payload.razorpay_payment_id,
#         payload.razorpay_signature,
#     ):
#         raise BadRequestError("Invalid Razorpay signature")

#     payment = await PaymentService(session).apply_successful_payment(
#         invoice_id=invoice.id,
#         razorpay_order_id=payload.razorpay_order_id,
#         razorpay_payment_id=payload.razorpay_payment_id,
#         razorpay_signature=payload.razorpay_signature,
#         metadata={"source": "verify"},
#     )
#     await session.commit()
#     return {
#         "ok": True,
#         "payment_id": payment.id,
#         "invoice_status": invoice.status.value,
#         "amount_paid": float(invoice.amount_paid),
#     }






# app/api/v1/billing.py
from __future__ import annotations

from decimal import Decimal

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select

from app.api.deps import BillingCompany, CurrentUser, DbSession
from app.core.config import settings
from app.exceptions import BadRequestError, NotFoundError
from app.models.billing import (
    CompanySubscription, Invoice, InvoiceStatus,
)
from app.schemas.payment import VerifyPaymentRequest
from app.services.payment_service import PaymentService
from app.services.razorpay_service import RazorpayService
from app.services.billing_invoice_document import render_invoice_pdf
from app.services.google_mailer import send_billing_invoice
from app.services.tenant_access import is_payment_admin
from app.models.user import UserRole

router = APIRouter(prefix="/billing", tags=["billing"])


async def _invoice_for_delivery(session, user, company, invoice_id):
    if user.role != UserRole.super_admin and not is_payment_admin(user.role):
        raise HTTPException(status_code=403, detail="Only billing administrators can access invoices")
    invoice = await session.get(Invoice, invoice_id)
    if not invoice or invoice.company_id != company.id:
        raise NotFoundError("Invoice not found")
    return invoice


@router.get("/invoices/{invoice_id}/download")
async def download_invoice(invoice_id: int, session: DbSession, user: CurrentUser, company: BillingCompany):
    invoice = await _invoice_for_delivery(session, user, company, invoice_id)
    return Response(
        content=render_invoice_pdf(invoice, company), media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="invoice-{invoice.id}.pdf"',
                 "Cache-Control": "private, no-store"},
    )


@router.post("/invoices/{invoice_id}/email")
async def email_invoice(invoice_id: int, session: DbSession, user: CurrentUser, company: BillingCompany):
    invoice = await _invoice_for_delivery(session, user, company, invoice_id)
    if not company.billing_email or not company.billing_email.strip():
        raise HTTPException(status_code=400, detail="Company billing email is not configured")
    result = await send_billing_invoice(company.billing_email.strip(), invoice.number,
                                        render_invoice_pdf(invoice, company))
    if not result.get("sent"):
        raise HTTPException(status_code=503, detail="Invoice email could not be sent. Check email configuration and server logs.")
    return {"sent": True, "recipient": company.billing_email.strip()}


class CreateOrderIn(BaseModel):
    invoice_id: int


class VerifyIn(VerifyPaymentRequest):
    invoice_id: int


@router.get("/invoices")
async def my_invoices(
    session: DbSession,
    user: CurrentUser,
    company: BillingCompany,
):
    stmt = (
        select(Invoice)
        .where(Invoice.company_id == company.id)
        .order_by(Invoice.issued_at.desc())
    )
    rows = (await session.execute(stmt)).scalars().all()
    return {
        "items": [
            {
                "id": i.id,
                "number": i.number,
                "status": i.status.value if hasattr(i.status, "value") else i.status,
                "currency": i.currency,
                "subtotal": float(i.subtotal),
                "tax": float(i.tax),
                "total": float(i.total),
                "amount_paid": float(i.amount_paid),
                "balance": float(Decimal(i.total) - Decimal(i.amount_paid)),
                "line_items": i.line_items or [],
                "issued_at": i.issued_at,
                "due_at": i.due_at,
                "paid_at": i.paid_at,
            }
            for i in rows
        ]
    }


@router.get("/invoices/{invoice_id}")
async def get_invoice(
    invoice_id: int,
    session: DbSession,
    user: CurrentUser,
    company: BillingCompany,
):
    invoice = await session.get(Invoice, invoice_id)
    if not invoice or invoice.company_id != company.id:
        raise NotFoundError("Invoice not found")
    return {
        "invoice": {
            "id": invoice.id,
            "number": invoice.number,
            "status": invoice.status.value,
            "currency": invoice.currency,
            "subtotal": float(invoice.subtotal),
            "tax": float(invoice.tax),
            "total": float(invoice.total),
            "amount_paid": float(invoice.amount_paid),
            "balance": float(Decimal(invoice.total) - Decimal(invoice.amount_paid)),
            "line_items": invoice.line_items or [],
            "issued_at": invoice.issued_at,
            "due_at": invoice.due_at,
            "paid_at": invoice.paid_at,
            "notes": invoice.notes,
        }
    }


@router.get("/subscription")
async def my_subscription(
    session: DbSession,
    user: CurrentUser,
    company: BillingCompany,
):
    sub = (
        await session.execute(
            select(CompanySubscription)
            .where(CompanySubscription.company_id == company.id)
            .order_by(CompanySubscription.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if not sub:
        return {"subscription": None}
    return {
        "subscription": {
            "id": sub.id,
            "plan_id": sub.plan_id,
            "status": sub.status.value if hasattr(sub.status, "value") else sub.status,
            "current_period_start": sub.current_period_start,
            "current_period_end": sub.current_period_end,
            "next_renewal_at": sub.next_renewal_at,
            "auto_renew": sub.auto_renew,
            "trial_ends_at": sub.trial_ends_at,
            "billed_seats": sub.billed_seats,
            "selected_services": sub.selected_services or [],
            "cancel_at_period_end": sub.cancel_at_period_end,
        }
    }


@router.post("/razorpay/order")
async def create_razorpay_order(
    payload: CreateOrderIn,
    session: DbSession,
    user: CurrentUser,
    company: BillingCompany,
):
    invoice = await session.get(Invoice, payload.invoice_id)
    if not invoice or invoice.company_id != company.id:
        raise NotFoundError("Invoice not found")
    if invoice.status == InvoiceStatus.paid:
        raise BadRequestError("Invoice already paid")
    if invoice.status == InvoiceStatus.void:
        raise BadRequestError("Invoice is void")

    due = Decimal(invoice.total) - Decimal(invoice.amount_paid)
    if due <= 0:
        raise BadRequestError("Nothing left to pay")

    order = RazorpayService().create_order(
        amount_inr=float(due),
        currency=invoice.currency,
        notes={
            "invoice_id": str(invoice.id),
            "company_id": str(company.id),
        },
    )
    return {
        "order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "key_id": settings.RAZORPAY_KEY_ID,
        "invoice_id": invoice.id,
        "invoice_number": invoice.number,
    }


@router.post("/razorpay/verify")
async def verify_razorpay_payment(
    payload: VerifyIn,
    session: DbSession,
    user: CurrentUser,
    company: BillingCompany,
):
    invoice = await session.get(Invoice, payload.invoice_id)
    if not invoice or invoice.company_id != company.id:
        raise NotFoundError("Invoice not found")

    rz = RazorpayService()
    if not rz.verify_payment_signature(
        payload.razorpay_order_id, payload.razorpay_payment_id, payload.razorpay_signature,
    ):
        raise BadRequestError("Invalid Razorpay signature")

    due = Decimal(invoice.total) - Decimal(invoice.amount_paid)
    if due <= 0 or invoice.status in (InvoiceStatus.paid, InvoiceStatus.void):
        raise BadRequestError("Invoice has no payable balance")

    order = rz.fetch_order(payload.razorpay_order_id)
    payment_details = rz.fetch_payment(payload.razorpay_payment_id)
    expected_amount = int(due * 100)
    notes = order.get("notes") or {}
    if (
        str(notes.get("invoice_id")) != str(invoice.id)
        or str(notes.get("company_id")) != str(company.id)
        or order.get("currency") != invoice.currency
        or int(order.get("amount") or 0) != expected_amount
    ):
        raise BadRequestError("Razorpay order does not match this invoice")
    if (
        payment_details.get("order_id") != payload.razorpay_order_id
        or payment_details.get("status") != "captured"
        or int(payment_details.get("amount") or 0) != expected_amount
        or payment_details.get("currency") != invoice.currency
    ):
        raise BadRequestError("Captured Razorpay payment does not match this invoice")

    payment = await PaymentService(session).apply_successful_payment(
        invoice_id=invoice.id,
        razorpay_order_id=payload.razorpay_order_id,
        razorpay_payment_id=payload.razorpay_payment_id,
        razorpay_signature=payload.razorpay_signature,
        metadata={"source": "verify"},
    )
    invoice = await session.get(Invoice, invoice.id)
    if invoice and invoice.status == InvoiceStatus.paid:
        company.is_active = True
    await session.commit()
    return {
        "ok": True,
        "payment_id": payment.id,
        "invoice_status": invoice.status.value,
        "amount_paid": float(invoice.amount_paid),
    }