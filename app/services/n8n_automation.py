import logging
from datetime import datetime, timedelta
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
from sqlalchemy import select

from app.core.config import settings
from app.models.company import Company
from app.models.n8n_automation import N8nCompanySettings, N8nOnboardingEvent
from app.models.user import User

logger = logging.getLogger(__name__)


def configured() -> bool:
    url = settings.N8N_ONBOARDING_WEBHOOK_URL
    if not url or not settings.N8N_WEBHOOK_TOKEN:
        return False
    parsed = urlsplit(url)
    return parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password


async def queue_onboarding(session, user: User) -> None:
    tenant = await session.get(N8nCompanySettings, user.company_id)
    if tenant and tenant.onboarding_enabled:
        session.add(N8nOnboardingEvent(
            id=str(uuid4()), company_id=user.company_id, user_id=user.id,
            next_attempt_at=datetime.utcnow(),
        ))


async def deliver_one(session, client: httpx.AsyncClient) -> bool:
    """Deliver one event under a database row lock; delivery is at least once."""
    event = (await session.execute(
        select(N8nOnboardingEvent)
        .join(N8nCompanySettings, N8nCompanySettings.company_id == N8nOnboardingEvent.company_id)
        .join(Company, Company.id == N8nOnboardingEvent.company_id)
        .where(
            N8nCompanySettings.onboarding_enabled.is_(True),
            Company.is_active.is_(True),
            N8nOnboardingEvent.next_attempt_at <= datetime.utcnow(),
        )
        .order_by(N8nOnboardingEvent.next_attempt_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )).scalar_one_or_none()
    if event is None:
        return False
    user = (await session.execute(
        select(User.id, User.company_id, User.is_active, User.name, User.email)
        .where(User.id == event.user_id)
    )).one_or_none()
    if user is None or user.company_id != event.company_id or not user.is_active:
        await session.delete(event)
        await session.commit()
        return True

    try:
        response = await client.post(
            settings.N8N_ONBOARDING_WEBHOOK_URL,
            headers={"Authorization": f"Bearer {settings.N8N_WEBHOOK_TOKEN}"},
            json={
                "event_id": event.id,
                "event_type": "employee.created",
                "company_id": event.company_id,
                "employee": {"id": user.id, "name": user.name, "email": user.email},
            },
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        event.attempts += 1
        event.next_attempt_at = datetime.utcnow() + timedelta(
            seconds=min(3600, 30 * (2 ** min(event.attempts - 1, 7)))
        )
        logger.warning("n8n event %s failed (%s), retry %d", event.id, type(exc).__name__, event.attempts)
    else:
        await session.delete(event)
    await session.commit()
    return True
