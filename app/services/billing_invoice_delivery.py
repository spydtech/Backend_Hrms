import logging

from app.services.billing_invoice_document import render_invoice_pdf
from app.services.google_mailer import send_billing_invoice

logger = logging.getLogger(__name__)


async def deliver_issued_invoice(invoice, company) -> dict:
    if not company.billing_email or not company.billing_email.strip():
        logger.warning("Invoice %s has no company billing email", invoice.id)
        return {"sent": False, "reason": "Company billing email is not configured"}
    try:
        pdf = render_invoice_pdf(invoice, company)
        result = await send_billing_invoice(company.billing_email.strip(), invoice.number, pdf)
    except Exception:
        logger.exception("Could not prepare or send invoice %s", invoice.id)
        return {"sent": False, "reason": "Invoice email could not be prepared or sent"}
    if not result.get("sent"):
        logger.warning("Invoice %s email delivery failed: %s", invoice.id, result)
        return {"sent": False, "reason": "Invoice email could not be sent"}
    return {"sent": True}
