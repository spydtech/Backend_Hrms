# app/services/social_publisher.py
"""
Publishes posts via Buffer (preferred) or direct LinkedIn/Twitter.
With no credentials set, returns `{"posted": False, "reason": ...}` — never
crashes, so the pipeline runs in dev with zero config.
"""
import logging

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


async def _post_buffer(text: str, channel: str) -> dict:
    if not settings.BUFFER_ACCESS_TOKEN or not settings.BUFFER_PROFILE_IDS:
        return {"posted": False, "reason": "buffer not configured"}
    ids = [p.strip() for p in settings.BUFFER_PROFILE_IDS.split(",") if p.strip()]
    if not ids:
        return {"posted": False, "reason": "no profile ids"}
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.post(
                "https://api.bufferapp.com/1/updates/create.json",
                data={
                    "access_token": settings.BUFFER_ACCESS_TOKEN,
                    "text": text,
                    "profile_ids[]": ids,
                },
            )
        r.raise_for_status()
        return {"posted": True, "channel": channel, "response": r.json()}
    except Exception as exc:
        logger.warning("[social] buffer failed: %s", exc)
        return {"posted": False, "error": str(exc)}


async def _post_linkedin(text: str) -> dict:
    if not settings.LINKEDIN_ACCESS_TOKEN or not settings.LINKEDIN_AUTHOR_URN:
        return {"posted": False, "reason": "linkedin not configured"}
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.post(
                "https://api.linkedin.com/v2/ugcPosts",
                headers={
                    "Authorization": f"Bearer {settings.LINKEDIN_ACCESS_TOKEN}",
                    "Content-Type": "application/json",
                    "X-Restli-Protocol-Version": "2.0.0",
                },
                json={
                    "author": settings.LINKEDIN_AUTHOR_URN,
                    "lifecycleState": "PUBLISHED",
                    "specificContent": {
                        "com.linkedin.ugc.ShareContent": {
                            "shareCommentary": {"text": text},
                            "shareMediaCategory": "NONE",
                        }
                    },
                    "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
                },
            )
        r.raise_for_status()
        return {"posted": True, "id": r.headers.get("x-restli-id")}
    except Exception as exc:
        logger.warning("[social] linkedin failed: %s", exc)
        return {"posted": False, "error": str(exc)}


async def _post_twitter(text: str) -> dict:
    if not settings.TWITTER_BEARER_TOKEN:
        return {"posted": False, "reason": "twitter not configured"}
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.post(
                "https://api.twitter.com/2/tweets",
                headers={
                    "Authorization": f"Bearer {settings.TWITTER_BEARER_TOKEN}",
                    "Content-Type": "application/json",
                },
                json={"text": text[:280]},
            )
        r.raise_for_status()
        return {"posted": True, "id": r.json().get("data", {}).get("id")}
    except Exception as exc:
        logger.warning("[social] twitter failed: %s", exc)
        return {"posted": False, "error": str(exc)}


async def publish_posts(posts: dict) -> dict:
    if not settings.ENABLE_SOCIAL_POSTING:
        return {k: {"posted": False, "reason": "disabled"} for k in posts}

    results: dict[str, dict] = {}

    if settings.BUFFER_ACCESS_TOKEN and settings.BUFFER_PROFILE_IDS:
        for ch, text in posts.items():
            results[ch] = await _post_buffer(text, ch) if text else {"posted": False, "reason": "empty"}
        return results

    if posts.get("linkedin"):
        results["linkedin"] = await _post_linkedin(posts["linkedin"])
    if posts.get("twitter"):
        results["twitter"] = await _post_twitter(posts["twitter"])
    if posts.get("facebook"):
        results["facebook"] = {"posted": False, "reason": "use Buffer for Facebook"}
    return results