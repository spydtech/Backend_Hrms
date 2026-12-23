"""Super-admin social media hub: manual posts, scheduling and RubicHR auto-promotion."""
import logging
import re
import ipaddress
from datetime import datetime
from urllib.parse import urlsplit

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.exceptions import BadRequestError, NotFoundError
from app.models.platform_social import PlatformSocialPost, PlatformSocialSettings
from app.services.social_publisher import n8n_social_configured, publish_posts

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
    direct_linkedin = bool(settings.LINKEDIN_ACCESS_TOKEN and settings.LINKEDIN_AUTHOR_URN)
    return {
        "enabled": bool(settings.ENABLE_SOCIAL_POSTING),
        "demo": bool(settings.SOCIAL_HUB_DEMO_MODE),
        "linkedin": buffer_ok or direct_linkedin or n8n_social_configured(),
        "linkedin_direct": direct_linkedin,
        "twitter": buffer_ok or bool(settings.TWITTER_BEARER_TOKEN),
        "facebook": buffer_ok,
        "via_buffer": buffer_ok,
        "n8n": n8n_social_configured(),
    }


def channel_status() -> dict:
    return _is_configured()


def _clean_platforms(platforms) -> list[str]:
    cleaned = [p for p in dict.fromkeys(platforms or []) if p in PLATFORMS]
    if not cleaned:
        raise BadRequestError("Select at least one platform")
    return cleaned


def social_media_url(request_base: str, filename: str) -> str:
    from urllib.parse import urljoin

    base = (settings.SOCIAL_HUB_PUBLIC_URL or "").strip() or request_base
    parsed = urlsplit(base)
    if parsed.hostname and parsed.hostname not in {"localhost", "127.0.0.1"} and parsed.hostname.endswith(".local"):
        raise BadRequestError("Configure SOCIAL_HUB_PUBLIC_URL with the public backend origin")
    if settings.SOCIAL_HUB_PUBLIC_URL and parsed.hostname:
        try:
            address = ipaddress.ip_address(parsed.hostname)
        except ValueError:
            pass
        else:
            if not address.is_global:
                raise BadRequestError("Configure SOCIAL_HUB_PUBLIC_URL with the public backend origin")
    if not settings.SOCIAL_HUB_PUBLIC_URL and parsed.hostname in {"localhost", "127.0.0.1"}:
        if settings.is_production:
            base = "https://api.rubichr.com/"
    if not settings.SOCIAL_HUB_PUBLIC_URL and parsed.hostname and parsed.hostname != "localhost":
        try:
            address = ipaddress.ip_address(parsed.hostname)
        except ValueError:
            pass
        else:
            if not address.is_global and parsed.hostname != "127.0.0.1" and settings.is_production:
                base = "https://api.rubichr.com/"
    return urljoin(base.rstrip("/") + "/", f"uploads/social/{filename}")


def _extras(data: dict) -> dict:
    out = {}
    if data.get("title"):
        out["title"] = data["title"].strip()
    if data.get("link_url"):
        value = data["link_url"].strip()
        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise BadRequestError("Use a valid HTTP or HTTPS link")
        out["link_url"] = value
    if data.get("media_url"):
        value = data["media_url"].strip()
        parsed = urlsplit(value)
        local_upload = parsed.hostname in {"localhost", "127.0.0.1"} and parsed.path.startswith("/uploads/social/")
        if (parsed.scheme != "https" and not (local_upload and parsed.scheme == "http")) or not parsed.hostname or parsed.username or parsed.password:
            raise BadRequestError("Image URL must be publicly accessible over HTTPS")
        if parsed.hostname.endswith(".local"):
            raise BadRequestError("Image URL must be publicly accessible, not localhost")
        if not local_upload:
            try:
                address = ipaddress.ip_address(parsed.hostname)
            except ValueError:
                if parsed.hostname.startswith(("10.", "192.168.", "172.")):
                    raise BadRequestError("Image URL must be publicly accessible")
            else:
                if not address.is_global:
                    raise BadRequestError("Image URL must be publicly accessible")
        out["media_url"] = value
    if data.get("media_alt"):
        out["media_alt"] = data["media_alt"].strip()
    if out.get("media_url") and not out.get("media_alt"):
        out["media_alt"] = (out.get("title") or (data.get("content") or "").split("\n")[0].strip() or "RubicHR promotional image")[:300]
    if data.get("hashtags"):
        tags = []
        for raw in data["hashtags"]:
            tag = raw.strip().lstrip("#")
            if not re.fullmatch(r"[A-Za-z0-9_]{1,50}", tag):
                raise BadRequestError("Hashtags may contain letters, numbers and underscores only")
            if tag.lower() not in {item.lower() for item in tags}:
                tags.append(tag)
        if len(tags) > 10:
            raise BadRequestError("Use at most 10 hashtags")
        if tags:
            out["hashtags"] = tags
    return out


