# app/services/activity_logger.py
from __future__ import annotations

import logging
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import ActivityLog

logger = logging.getLogger(__name__)


async def log_activity(
    session: AsyncSession,
    *,
    company_id: Optional[int],
    user_id: Optional[int],
    action: str,
    entity_type: str,
    entity_id: Optional[int] = None,
    title: Optional[str] = None,
    description: Optional[str] = None,
    metadata: Optional[dict] = None,
    module: Optional[str] = None,
) -> Optional[ActivityLog]:
    """
    Write a row into `activity_logs` and never raise.

    Maps the friendly caller kwargs to the real ActivityLog columns:

        user_id      -> actor_id
        entity_type  -> entity
        metadata     -> diff   (title / description folded in)

    If the insert fails (missing table, column mismatch, FK issue, …)
    the exception is logged to the server console, `None` is returned,
    and the caller's transaction is still free to commit.
    """
    try:
        derived_module = (
            module or (action or "").split(".", 1)[0] or "general"
        ).lower()

        payload: dict[str, Any] = {}
        if title is not None:
            payload["title"] = title
        if description is not None:
            payload["description"] = description
        if metadata:
            payload.update(metadata)

        activity = ActivityLog(
            company_id=company_id,
            actor_id=user_id,
            module=derived_module,
            action=action,
            entity=entity_type,
            entity_id=entity_id,
            diff=payload,
        )

        session.add(activity)
        await session.flush()
        return activity

    except Exception:
        logger.exception(
            "log_activity failed | action=%s entity=%s entity_id=%s",
            action, entity_type, entity_id,
        )
        return None