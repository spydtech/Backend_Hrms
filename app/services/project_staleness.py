# app/services/project_staleness.py
from datetime import datetime, timedelta

from sqlalchemy import select

from app.models.project import Project
from app.services.project_activity_service import log_project_activity


async def log_stale_projects(session, company_id: int, days: int = 14) -> int:
    """
    Emit one 'stale' activity per inactive project.
    Returns count of warnings logged.
    """
    cutoff = datetime.utcnow() - timedelta(days=days)

    result = await session.execute(
        select(Project).where(
            Project.company_id == company_id,
            Project.status == "Active",
            Project.updated_at < cutoff,
        )
    )

    count = 0
    for p in result.scalars().all():
        await log_project_activity(
            session,
            company_id=company_id,
            project_id=p.id,
            user_id=None,
            content=f"Project '{p.project_name}' has not been updated in {days}+ days",
            activity_type="stale",
            meta={"event": "stale_warning", "days": days},
        )
        count += 1

    if count:
        await session.commit()
    return count