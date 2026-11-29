# app/jobs/billing_renewal.py
"""
Background job: every 6h, process subscriptions whose next_renewal_at <= now.

- auto_renew=False or cancel_at_period_end=True → status=expired
- auto_renew=True                             → create renewal invoice,
                                                status=past_due,
                                                next_renewal_at=now+1 day (retry)
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models.billing import (
    CompanySubscription, SubscriptionPlan, SubscriptionStatus,
)
from app.services.invoice_service import InvoiceService

logger = logging.getLogger(__name__)


async def renew_due_subscriptions(session_factory: async_sessionmaker[AsyncSession]) -> int:
    processed = 0
    async with session_factory() as session:
        now = datetime.utcnow()
        due = (
            await session.execute(
                select(CompanySubscription).where(
                    CompanySubscription.next_renewal_at.is_not(None),
                    CompanySubscription.next_renewal_at <= now,
                    CompanySubscription.status == SubscriptionStatus.active,
                )
            )
        ).scalars().all()

        for sub in due:
            plan = await session.get(SubscriptionPlan, sub.plan_id)
            if not plan:
                continue

            if not sub.auto_renew or sub.cancel_at_period_end:
                sub.status = SubscriptionStatus.expired
                sub.next_renewal_at = None
                processed += 1
                logger.info("Subscription %s expired (company=%s)", sub.id, sub.company_id)
                continue

            inv = await InvoiceService(session).create_for_subscription(
                company_id=sub.company_id,
                plan=plan,
                subscription=sub,
                selected_services=sub.selected_services or [],
                employee_count=sub.billed_seats or None,
                due_in_days=7,
                notes="Auto-generated renewal invoice",
            )
            sub.status = SubscriptionStatus.past_due
            sub.next_renewal_at = now + timedelta(days=1)
            processed += 1
            logger.info(
                "Renewal invoice %s created for sub %s (company=%s)",
                inv.number, sub.id, sub.company_id,
            )

        await session.commit()
    return processed