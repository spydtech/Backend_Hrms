"""Tenant payment-due / suspension helpers shared by auth, deps and the owner views."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.billing import (
    CompanySubscription,
    Invoice,
    InvoiceStatus,
    SubscriptionPlan,
    SubscriptionStatus,
)
from app.models.user import UserRole

# Roles that keep (payment-only) access while the company is suspended.
PAYMENT_ADMIN_ROLES = {UserRole.admin, UserRole.company_admin, UserRole.hr_admin}

# Request paths an admin of a suspended company may still use.
PAYMENT_ONLY_PATH_PARTS = (
    "/auth/",
    "/billing",
    "/payments",
    "/platform/my-subscription",
    "/platform/plans",
    "/platform/offers",
)

TOP_PLAN_CODES = {"enterprise"}

SUSPENDED_MESSAGE = (
    "Your company account is suspended due to pending payment. "
    "Please contact your company admin."
)


def is_payment_admin(role) -> bool:
    return role in PAYMENT_ADMIN_ROLES


def path_allowed_while_suspended(path: str) -> bool:
    if path.rstrip("/").endswith("/auth/register"):
        return False
    return any(part in path for part in PAYMENT_ONLY_PATH_PARTS)


async def company_billing_state(session: AsyncSession, company) -> dict:
    """Summarise plan, upgrade eligibility and payment-due status for a company."""
    sub = (
        await session.execute(
            select(CompanySubscription)
            .where(CompanySubscription.company_id == company.id)
            .order_by(CompanySubscription.id.desc())
            .limit(1)
        )
    ).scalars().first()
    plan = await session.get(SubscriptionPlan, sub.plan_id) if sub else None

    unpaid = (
        await session.execute(
            select(Invoice).where(
                Invoice.company_id == company.id,
                Invoice.status.in_(
                    [InvoiceStatus.open, InvoiceStatus.partial, InvoiceStatus.overdue]
                ),
            )
        )
    ).scalars().all()
    now = datetime.utcnow()
    overdue = [
        i for i in unpaid
        if i.status == InvoiceStatus.overdue or (i.due_at and i.due_at < now)
    ]
    amount_due = sum(
        (Decimal(i.total or 0) - Decimal(i.amount_paid or 0) for i in overdue),
        Decimal(0),
    )
    sub_status = getattr(sub.status, "value", sub.status) if sub else None
    suspended = not company.is_active
    payment_due = (
        suspended
        or bool(overdue)
        or sub_status in (SubscriptionStatus.past_due.value, SubscriptionStatus.expired.value)
    )
    plan_code = plan.code if plan else None
    return {
        "company_suspended": suspended,
        "payment_due": payment_due,
        "amount_due": float(amount_due),
        "due_since": min((i.due_at for i in overdue if i.due_at), default=None),
        "plan_code": plan_code,
        "plan_name": plan.name if plan else None,
        "subscription_status": sub_status,
        "can_upgrade": plan_code not in TOP_PLAN_CODES,
    }
