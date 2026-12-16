"""Super-admin social media hub: manual posts, scheduling and RubicHR auto-promotion."""
import logging
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.exceptions import BadRequestError, NotFoundError
from app.models.platform_social import PlatformSocialPost, PlatformSocialSettings
from app.services.social_publisher import publish_posts

logger = logging.getLogger(__name__)

PLATFORMS = ("linkedin", "twitter", "facebook")

PROMO_TEMPLATES = [
    "Run payroll, attendance, leave and hiring from one place. RubicHR automates the busywork so your HR team can focus on people. #RubicHR #HRTech",
    "Payroll that runs itself: automatic salary slips, statutory compliance and instant payslip delivery with RubicHR. #Payroll #HRMS",
    "Track attendance with GPS and geofencing, approve leave in a tap, and see live workforce insights. Meet RubicHR. #Attendance #FutureOfWork",
    "From job post to offer letter in days, not weeks. RubicHR's AI-assisted hiring keeps every candidate moving. #Hiring #Recruitment",
    "One platform for HR, projects, chat and accounting - built for growing Indian businesses. Try RubicHR today. #RubicHR #SaaS",
]


def _is_configured() -> dict:
    buffer_ok = bool(settings.BUFFER_ACCESS_TOKEN and settings.BUFFER_PROFILE_IDS)
    return {
        "enabled": bool(settings.ENABLE_SOCIAL_POSTING),
        "linkedin": buffer_ok or bool(settings.LINKEDIN_ACCESS_TOKEN and settings.LINKEDIN_AUTHOR_URN),
        "twitter": buffer_ok or bool(settings.TWITTER_BEARER_TOKEN),
        "facebook": buffer_ok,
        "via_buffer": buffer_ok,
    }


def channel_status() -> dict:
    return _is_configured()


def _clean_platforms(platforms) -> list[str]:
    cleaned = [p for p in dict.fromkeys(platforms or []) if p in PLATFORMS]
    if not cleaned:
        raise BadRequestError("Select at least one platform")
    return cleaned


def _serialize(post: PlatformSocialPost) -> dict:
    return {
        "id": post.id,
        "content": post.content,
        "platforms": post.platforms,
        "status": post.status,
        "source": post.source,
        "scheduled_at": post.scheduled_at.isoformat() if post.scheduled_at else None,
        "published_at": post.published_at.isoformat() if post.published_at else None,
        "results": post.results or {},
        "created_at": post.created_at.isoformat() if post.created_at else None,
    }


def _summarize(raw: dict) -> dict:
    out = {}
    for ch, r in raw.items():
        out[ch] = {
            "posted": bool(r.get("posted")),
            "message": r.get("reason") or r.get("error") or ("Posted" if r.get("posted") else "Not posted"),
        }
    return out


async def _get(session: AsyncSession, post_id: int) -> PlatformSocialPost:
    post = await session.get(PlatformSocialPost, post_id)
    if not post:
        raise NotFoundError("Social post not found")
    return post


async def list_posts(session: AsyncSession, limit: int = 100) -> list[dict]:
    rows = (
        await session.execute(
            select(PlatformSocialPost)
            .order_by(PlatformSocialPost.created_at.desc(), PlatformSocialPost.id.desc())
            .limit(limit)
        )
    ).scalars().all()
    return [_serialize(p) for p in rows]


async def create_post(session: AsyncSession, data: dict, actor_id: int | None) -> dict:
    platforms = _clean_platforms(data.get("platforms"))
    scheduled_at = data.get("scheduled_at")
    action = data.get("action", "draft")
    if action == "schedule" and not scheduled_at:
        raise BadRequestError("Choose a date and time to schedule the post")
    status = "scheduled" if action == "schedule" else "draft"
    post = PlatformSocialPost(
        content=data["content"], platforms=platforms, status=status,
        source=data.get("source", "manual"), scheduled_at=scheduled_at, created_by=actor_id,
    )
    session.add(post)
    await session.flush()
    await session.refresh(post)
    if action == "now":
        await publish_post(session, post)
    return _serialize(post)


