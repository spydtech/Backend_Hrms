# app/services/google_mailer.py
import asyncio
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.mime.text import MIMEText
from email.utils import formataddr

from app.core.config import settings
from app.services import ai_message_generator as ai

logger = logging.getLogger(__name__)


def _configured() -> bool:
    return bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD)


def _send_sync(to_email: str, subject: str, body: str, attachment: tuple[str, bytes] | None = None) -> dict:
    """
    Blocking SMTP send. MUST be called via asyncio.to_thread — never
    directly from the event loop.
    """
    if not settings.ENABLE_AUTO_EMAIL:
        return {"sent": False, "reason": "disabled"}

    if not _configured():
        logger.info("[email] SMTP not configured — would send to %s: %s", to_email, subject)
        return {"sent": False, "reason": "smtp not configured"}

    try:
        msg = MIMEMultipart("mixed")
        msg["Subject"] = subject
        msg["From"] = formataddr((settings.SMTP_FROM_NAME, settings.SMTP_FROM_EMAIL))
        msg["To"] = to_email
        content = MIMEMultipart("alternative")
        content.attach(MIMEText(body, "plain"))

        html_body = (
            "<div style='font-family:system-ui,Arial,sans-serif;"
            "max-width:560px;line-height:1.6;color:#111'>"
            + body.replace("&", "&amp;").replace("<", "&lt;").replace("\n", "<br/>")
            + "</div>"
        )
        content.attach(MIMEText(html_body, "html"))
        msg.attach(content)
        if attachment:
            part = MIMEApplication(attachment[1], _subtype="pdf")
            part.add_header("Content-Disposition", "attachment", filename=attachment[0])
            msg.attach(part)

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as s:
            s.ehlo()
            s.starttls()
            s.ehlo()
            s.login(settings.SMTP_USER, settings.SMTP_PASSWORD.replace(" ", ""))
            s.sendmail(settings.SMTP_FROM_EMAIL, [to_email], msg.as_string())

        logger.info("[email] sent to %s: %s", to_email, subject)
        return {"sent": True}

    except Exception as exc:
        logger.warning("[email] failed to %s: %s", to_email, exc)
        return {"sent": False, "error": str(exc)}


async def _send(to_email: str, subject: str, body: str, attachment: tuple[str, bytes] | None = None) -> dict:
    """Async wrapper — never blocks the loop, never raises."""
    try:
        return await asyncio.to_thread(_send_sync, to_email, subject, body, attachment)
    except Exception as exc:
        logger.exception("[email] unexpected failure for %s", to_email)
        return {"sent": False, "error": str(exc)}


async def send_billing_notice(to_email: str, subject: str, body: str) -> dict:
    """Deliver an account billing notice when outbound SMTP is configured."""
    return await _send(to_email, subject, body)


async def send_billing_invoice(to_email: str, number: str, pdf: bytes) -> dict:
    return await _send(to_email, f"Subscription invoice {number}",
                       "Please find your subscription invoice attached.",
                       (f"invoice-{number}.pdf", pdf))


# ─────────────── Public senders (called from services / endpoints) ───────────────
async def send_application_received(candidate, job) -> dict:
    try:
        body = await ai.generate_application_received(candidate, job)
        return await _send(
            candidate.email,
            f"We received your application — {job.title}",
            body,
        )
    except Exception as exc:
        logger.exception("[email] application-received crashed")
        return {"sent": False, "error": str(exc)}


async def send_interview_scheduled(candidate, job, interview, interviewer_name=None) -> dict:
    try:
        when_str = interview.scheduled_at.strftime("%d %b %Y, %I:%M %p")
        body = await ai.generate_interview_scheduled(
            candidate, job, interview, interviewer_name, when_str
        )
        return await _send(
            candidate.email,
            f"Interview scheduled — {job.title} ({interview.round_name})",
            body,
        )
    except Exception as exc:
        logger.exception("[email] interview-scheduled crashed")
        return {"sent": False, "error": str(exc)}


async def send_offer(candidate, job, offer) -> dict:
    try:
        body = await ai.generate_offer(candidate, job, offer)
        return await _send(candidate.email, f"Offer for {job.title}", body)
    except Exception as exc:
        logger.exception("[email] offer crashed")
        return {"sent": False, "error": str(exc)}