def render_content(content: str, extras: dict | None = None) -> str:
    extras = extras or {}
    parts = [content.strip()]
    if extras.get("title"):
        parts.insert(0, extras["title"])
    if extras.get("link_url") and extras["link_url"] not in content:
        parts.append(extras["link_url"])
    tags = [f"#{tag}" for tag in extras.get("hashtags", [])
            if f"#{tag.lower()}" not in content.lower()]
    if tags:
        parts.append(" ".join(tags))
    rendered = "\n\n".join(parts)
    if len(rendered) > 3000:
        raise BadRequestError("Post content, title, link and hashtags must total at most 3000 characters")
    return rendered


def _serialize(post: PlatformSocialPost) -> dict:
    return {
        "id": post.id,
        "content": post.content,
        "rendered_content": render_content(post.content, post.extras),
        **(post.extras or {}),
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
        if r.get("error_code"):
            out[ch]["error_code"] = r["error_code"]
        if r.get("pending"):
            out[ch]["pending"] = True
    return out


async def _get(session: AsyncSession, post_id: int) -> PlatformSocialPost:
    post = await session.get(PlatformSocialPost, post_id)
    if not post:
        raise NotFoundError("Social post not found")
    return post


async def marketing_funnel(session: AsyncSession) -> dict:
    """Real post and lead counts; no sample data."""
    from datetime import timedelta

    from sqlalchemy import func

    from app.models.website_enquiry import WebsiteEnquiry

    since = datetime.utcnow() - timedelta(days=30)
    post_rows = (
        await session.execute(
            select(PlatformSocialPost.status, func.count()).group_by(PlatformSocialPost.status)
        )
    ).all()
    lead_rows = (
        await session.execute(
            select(WebsiteEnquiry.kind, func.count())
            .where(WebsiteEnquiry.created_at >= since)
            .group_by(WebsiteEnquiry.kind)
        )
    ).all()
    total_leads = (await session.execute(select(func.count()).select_from(WebsiteEnquiry))).scalar_one()
    return {
        "posts": {status: count for status, count in post_rows},
        "leads_30d": {kind: count for kind, count in lead_rows},
        "leads_total": total_leads,
    }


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
    extras = _extras(data)
    render_content(data["content"], extras)
    post = PlatformSocialPost(
        content=data["content"], platforms=platforms, status=status,
        source=data.get("source", "manual"), scheduled_at=scheduled_at, created_by=actor_id,
        extras=extras,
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
    if post.status == "pending":
        raise BadRequestError("Posts awaiting n8n approval cannot be edited")
    if "content" in data and data["content"] is not None:
        post.content = data["content"]
        if post.status in {"failed", "demo"}:
            post.status = "draft"
            post.results = {}
    if "platforms" in data and data["platforms"] is not None:
        post.platforms = _clean_platforms(data["platforms"])
    if any(key in data for key in ("title", "hashtags", "link_url", "media_url", "media_alt")):
        post.extras = _extras({**(post.extras or {}), **data})
        render_content(post.content, post.extras)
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
    if settings.SOCIAL_HUB_DEMO_MODE:
        post.results = {ch: {"posted": False, "message": "Demo only - not sent"} for ch in post.platforms}
        post.status = "demo"
        post.published_at = None
        post.scheduled_at = None
        await session.flush()
        await session.refresh(post)
        return _serialize(post)

    content = render_content(post.content, post.extras)
    if "linkedin" in post.platforms and settings.N8N_SOCIAL_WEBHOOK_URL:
        raw = await publish_posts({ch: content for ch in post.platforms}, post_id=post.id, extras=post.extras)
    elif post.extras and post.extras.get("media_url"):
        raw = await publish_posts({ch: content for ch in post.platforms}, extras=post.extras)
    else:
        raw = await publish_posts({ch: content for ch in post.platforms})
    summary = _summarize(raw)
    ok = sum(1 for r in summary.values() if r["posted"])
    pending = any(r.get("pending") for r in summary.values())
    post.results = summary
    post.status = "published" if ok == len(post.platforms) else "pending" if pending else "partial" if ok else "failed"
    post.published_at = datetime.utcnow() if ok else None
    post.scheduled_at = None if ok or pending else post.scheduled_at
    await session.flush()
    await session.refresh(post)
    return _serialize(post)


async def publish_by_id(session: AsyncSession, post_id: int) -> dict:
    post = (await session.execute(
        select(PlatformSocialPost).where(PlatformSocialPost.id == post_id).with_for_update()
    )).scalar_one_or_none()
    if not post:
        raise NotFoundError("Social post not found")
    if post.status in {"published", "partial"}:
        raise BadRequestError("This post has already been published to at least one platform")
    if post.status == "pending":
        raise BadRequestError("This post is awaiting n8n approval")
    return await publish_post(session, post)


async def complete_n8n_post(session: AsyncSession, post_id: int, status: str, message: str | None = None) -> dict:
    post = (await session.execute(
        select(PlatformSocialPost).where(PlatformSocialPost.id == post_id).with_for_update()
    )).scalar_one_or_none()
    if not post:
        raise NotFoundError("Social post not found")
    if post.status not in {"pending", "published", "partial", "failed"}:
        raise BadRequestError("This post is not awaiting an n8n result")
    results = dict(post.results or {})
    if "linkedin" not in post.platforms or not results.get("linkedin", {}).get("pending"):
        return _serialize(post)
    if status == "published":
        results["linkedin"] = {"posted": True, "message": "Published through n8n"}
    else:
        results["linkedin"] = {"posted": False, "message": message or "Not published"}
    post.results = results
    ok = sum(1 for r in results.values() if r.get("posted"))
    post.status = "published" if ok == len(post.platforms) else "partial" if ok else "failed"
    post.published_at = datetime.utcnow() if ok else None
    await session.flush()
    await session.refresh(post)
    return _serialize(post)


async def publish_due(session: AsyncSession) -> int:
    rows = (
        await session.execute(
            select(PlatformSocialPost).where(
                PlatformSocialPost.status == "scheduled",
                PlatformSocialPost.scheduled_at <= datetime.utcnow(),
            ).with_for_update()
        )
    ).scalars().all()
    for post in rows:
        # A failed attempt is not retried automatically.
        await publish_post(session, post)
        if post.status == "failed":
            post.scheduled_at = None
    return len(rows)


async def get_settings(session: AsyncSession, lock: bool = False) -> PlatformSocialSettings:
    row = await session.get(PlatformSocialSettings, 1, with_for_update=lock)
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
    row = await get_settings(session, lock=True)
    if data.get("auto_enabled") is not None:
        if data["auto_enabled"] and not settings.SOCIAL_HUB_DEMO_MODE:
            configured = _is_configured()
            if not settings.ENABLE_SOCIAL_POSTING:
                raise BadRequestError("Enable social posting before enabling live auto-promotion")
            if not any(configured.get(p) for p in ("linkedin", "twitter", "facebook")):
                if not (configured["n8n"] and "linkedin" in row.platforms):
                    raise BadRequestError("Configure LinkedIn, X, Buffer or n8n before enabling live auto-promotion")
        row.auto_enabled = data["auto_enabled"]
    if data.get("interval_hours") is not None:
        row.interval_hours = data["interval_hours"]
    if data.get("platforms") is not None:
        row.platforms = _clean_platforms(data["platforms"])
    await session.flush()
    return _serialize_settings(row)


async def generate_promo(session: AsyncSession, advance: bool = False) -> str:
    row = await get_settings(session, lock=advance)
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
    row = await get_settings(session, lock=True)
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
    result = await publish_post(session, post)
    linkedin_error = result["results"].get("linkedin", {}).get("error_code")
    if linkedin_error in {"authentication_failed", "invalid_author"}:
        row.auto_enabled = False
        logger.warning("Social auto-promotion paused after LinkedIn failure: %s", linkedin_error)
    return result
