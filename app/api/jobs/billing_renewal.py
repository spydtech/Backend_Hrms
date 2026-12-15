# app/jobs/billing_renewal.py
"""Issue renewal invoices, notify billing contacts, and suspend overdue tenants."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import settings
from app.exceptions import BadRequestError
from app.models.billing import (
    CompanySubscription, Invoice, InvoiceStatus, SubscriptionPlan,
    SubscriptionStatus,
)
from app.models.company import Company
from app.models.notification import Notification
from app.models.user import User, UserRole
from app.services.google_mailer import send_billing_notice
from app.services.invoice_service import InvoiceService
from app.services.billing_invoice_delivery import deliver_issued_invoice

logger = logging.getLogger(__name__)

GRACE_PERIOD_DAYS = 7
REMINDER_DAYS = (7, 5, 3, 1)


def _add_owner_notice(outgoing: list, company: Company, event: str, ref_id: int) -> None:
    """Queue a platform-owner email for a tenant payment event."""
    subject = f"[Payment due] {company.name}: {event}"
    body = (
        f"Company: {company.name} (ID {company.id})\n"
        f"Status: {event}\n"
        f"Subscription reference: {ref_id}\n\n"
        "Review the company in the platform owner dashboard."
    )
    outgoing.extend((address, subject, body) for address in settings.owner_notification_emails)


async def _notify_company_admins(
    session: AsyncSession,
    company: Company,
    subscription: CompanySubscription,
    title: str,
    body: str,
) -> list[str]:
    admin_roles = (
        UserRole.admin,
        UserRole.company_admin,
        UserRole.hr_admin,
        UserRole.hr,
    )
    users = (
        await session.execute(
            select(User).where(
                User.company_id == company.id,
                User.is_active.is_(True),
                User.role.in_(admin_roles),
            )
        )
    ).scalars().all()
    existing = (
        await session.execute(
            select(Notification.id).where(
                Notification.company_id == company.id,
                Notification.related_id == subscription.id,
                Notification.type == "billing",
                Notification.title == title,
                Notification.created_at >= subscription.current_period_start,
            ).limit(1)
        )
    ).scalar_one_or_none()
    if existing:
        return []
    for user in users:
        session.add(Notification(
            company_id=company.id,
            user_id=user.id,
            type="billing",
            title=title,
            body=body,
            link="/admin",
            related_id=subscription.id,
            is_read=False,
        ))
    addresses = {company.billing_email} if company.billing_email else set()
    addresses.update(user.email for user in users if user.email)
    return sorted(addresses)


async def renew_due_subscriptions(session_factory: async_sessionmaker[AsyncSession]) -> int:
    processed = 0
    outgoing: list[tuple[str, str, str]] = []
    issued_invoices = []
    async with session_factory() as session:
        now = datetime.utcnow()
        reminder_window = now + timedelta(days=max(REMINDER_DAYS))
        upcoming = (
            await session.execute(
                select(CompanySubscription).where(
                    CompanySubscription.status == SubscriptionStatus.active,
                    CompanySubscription.next_renewal_at > now,
                    CompanySubscription.next_renewal_at <= reminder_window,
                )
            )
        ).scalars().all()
        for sub in upcoming:
            days_left = (sub.next_renewal_at.date() - now.date()).days
            if days_left not in REMINDER_DAYS:
                continue
            company = await session.get(Company, sub.company_id)
            plan = await session.get(SubscriptionPlan, sub.plan_id)
            if not company or not plan:
                continue
            title = f"Subscription renewal in {days_left} day(s)"
            body = (
                f"{plan.name} renews on {sub.next_renewal_at:%d %b %Y}. "
                "Review your subscription and complete payment to avoid service interruption."
            )
            addresses = await _notify_company_admins(session, company, sub, title, body)
            outgoing.extend(
                (address, title, body) for address in addresses
            )
            processed += 1

        due = (
            await session.execute(
                select(CompanySubscription).where(
                    CompanySubscription.next_renewal_at.is_not(None),
                    CompanySubscription.next_renewal_at <= now,
                    CompanySubscription.status.in_(
                        (SubscriptionStatus.active, SubscriptionStatus.past_due)
                    ),
                )
            )
        ).scalars().all()

        for sub in due:
            plan = await session.get(SubscriptionPlan, sub.plan_id)
            if not plan:
                continue

            company = await session.get(Company, sub.company_id)
            if not company:
                continue

            if sub.status == SubscriptionStatus.past_due:
                invoices = (
                    await session.execute(
                        select(Invoice).where(
                            Invoice.subscription_id == sub.id,
                            Invoice.status.in_((InvoiceStatus.open, InvoiceStatus.partial)),
                        )
                    )
                ).scalars().all()
                for invoice in invoices:
                    invoice.status = InvoiceStatus.overdue
                sub.status = SubscriptionStatus.expired
                sub.next_renewal_at = None
                company.is_active = False
                body = (
                    "Your subscription payment remains unpaid after the 7-day grace period. "
                    "Company access is suspended until the outstanding invoice is paid."
                )
                addresses = await _notify_company_admins(
                    session, company, sub, "Company suspended for overdue subscription", body
                )
                outgoing.extend(
                    (address, "Company subscription suspended", body)
                    for address in addresses
                )
                _add_owner_notice(
                    outgoing, company, "suspended for overdue payment", sub.id
                )
                processed += 1
                logger.warning(
                    "Company %s suspended for overdue subscription %s",
                    company.id, sub.id,
                )
                continue

            if not sub.auto_renew or sub.cancel_at_period_end:
                sub.status = SubscriptionStatus.expired
                sub.next_renewal_at = None
                company.is_active = False
                body = "Your subscription has ended. Contact your platform administrator to restore access."
                addresses = await _notify_company_admins(
                    session, company, sub, "Company subscription ended", body
                )
                outgoing.extend(
                    (address, "Company subscription ended", body)
                    for address in addresses
                )
                processed += 1
                logger.info("Subscription %s expired (company=%s)", sub.id, sub.company_id)
                continue

            try:
                inv = await InvoiceService(session).create_for_subscription(
                    company_id=sub.company_id,
                    plan=plan,
                    subscription=sub,
                    selected_services=sub.selected_services or [],
                    due_in_days=7,
                    notes="Auto-generated renewal invoice",
                )
            except BadRequestError as exc:
                sub.status = SubscriptionStatus.past_due
                sub.next_renewal_at = now + timedelta(days=GRACE_PERIOD_DAYS)
                body = (
                    f"Your active employee count exceeds the {plan.name} plan limit. "
                    "Choose a plan that supports your current team and complete payment "
                    "within the grace period to avoid service interruption. "
                    f"Billing details: {exc}"
                )
                addresses = await _notify_company_admins(
                    session, company, sub, "Subscription plan limit exceeded", body
                )
                outgoing.extend(
                    (address, "Subscription renewal requires a plan update", body)
                    for address in addresses
                )
                processed += 1
                logger.warning(
                    "Renewal blocked by plan limit for subscription %s: %s",
                    sub.id, exc,
                )
                continue
            sub.status = SubscriptionStatus.past_due
            issued_invoices.append((inv, company))
            sub.next_renewal_at = (inv.due_at or now) + timedelta(days=GRACE_PERIOD_DAYS)
            body = (
                f"Invoice {inv.number} for {plan.name} is ready. "
                f"Please pay by {inv.due_at:%d %b %Y} to prevent service interruption."
            )
            addresses = await _notify_company_admins(
                session, company, sub, "Subscription invoice is due", body
            )
            outgoing.extend(
                (address, f"Subscription invoice {inv.number} is due", body)
                for address in addresses
            )
            _add_owner_notice(
                outgoing, company, f"payment is due (invoice {inv.number})", sub.id
            )
            processed += 1
            logger.info(
                "Renewal invoice %s created for sub %s (company=%s)",
                inv.number, sub.id, sub.company_id,
            )

        await session.commit()

    for invoice, company in issued_invoices:
        await deliver_issued_invoice(invoice, company)

    for address, subject, body in outgoing:
        result = await send_billing_notice(address, subject, body)
        if not result.get("sent") and result.get("reason") != "disabled":
            logger.warning("Billing notice was not delivered to %s: %s", address, result)
    return processed