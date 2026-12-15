import asyncio
from datetime import datetime
from decimal import Decimal
from email import message_from_string
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from pypdf import PdfReader

from app.api.v1.endpoints import billing, platform
from app.exceptions import NotFoundError
from app.models.user import UserRole
from app.services import google_mailer
from app.services import billing_invoice_delivery


@pytest.fixture
def invoice():
    return SimpleNamespace(
        id=42, company_id=1, number="INV-TEST-42", status="open", currency="INR",
        subtotal=Decimal("100.00"), tax=Decimal("18.00"), total=Decimal("118.00"),
        amount_paid=Decimal("20.00"), issued_at=datetime(2026, 1, 1), due_at=None,
        line_items=[{"label": "Plan & service", "amount": 100}], notes=None,
    )


@pytest.mark.asyncio
async def test_download_pdf_and_isolation(invoice):
    session = SimpleNamespace(get=AsyncMock(return_value=invoice))
    company = SimpleNamespace(id=1, name="Test company", legal_name=None)
    admin = SimpleNamespace(role=UserRole.company_admin)
    response = await billing.download_invoice(42, session, admin, company)
    assert response.media_type == "application/pdf"
    text = "".join(page.extract_text() for page in PdfReader(BytesIO(response.body)).pages)
    for expected in ("INV-TEST-42", "Test company", "Plan & service", "118.00", "98.00"):
        assert expected in text
    with pytest.raises(NotFoundError):
        await billing.download_invoice(42, session, admin, SimpleNamespace(id=2))
    with pytest.raises(HTTPException) as exc:
        await billing.download_invoice(42, session, SimpleNamespace(role=UserRole.employee), company)
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_email_only_to_company_billing_address_and_errors(invoice, monkeypatch):
    session = SimpleNamespace(get=AsyncMock(return_value=invoice))
    company = SimpleNamespace(id=1, name="Test", legal_name=None, billing_email="billing@example.test")
    admin = SimpleNamespace(role=UserRole.admin)
    send = AsyncMock(return_value={"sent": True})
    monkeypatch.setattr(billing, "send_billing_invoice", send)
    assert (await billing.email_invoice(42, session, admin, company))["sent"]
    assert send.await_args.args[0] == company.billing_email
    assert send.await_args.args[2].startswith(b"%PDF")
    send.return_value = {"sent": False, "reason": "smtp not configured"}
    with pytest.raises(HTTPException) as exc:
        await billing.email_invoice(42, session, admin, company)
    assert exc.value.status_code == 503
    company.billing_email = None
    with pytest.raises(HTTPException) as exc:
        await billing.email_invoice(42, session, admin, company)
    assert exc.value.status_code == 400
    assert send.await_count == 2


def test_smtp_message_contains_pdf_attachment(monkeypatch):
    sent = {}

    class FakeSMTP:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def ehlo(self):
            pass

        def starttls(self):
            pass

        def login(self, *args):
            pass

        def sendmail(self, sender, recipients, message):
            sent["message"] = message_from_string(message)
            sent["recipients"] = recipients

    monkeypatch.setattr(google_mailer.settings, "ENABLE_AUTO_EMAIL", True)
    monkeypatch.setattr(google_mailer.settings, "SMTP_HOST", "smtp.example.test")
    monkeypatch.setattr(google_mailer.settings, "SMTP_USER", "user")
    monkeypatch.setattr(google_mailer.settings, "SMTP_PASSWORD", "test")
    monkeypatch.setattr(google_mailer.smtplib, "SMTP", FakeSMTP)
    result = google_mailer._send_sync("billing@example.test", "Invoice", "Attached",
                                      ("invoice.pdf", b"%PDF-test"))
    assert result == {"sent": True}
    assert sent["recipients"] == ["billing@example.test"]
    attachments = [part for part in sent["message"].walk() if part.get_filename()]
    assert len(attachments) == 1
    assert attachments[0].get_filename() == "invoice.pdf"
    assert attachments[0].get_payload(decode=True) == b"%PDF-test"


@pytest.mark.asyncio
async def test_automatic_delivery_reports_failure(invoice, monkeypatch):
    company = SimpleNamespace(id=1, name="Test", legal_name=None, billing_email="billing@example.test")
    send = AsyncMock(return_value={"sent": False, "reason": "disabled"})
    monkeypatch.setattr(billing_invoice_delivery, "send_billing_invoice", send)
    result = await billing_invoice_delivery.deliver_issued_invoice(invoice, company)
    assert result["sent"] is False
    assert send.await_args.args[0] == company.billing_email
    assert send.await_args.args[2].startswith(b"%PDF")
    company.billing_email = None
    result = await billing_invoice_delivery.deliver_issued_invoice(invoice, company)
    assert result["sent"] is False
    assert send.await_count == 1


@pytest.mark.asyncio
async def test_platform_invoice_is_committed_before_email(invoice, monkeypatch):
    invoice.status = SimpleNamespace(value="open")
    invoice.subscription_id = 4
    company = SimpleNamespace(id=1, billing_email="billing@example.test")
    session = SimpleNamespace(get=AsyncMock(return_value=company), commit=AsyncMock())
    service = SimpleNamespace(generate_invoice=AsyncMock(return_value=invoice))

    async def deliver(saved_invoice, saved_company):
        assert session.commit.await_count == 1
        assert saved_invoice is invoice and saved_company is company
        return {"sent": False, "reason": "Invoice email could not be sent"}

    monkeypatch.setattr(platform, "deliver_issued_invoice", deliver)
    result = await platform.generate_company_invoice(1, None, service, session)
    assert result["data"]["invoice_email"]["sent"] is False


@pytest.mark.asyncio
async def test_renewal_loop_calls_renewal_job(monkeypatch):
    from app.api.jobs import billing_renewal
    from app.main import _billing_renewal_loop

    job = AsyncMock(side_effect=asyncio.CancelledError)
    monkeypatch.setattr(billing_renewal, "renew_due_subscriptions", job)
    with pytest.raises(asyncio.CancelledError):
        await _billing_renewal_loop()
    job.assert_awaited_once()
