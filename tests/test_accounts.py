from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError
from sqlalchemy import text
from sqlalchemy.dialects import mysql
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.v1.endpoints import accounts
from app.api.deps import get_current_company, get_current_user, get_db
from app.exceptions import register_exception_handlers
from app.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models.user import UserRole


@pytest.mark.asyncio
async def test_account_records_tenant_isolation_and_balance():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.execute(text("CREATE TABLE account_invoices (id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL, number TEXT NOT NULL, client TEXT NOT NULL, issued_on DATE NOT NULL, due_on DATE NOT NULL, currency TEXT NOT NULL, amount NUMERIC NOT NULL, UNIQUE(company_id, number))"))
            await conn.execute(text("CREATE TABLE account_payments (id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL, invoice_id INTEGER NOT NULL, paid_on DATE NOT NULL, amount NUMERIC NOT NULL, method TEXT NOT NULL, reference TEXT)"))
            await conn.execute(text("CREATE TABLE account_expenses (id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL, description TEXT NOT NULL, vendor TEXT NOT NULL, incurred_on DATE NOT NULL, currency TEXT NOT NULL, amount NUMERIC NOT NULL, status TEXT NOT NULL)"))
        factory = async_sessionmaker(engine, expire_on_commit=False)
        admin = SimpleNamespace(role=UserRole.company_admin)
        employee = SimpleNamespace(role=UserRole.employee)
        one, two = SimpleNamespace(id=1), SimpleNamespace(id=2)
        invoice = accounts.InvoiceIn(number="A-1", client="Client", issued_on=date(2026, 1, 1),
                                     due_on=date(2026, 1, 10), currency="INR", amount="100.00")
        async with factory() as session:
            result = await accounts.create_invoice(invoice, session, admin, one)
            invoice_id = result["id"]
            await accounts.create_invoice(invoice, session, admin, two)
            with pytest.raises(ConflictError):
                await accounts.create_invoice(invoice, session, admin, one)
            payment = accounts.PaymentIn(invoice_id=invoice_id, paid_on=date(2026, 1, 2),
                                         amount="40.00", method="Bank")
            with pytest.raises(NotFoundError):
                await accounts.create_payment(payment, session, admin, two)
            await accounts.create_payment(payment, session, admin, one)
            row = (await accounts.list_invoices(session, admin, one))["items"][0]
            assert row["balance"] == 60 and row["status"] == "partial"
            assert (await accounts.list_invoices(session, admin, two))["items"][0]["balance"] == 100
            assert not (await accounts.list_payments(session, admin, two))["items"]
            with pytest.raises(BadRequestError):
                await accounts.create_payment(payment.model_copy(update={"amount": Decimal("61")}), session, admin, one)
            await accounts.create_payment(payment.model_copy(update={"amount": Decimal("60")}), session, admin, one)
            assert (await accounts.list_invoices(session, admin, one))["items"][0]["status"] == "paid"
            expense = accounts.ExpenseIn(description="Supplies", vendor="Vendor", incurred_on=date(2026, 1, 1),
                                         currency="INR", amount="50", status="pending")
            await accounts.create_expense(expense, session, admin, one)
            assert len((await accounts.list_expenses(session, admin, one))["items"]) == 1
            assert not (await accounts.list_expenses(session, admin, two))["items"]
            with pytest.raises(ForbiddenError):
                await accounts.list_expenses(session, employee, one)
    finally:
        await engine.dispose()


def test_invoice_rejects_bad_dates_and_amount():
    with pytest.raises(ValidationError):
        accounts.InvoiceIn(number="A", client="Test", issued_on=date(2026, 2, 1),
                           due_on=date(2026, 1, 1), currency="INR", amount="1")
    with pytest.raises(ValidationError):
        accounts.ExpenseIn(description="X", vendor="V", incurred_on=date(2026, 1, 1),
                           currency="INR", amount="-1", status="paid")


@pytest.mark.asyncio
async def test_http_permissions_and_validation():
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(accounts.router, prefix="/api/v1")
    app.dependency_overrides[get_db] = lambda: None
    app.dependency_overrides[get_current_company] = lambda: SimpleNamespace(id=1)
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role=UserRole.employee)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/accounts/invoices")
        assert response.status_code == 403
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role=UserRole.admin)
        response = await client.post("/api/v1/accounts/invoices", json={
            "number": "X", "client": "Test", "issued_on": "2026-01-02",
            "due_on": "2026-01-01", "currency": "INR", "amount": "12.00",
        })
        assert response.status_code == 422


@pytest.mark.asyncio
async def test_payment_uses_current_locking_reads():
    invoice = SimpleNamespace(id=1, amount=Decimal("100"), issued_on=date(2026, 1, 1))
    invoice_result = MagicMock()
    invoice_result.scalar_one_or_none.return_value = invoice
    payment_result = MagicMock()
    payment_result.scalars.return_value.all.return_value = [Decimal("80")]
    session = SimpleNamespace(execute=AsyncMock(side_effect=[invoice_result, payment_result]))
    payload = accounts.PaymentIn(invoice_id=1, paid_on=date(2026, 1, 2), amount="30", method="Bank")
    with pytest.raises(BadRequestError):
        await accounts.create_payment(payload, session, SimpleNamespace(role=UserRole.admin), SimpleNamespace(id=1))
    statements = [call.args[0] for call in session.execute.await_args_list]
    assert all("FOR UPDATE" in str(statement.compile(dialect=mysql.dialect())) for statement in statements)
