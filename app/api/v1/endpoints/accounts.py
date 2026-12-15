from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models.accounts import AccountExpense, AccountInvoice, AccountPayment
from app.models.user import UserRole

router = APIRouter(prefix="/accounts", tags=["Accounts"])
Money = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2, allow_inf_nan=False)]
Name = Annotated[str, Field(min_length=1, max_length=150)]


class InvoiceIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    number: Annotated[str, Field(min_length=1, max_length=80)]
    client: Name
    issued_on: date
    due_on: date
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")]
    amount: Money

    @model_validator(mode="after")
    def dates_valid(self):
        if self.due_on < self.issued_on:
            raise ValueError("Due date cannot precede issue date")
        return self


class PaymentIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    invoice_id: int = Field(gt=0)
    paid_on: date
    amount: Money
    method: Annotated[str, Field(min_length=1, max_length=80)]
    reference: Annotated[str | None, Field(max_length=150)] = None


class ExpenseIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    description: Annotated[str, Field(min_length=1, max_length=200)]
    vendor: Name
    incurred_on: date
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")]
    amount: Money
    status: Literal["pending", "approved", "rejected", "paid"]


def _authorize(user):
    if user.role not in {UserRole.super_admin, UserRole.company_admin, UserRole.admin, UserRole.hr_admin}:
        raise ForbiddenError("Only company administrators can manage accounts")


def _invoice_data(invoice, paid):
    balance = invoice.amount - paid
    return {"id": invoice.id, "number": invoice.number, "client": invoice.client,
            "issued_on": invoice.issued_on, "due_on": invoice.due_on,
            "currency": invoice.currency, "amount": invoice.amount, "paid": paid,
            "balance": balance, "status": "paid" if balance == 0 else "partial" if paid else "unpaid"}


@router.get("/invoices")
async def list_invoices(session: DbSession, user: CurrentUser, company: CurrentCompany):
    _authorize(user)
    paid = (select(AccountPayment.invoice_id, func.sum(AccountPayment.amount).label("total"))
            .where(AccountPayment.company_id == company.id).group_by(AccountPayment.invoice_id).subquery())
    rows = (await session.execute(select(AccountInvoice, paid.c.total)
            .outerjoin(paid, paid.c.invoice_id == AccountInvoice.id)
            .where(AccountInvoice.company_id == company.id)
            .order_by(AccountInvoice.issued_on.desc(), AccountInvoice.id.desc()))).all()
    return {"items": [_invoice_data(invoice, amount or Decimal("0")) for invoice, amount in rows]}


@router.post("/invoices", status_code=201)
async def create_invoice(payload: InvoiceIn, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _authorize(user)
    invoice = AccountInvoice(company_id=company.id, **payload.model_dump())
    session.add(invoice)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        if (getattr(exc.orig, "args", ()) and exc.orig.args[0] == 1062) or (
            "UNIQUE constraint failed: account_invoices.company_id, account_invoices.number" in str(exc.orig)
        ):
            raise ConflictError("Invoice number already exists for this company") from exc
        raise
    await session.refresh(invoice)
    return _invoice_data(invoice, Decimal("0"))


@router.get("/payments")
async def list_payments(session: DbSession, user: CurrentUser, company: CurrentCompany):
    _authorize(user)
    rows = (await session.execute(select(AccountPayment, AccountInvoice)
            .join(AccountInvoice, AccountInvoice.id == AccountPayment.invoice_id)
            .where(AccountPayment.company_id == company.id, AccountInvoice.company_id == company.id)
            .order_by(AccountPayment.paid_on.desc(), AccountPayment.id.desc()))).all()
    return {"items": [{"id": p.id, "invoice_id": p.invoice_id, "invoice_number": i.number,
                        "client": i.client, "paid_on": p.paid_on, "amount": p.amount,
                        "currency": i.currency, "method": p.method, "reference": p.reference}
                       for p, i in rows]}


@router.post("/payments", status_code=201)
async def create_payment(payload: PaymentIn, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _authorize(user)
    invoice = (await session.execute(select(AccountInvoice).where(
        AccountInvoice.id == payload.invoice_id, AccountInvoice.company_id == company.id
    ).with_for_update())).scalar_one_or_none()
    if not invoice:
        raise NotFoundError("Invoice not found")
    payments = (await session.execute(select(AccountPayment.amount).where(
        AccountPayment.invoice_id == invoice.id, AccountPayment.company_id == company.id
    ).with_for_update())).scalars().all()
    paid = sum(payments, Decimal("0"))
    if payload.paid_on < invoice.issued_on:
        raise BadRequestError("Payment date cannot precede invoice date")
    if payload.amount > invoice.amount - paid:
        raise BadRequestError("Payment exceeds invoice balance")
    payment = AccountPayment(company_id=company.id, **payload.model_dump())
    session.add(payment)
    await session.commit()
    await session.refresh(payment)
    return {"id": payment.id, "invoice_id": invoice.id}


@router.get("/expenses")
async def list_expenses(session: DbSession, user: CurrentUser, company: CurrentCompany):
    _authorize(user)
    rows = (await session.execute(select(AccountExpense).where(
        AccountExpense.company_id == company.id
    ).order_by(AccountExpense.incurred_on.desc(), AccountExpense.id.desc()))).scalars().all()
    return {"items": [{"id": e.id, "description": e.description, "vendor": e.vendor,
                        "incurred_on": e.incurred_on, "currency": e.currency,
                        "amount": e.amount, "status": e.status} for e in rows]}


@router.post("/expenses", status_code=201)
async def create_expense(payload: ExpenseIn, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _authorize(user)
    expense = AccountExpense(company_id=company.id, **payload.model_dump())
    session.add(expense)
    await session.commit()
    await session.refresh(expense)
    return {"id": expense.id}
