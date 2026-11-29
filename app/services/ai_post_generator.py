# app/services/ai_post_generator.py
"""
Social post copy — AI-generated via Gemini (free), with a template fallback.
Reuses `gemini_complete` from ai_message_generator so keys are handled once.
"""
import json
import logging

from app.core.config import settings
from app.services.ai_message_generator import gemini_complete

logger = logging.getLogger(__name__)


def _template(job) -> dict:
    salary = ""
    if job.salary_min:
        lo = int(job.salary_min)
        hi = int(job.salary_max) if job.salary_max else lo
        salary = f"₹{lo:,}–₹{hi:,}"
    location = job.location or "Remote"
    openings = f"{job.openings} opening{'s' if job.openings > 1 else ''}"
    key_reqs = ""
    if job.requirements:
        reqs = [
            r.strip("-•* ").strip()
            for r in job.requirements.splitlines() if r.strip()
        ]
        key_reqs = "\n".join(f"• {r}" for r in reqs[:5])
    url = f"{settings.PUBLIC_CAREERS_URL}/{job.slug}"
    linkedin = (
        f"🚀 We're hiring: {job.title}\n\n"
        f"📍 {location} · {job.employment_type} · {openings}\n"
        f"{'💰 ' + salary if salary else ''}\n\n"
        f"{job.description or ''}\n\n{key_reqs}\n\n"
        f"👉 Apply now: {url}\n\n"
        f"#hiring #jobs #{job.title.replace(' ', '')} #careers"
    )
    twitter = (
        f"🚀 We're hiring {job.title} in {location}!\n"
        f"{openings} · {job.employment_type}\n"
        f"Apply → {url}"
    )
    return {"linkedin": linkedin, "twitter": twitter, "facebook": linkedin}


async def generate_social_posts(job) -> dict:
    if not settings.ENABLE_AI_MESSAGES or not settings.GEMINI_API_KEY:
        return _template(job)

    url = f"{settings.PUBLIC_CAREERS_URL}/{job.slug}"
    prompt = (
        "Write social-media posts for this job opening. Return ONLY valid JSON "
        "with keys `linkedin`, `twitter`, `facebook`. LinkedIn ≤ 1300 chars, "
        "Twitter ≤ 280 chars (include the URL), Facebook ≤ 600 chars. "
        "Professional, energetic. 3–5 hashtags on LinkedIn/Facebook, 1–2 on Twitter.\n\n"
        + json.dumps({
            "title": job.title,
            "department": job.department,
            "location": job.location or "Remote",
            "employment_type": job.employment_type,
            "openings": job.openings,
            "salary_min": float(job.salary_min) if job.salary_min else None,
            "salary_max": float(job.salary_max) if job.salary_max else None,
            "description": job.description,
            "requirements": job.requirements,
            "apply_url": url,
        }, ensure_ascii=False)
    )
    try:
        raw = await gemini_complete(prompt, temperature=0.7)
        # Strip any ``` fences Gemini sometimes adds
        raw = raw.strip().strip("`").strip()
        if raw.startswith("json"):
            raw = raw[4:].strip()
        parsed = json.loads(raw)
        out = {k: (parsed.get(k) or "").strip() for k in ("linkedin", "twitter", "facebook")}
        if not out["linkedin"]:
            return _template(job)
        return out
    except Exception as exc:
        logger.warning("[ai] social post fallback: %s", exc)
        return _template(job)