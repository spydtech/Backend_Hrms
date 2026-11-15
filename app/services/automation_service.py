# app/services/automation_service.py
from datetime import datetime

from sqlalchemy import select

from app.models.automation_settings import AutomationSettings


async def get_settings(session) -> AutomationSettings:
    """Return singleton row, creating defaults on first call."""
    res = await session.execute(select(AutomationSettings).limit(1))
    s = res.scalar_one_or_none()
    if s:
        return s
    s = AutomationSettings(auto_mode_enabled=True)
    session.add(s)
    await session.commit()
    await session.refresh(s)
    return s


async def is_auto_enabled(session) -> bool:
    s = await get_settings(session)
    return s.auto_mode_enabled


async def set_auto_mode(session, enabled: bool, user_id: int | None) -> AutomationSettings:
    s = await get_settings(session)
    s.auto_mode_enabled = enabled
    if enabled:
        s.paused_at = None
        s.paused_by_id = None
    else:
        s.paused_at = datetime.utcnow()
        s.paused_by_id = user_id
    await session.commit()
    await session.refresh(s)
    return s