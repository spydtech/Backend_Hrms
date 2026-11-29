# app/services/project_activity_service.py
"""
Auto-log project activities for system-driven events.

Never raises — logging failures must not break business mutations.
Called from project CRUD endpoints + background jobs.
"""
from __future__ import annotations

import json
from typing import Optional

from app.models.project_activity import ProjectActivity


# Canonical activity types (must match frontend TYPE_META keys)
ACTIVITY_TYPES = {
    "system",     # created / deleted / generic
    "message",    # user-posted text
    "task",       # task added / completed
    "assign",     # member / lead assigned
    "status",     # status changed
    "comment",    # comment on activity
    "progress",   # progress changed
    "milestone",  # milestone reached
    "stale",      # stale warning
}


async def log_project_activity(
    session,
    *,
    company_id: int,
    project_id: int,
    user_id: Optional[int],
    content: str,
    activity_type: str = "system",
    attachments: Optional[list] = None,
    meta: Optional[dict] = None,
) -> Optional[ProjectActivity]:
    """
    Append one activity row. Safe to call from any mutation path.

    - `meta` is stored under attachments_json as a `{"_meta": {...}}` entry
      so the frontend can deep-link / filter by event kind.
    - Returns the created row (or None on failure).
    """
    try:
        type_ = activity_type if activity_type in ACTIVITY_TYPES else "system"

        payload: list[dict] = list(attachments or [])
        if meta:
            payload.append({"_meta": meta})

        activity = ProjectActivity(
            company_id=company_id,
            project_id=project_id,
            user_id=user_id,
            content=(content or "").strip()[:2000],
            activity_type=type_,
            attachments_json=json.dumps(payload) if payload else None,
        )
        session.add(activity)
        await session.flush()
        return activity
    except Exception:
        # Audit logging should never break the main op
        return None


async def log_team_change_for_project(
    session,
    *,
    company_id: int,
    project_id: int,
    actor_id: int,
    added: list[str],
    removed: list[str],
) -> None:
    """Called from teams.py when a team's membership changes."""
    if added:
        await log_project_activity(
            session,
            company_id=company_id,
            project_id=project_id,
            user_id=actor_id,
            content=f"Added to team: {', '.join(added)}",
            activity_type="assign",
            meta={"event": "members_added", "names": added},
        )
    if removed:
        await log_project_activity(
            session,
            company_id=company_id,
            project_id=project_id,
            user_id=actor_id,
            content=f"Removed from team: {', '.join(removed)}",
            activity_type="assign",
            meta={"event": "members_removed", "names": removed},
        )