async def update_post(session: AsyncSession, post_id: int, data: dict) -> dict:
    post = await _get(session, post_id)
    if post.status in {"published", "partial"}:
        raise BadRequestError("Published posts cannot be edited")
    if "content" in data and data["content"] is not None:
        post.content = data["content"]
    if "platforms" in data and data["platforms"] is not None:
        post.platforms = _clean_platforms(data["platforms"])
    if "scheduled_at" in data:
        post.scheduled_at = data["scheduled_at"]
        post.status = "scheduled" if data["scheduled_at"] else "draft"
    await session.flush()
    await session.refresh(post)
    return _serialize(post)


async def delete_post(session: AsyncSession, post_id: int) -> None:
    await session.delete(await _get(session, post_id))
    await session.flush()


async def publish_post(session: AsyncSession, post: PlatformSocialPost) -> dict:
    raw = await publish_posts({ch: post.content for ch in post.platforms})
    summary = _summarize(raw)
    ok = sum(1 for r in summary.values() if r["posted"])
    post.results = summary
    post.status = "published" if ok == len(post.platforms) else "partial" if ok else "failed"
    post.published_at = datetime.utcnow() if ok else None
    post.scheduled_at = None if ok else post.scheduled_at
    await session.flush()
    await session.refresh(post)
    return _serialize(post)


async def publish_by_id(session: AsyncSession, post_id: int) -> dict:
    return await publish_post(session, await _get(session, post_id))


async def publish_due(session: AsyncSession) -> int:
    rows = (
        await session.execute(
            select(PlatformSocialPost).where(
                PlatformSocialPost.status == "scheduled",
                PlatformSocialPost.scheduled_at <= datetime.utcnow(),
            )
        )
    ).scalars().all()
    for post in rows:
        # A failed attempt is not retried automatically.
        await publish_post(session, post)
        if post.status == "failed":
            post.scheduled_at = None
    return len(rows)


async def get_settings(session: AsyncSession) -> PlatformSocialSettings:
    row = await session.get(PlatformSocialSettings, 1)
    if not row:
        row = PlatformSocialSettings(
            id=1, auto_enabled=False, interval_hours=24,
            platforms=list(PLATFORMS), template_index=0,
        )
        session.add(row)
        await session.flush()
    return row


def _serialize_settings(row: PlatformSocialSettings) -> dict:
    return {
        "auto_enabled": row.auto_enabled,
        "interval_hours": row.interval_hours,
        "platforms": row.platforms,
        "last_auto_at": row.last_auto_at.isoformat() if row.last_auto_at else None,
    }


async def read_settings(session: AsyncSession) -> dict:
    return _serialize_settings(await get_settings(session))


async def update_settings(session: AsyncSession, data: dict) -> dict:
    row = await get_settings(session)
    if data.get("auto_enabled") is not None:
        row.auto_enabled = data["auto_enabled"]
    if data.get("interval_hours") is not None:
        row.interval_hours = data["interval_hours"]
    if data.get("platforms") is not None:
        row.platforms = _clean_platforms(data["platforms"])
    await session.flush()
    return _serialize_settings(row)


async def generate_promo(session: AsyncSession, advance: bool = False) -> str:
    row = await get_settings(session)
    template = PROMO_TEMPLATES[row.template_index % len(PROMO_TEMPLATES)]
    if advance:
        row.template_index += 1
    if settings.ENABLE_AI_MESSAGES and settings.GEMINI_API_KEY:
        try:
            from app.services.ai_message_generator import gemini_complete

            text = await gemini_complete(
                "Write one engaging social media post (max 260 characters, 2-3 hashtags, "
                "no links) promoting RubicHR, a cloud HRMS for payroll, attendance, "
                f"leave, hiring and accounting. Inspiration: {template}"
            )
            if text:
                return text.strip()[:280]
        except Exception as exc:
            logger.warning("[social] AI promo fallback: %s", exc)
    return template


async def run_auto_promotion(session: AsyncSession, force: bool = False) -> dict | None:
    """Create and publish a RubicHR promo post when auto-promotion is due."""
    row = await get_settings(session)
    if not force:
        if not row.auto_enabled:
            return None
        if row.last_auto_at and (datetime.utcnow() - row.last_auto_at).total_seconds() < row.interval_hours * 3600:
            return None
    content = await generate_promo(session, advance=True)
    post = PlatformSocialPost(
        content=content, platforms=list(row.platforms), status="draft", source="auto",
    )
    session.add(post)
    await session.flush()
    row.last_auto_at = datetime.utcnow()
    return await publish_post(session, post)
