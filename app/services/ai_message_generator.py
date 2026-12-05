# app/services/ai_message_generator.py
"""
Gemini-backed AI message generation.
Falls back to deterministic templates when the key is missing or the API fails.
"""
import logging

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)


def _fn(name: str | None) -> str:
    return (name or "there").split(" ")[0] or "there"


def _tpl_received(candidate, job, apply_url):
    return (
        f"Hi {_fn(candidate.name)},\n\n"
        f"Thanks for applying to the {job.title} role. We've received your "
        f"application and our team will review it shortly.\n\n"
        f"Track your application status here:\n{apply_url}\n\n"
        f"We'll be in touch soon.\n\n— HR Team"
    )


def _tpl_interview(candidate, job, interview, interviewer_name, when_str):
    extra = ""
    if interview.meeting_link:
        extra += f"\nJoin link: {interview.meeting_link}"
    if interviewer_name:
        extra += f"\nInterviewer: {interviewer_name}"
    return (
        f"Hi {_fn(candidate.name)},\n\n"
        f"Your {interview.round_name} for the {job.title} role is scheduled "
        f"for {when_str}.\n\nMode: {interview.mode}{extra}\n\n"
        f"Reply to this email if you need to reschedule.\n\n— HR Team"
    )


def _tpl_offer(candidate, job, offer):
    return (
        f"Hi {_fn(candidate.name)},\n\n"
        f"We're delighted to extend an offer for the {job.title} role.\n\n"
        f"CTC: ₹{int(offer.ctc):,}\n"
        f"Designation: {offer.designation or job.title}\n"
        f"Start date: {offer.start_date or 'To be confirmed'}\n\n"
        f"Please respond via your application portal.\n\n— HR Team"
    )


async def generate_application_received(candidate, job) -> str:
    apply_url = f"{settings.PUBLIC_CAREERS_URL}/{job.slug}"
    if not settings.ENABLE_AI_MESSAGES or not settings.GEMINI_API_KEY:
        return _tpl_received(candidate, job, apply_url)
    prompt = (
        "You are an HR assistant. Write a warm, concise plain-text email body "
        "acknowledging a job application. No subject, no markdown. Include the "
        "candidate's first name, the role, and the tracking URL. Under 120 words. "
        f"End with '— HR Team'.\n\nCandidate first name: {_fn(candidate.name)}\n"
        f"Role: {job.title}\nTracking URL: {apply_url}"
    )
    try:
        return await gemini_complete(prompt)
    except Exception as exc:
        logger.warning("[ai] received fallback: %s", exc)
        return _tpl_received(candidate, job, apply_url)


async def generate_interview_scheduled(candidate, job, interview, interviewer_name, when_str) -> str:
    if not settings.ENABLE_AI_MESSAGES or not settings.GEMINI_API_KEY:
        return _tpl_interview(candidate, job, interview, interviewer_name, when_str)
    prompt = (
        "You are an HR assistant. Write a plain-text interview-confirmation "
        "email body. No subject, no markdown. Professional and welcoming, under "
        "120 words. End with '— HR Team'.\n\n"
        f"Candidate first name: {_fn(candidate.name)}\nRole: {job.title}\n"
        f"Round: {interview.round_name}\nWhen: {when_str}\n"
        f"Mode: {interview.mode}\nMeeting link: {interview.meeting_link or 'N/A'}\n"
        f"Interviewer: {interviewer_name or 'To be confirmed'}"
    )
    try:
        return await gemini_complete(prompt)
    except Exception as exc:
        logger.warning("[ai] interview fallback: %s", exc)
        return _tpl_interview(candidate, job, interview, interviewer_name, when_str)


async def generate_offer(candidate, job, offer) -> str:
    if not settings.ENABLE_AI_MESSAGES or not settings.GEMINI_API_KEY:
        return _tpl_offer(candidate, job, offer)
    prompt = (
        "You are an HR assistant. Write a plain-text offer-letter email body. "
        "No subject, no markdown. Warm, professional, under 150 words. Include "
        "CTC, designation, and start date. End with '— HR Team'.\n\n"
        f"Candidate first name: {_fn(candidate.name)}\nRole: {job.title}\n"
        f"Designation: {offer.designation or job.title}\n"
        f"CTC: ₹{int(offer.ctc):,}\n"
        f"Start date: {offer.start_date or 'To be confirmed'}"
    )
    try:
        return await gemini_complete(prompt)
    except Exception as exc:
        logger.warning("[ai] offer fallback: %s", exc)
        return _tpl_offer(candidate, job, offer)


# ---------------------------------------------------------------------------
# Public Gemini helper (reused by ai_post_generator)
# ---------------------------------------------------------------------------
async def gemini_complete(prompt: str, temperature: float = 0.6) -> str:
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    # Try SDK first
    try:
        from google import genai  # type: ignore
        from google.genai import types
        import asyncio

        def _sync():
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            resp = client.models.generate_content(
                model=settings.GEMINI_MODEL, contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=500,
                ),
            )
            return (getattr(resp, "text", "") or "").strip()

        text = await asyncio.to_thread(_sync)
        if text:
            return text
        raise RuntimeError("empty Gemini SDK response")
    except ImportError:
        pass

    # Fall back to plain HTTP
    url = GEMINI_ENDPOINT.format(model=settings.GEMINI_MODEL)
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "maxOutputTokens": 500},
    }
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(url, params={"key": settings.GEMINI_API_KEY}, json=payload,
                         headers={"Content-Type": "application/json"})
    r.raise_for_status()
    data = r.json()
    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError) as exc:
        raise RuntimeError(f"unexpected Gemini response: {data}") from exc
    if not text:
        raise RuntimeError("empty Gemini response")
    return text