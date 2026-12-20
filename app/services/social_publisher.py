# app/services/social_publisher.py
"""
Publishes posts via Buffer (preferred) or direct LinkedIn/Twitter.
With no credentials set, returns `{"posted": False, "reason": ...}` — never
crashes, so the pipeline runs in dev with zero config.
"""
import logging
import re
import hashlib
import hmac
import json
import secrets
import time
import ipaddress
import socket
import asyncio
from urllib.parse import urlsplit

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)
_seen_nonces: dict[str, float] = {}


def _signature(message: str) -> str:
    return hmac.new((settings.N8N_SOCIAL_WEBHOOK_TOKEN or "").encode(), message.encode(), hashlib.sha256).hexdigest()


def _body_hash(body: bytes) -> str:
    try:
        body = json.dumps(json.loads(body), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    except (ValueError, UnicodeDecodeError):
        pass
    return hashlib.sha256(body).hexdigest()


def _signed_payload(payload: dict) -> dict:
    timestamp = str(int(time.time()))
    nonce = secrets.token_hex(16)
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
    return {
        "X-RubicHR-Timestamp": timestamp,
        "X-RubicHR-Nonce": nonce,
        "X-RubicHR-Signature": _signature(f"{timestamp}.{nonce}.{_body_hash(body)}"),
    }


def validate_social_webhook(body: bytes, timestamp: str | None, nonce: str | None, signature: str | None) -> bool:
    if not settings.N8N_SOCIAL_WEBHOOK_TOKEN or not timestamp or not nonce or not signature:
        return False
    if not timestamp.isdigit() or not re.fullmatch(r"[a-f0-9]{32}", nonce):
        return False
    now = time.time()
    if abs(now - int(timestamp)) > 300:
        return False
    if not hmac.compare_digest(signature, _signature(f"{timestamp}.{nonce}.{_body_hash(body)}")):
        return False
    for key, expiry in list(_seen_nonces.items()):
        if expiry < now:
            del _seen_nonces[key]
    if nonce in _seen_nonces:
        return False
    _seen_nonces[nonce] = now + 300
    return True


def social_callback_token(post_id: int) -> str:
    expiry = str(int(time.time()) + 7 * 24 * 3600)
    return f"{expiry}.{_signature(f'callback:{post_id}:{expiry}')}"


def valid_social_callback(post_id: int, token: str | None) -> bool:
    if not token or not settings.N8N_SOCIAL_WEBHOOK_TOKEN:
        return False
    expiry, separator, signature = token.partition(".")
    return bool(separator and expiry.isdigit() and int(expiry) > time.time()
                and hmac.compare_digest(signature, _signature(f"callback:{post_id}:{expiry}")))


def _linkedin_author() -> str:
    author = (settings.LINKEDIN_AUTHOR_URN or "").strip()
    legacy_company = re.fullmatch(r"urn:li:company:(\d+)", author)
    if legacy_company:
        return f"urn:li:organization:{legacy_company.group(1)}"
    return author


def _is_organization_author(author: str) -> bool:
    return bool(re.fullmatch(r"urn:li:organization:\d+", author))


def _linkedin_headers() -> dict:
    return {
        "Authorization": f"Bearer {settings.LINKEDIN_ACCESS_TOKEN}",
        "X-Restli-Protocol-Version": "2.0.0",
        "Linkedin-Version": settings.LINKEDIN_API_VERSION,
    }


def n8n_social_configured() -> bool:
    url = settings.N8N_SOCIAL_WEBHOOK_URL
    if not url or not settings.N8N_SOCIAL_WEBHOOK_TOKEN:
        return False
    parsed = urlsplit(url)
    return parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password


async def _post_linkedin_n8n(text: str, post_id: int | None = None, extras: dict | None = None) -> dict:
    if not n8n_social_configured():
        return {
            "posted": False, "error_code": "n8n_not_configured",
            "error": "Configure an HTTPS n8n social webhook and its bearer token.",
        }
    try:
        logger.info("Sending LinkedIn post %s to n8n webhook %s", post_id, settings.N8N_SOCIAL_WEBHOOK_URL)
        payload = {"platform": "linkedin", "content": text, "author": _linkedin_author()}
        if extras:
            payload.update({key: extras[key] for key in ("media_url", "media_alt", "title") if extras.get(key)})
            if payload.get("media_url") and urlsplit(payload["media_url"]).hostname in {"localhost", "127.0.0.1"}:
                return {"posted": False, "error_code": "invalid_media",
                        "error": "Use a publicly accessible HTTPS image URL for n8n, not a localhost upload."}
        if post_id is not None:
            payload.update({"post_id": post_id, "callback_token": social_callback_token(post_id)})
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                settings.N8N_SOCIAL_WEBHOOK_URL,
                headers={"Content-Type": "application/json", **_signed_payload(payload)},
                content=json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode(),
            )
        if response.status_code in {401, 403}:
            return {"posted": False, "error_code": "n8n_authentication_failed",
                    "error": "n8n rejected the signed webhook request. Check N8N_SOCIAL_WEBHOOK_TOKEN."}
        if response.status_code == 503:
            return {"posted": False, "error_code": "n8n_validation_unavailable",
                    "error": "n8n could not reach HRMS webhook validation. Deploy the latest backend and confirm the public API is reachable."}
        if response.status_code not in {200, 202}:
            return {"posted": False, "error_code": "n8n_failed",
                    "error": f"n8n returned HTTP {response.status_code}. Check its execution; do not retry until you know whether LinkedIn published."}
        body = response.json()
        if isinstance(body, list) and len(body) == 1:
            body = body[0]
        if isinstance(body, dict) and isinstance(body.get("json"), dict):
            body = body["json"]
        if not isinstance(body, dict):
            return {"posted": False, "error_code": "n8n_invalid_response",
                    "error": "n8n returned no publishing result. Check its execution before retrying."}
        if body.get("pending") is True:
            return {"posted": False, "pending": True, "reason": "Queued for approval in n8n"}
        if not isinstance(body.get("posted"), bool):
            return {"posted": False, "error_code": "n8n_invalid_response",
                    "error": "n8n returned no publishing result. Check its execution before retrying."}
        if body["posted"]:
            return {"posted": True, "id": body.get("id") if isinstance(body.get("id"), str) else None}
        error_code = body.get("error_code")
        if error_code not in {"authentication_failed", "insufficient_permissions", "invalid_author",
                              "n8n_not_configured", "n8n_failed"}:
            error_code = "n8n_failed"
        return {"posted": False, "error_code": error_code,
                "error": "n8n did not publish to LinkedIn. Check the workflow execution and LinkedIn permissions."}
    except (httpx.RequestError, ValueError):
        return {"posted": False, "error_code": "n8n_unconfirmed",
                "error": "Could not confirm the n8n result. Check its execution before retrying; LinkedIn may have published."}


async def probe_n8n_webhook() -> dict:
    if not n8n_social_configured():
        return {"configured": False, "reachable": False, "message": "Configure N8N_SOCIAL_WEBHOOK_URL and N8N_SOCIAL_WEBHOOK_TOKEN."}
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(settings.N8N_SOCIAL_WEBHOOK_URL, json={"probe": True})
        if response.status_code == 401:
            return {"configured": True, "reachable": True, "message": "Webhook reachable; unsigned probe correctly rejected."}
        if response.status_code == 503:
            return {"configured": True, "reachable": True, "message": "Webhook reachable, but HRMS validation is unavailable. Deploy the latest backend and check the public API."}
        return {"configured": True, "reachable": False, "message": f"Unexpected webhook response: HTTP {response.status_code}."}
    except httpx.RequestError:
        return {"configured": True, "reachable": False, "message": "Could not reach the n8n webhook. Check the URL and network connectivity."}


def _linkedin_error(response: httpx.Response, text: str) -> str:
    detail = ""
    try:
        body = response.json()
    except ValueError:
        body = None
    if isinstance(body, dict) and isinstance(body.get("message"), str):
        detail = body["message"]
        for value in (settings.LINKEDIN_ACCESS_TOKEN, settings.LINKEDIN_AUTHOR_URN, text):
            if value:
                detail = re.sub(re.escape(value), "[redacted]", detail, flags=re.IGNORECASE)
        detail = re.sub(r"https?://\S+|\burn:li:\S+|\b[\w.+-]+@[\w.-]+\.\w+\b", "[redacted]", detail, flags=re.IGNORECASE)
        detail = re.sub(r"\b[A-Za-z0-9_-]{32,}\b", "[redacted]", detail)
        detail = " ".join(detail.split())[:400]
    return f"LinkedIn rejected the post (HTTP {response.status_code})" + (f": {detail}" if detail else ". Check LinkedIn account permissions and author URN.")


async def _post_buffer(text: str, channel: str, extras: dict | None = None) -> dict:
    if not settings.BUFFER_ACCESS_TOKEN or not settings.BUFFER_PROFILE_IDS:
        return {"posted": False, "reason": "buffer not configured"}
    ids = [p.strip() for p in settings.BUFFER_PROFILE_IDS.split(",") if p.strip()]
    if not ids:
        return {"posted": False, "reason": "no profile ids"}
    data = {"access_token": settings.BUFFER_ACCESS_TOKEN, "text": text, "profile_ids[]": ids}
    if extras and extras.get("media_url"):
        data["media[photo]"] = extras["media_url"]
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.post(
                "https://api.bufferapp.com/1/updates/create.json",
                data=data,
            )
        r.raise_for_status()
        return {"posted": True, "channel": channel, "response": r.json()}
    except Exception as exc:
        logger.warning("[social] buffer failed: %s", exc)
        return {"posted": False, "error": str(exc)}


async def _upload_linkedin_image(client: httpx.AsyncClient, author: str, url: str) -> str:
    parsed = urlsplit(url)
    host = parsed.hostname
    if parsed.scheme != "https" or not host or parsed.username or parsed.password or host == "localhost":
        raise ValueError("Image URL must be publicly accessible over HTTPS")
    addresses = await asyncio.to_thread(socket.getaddrinfo, host, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise ValueError("Image URL must resolve to a public address")
    media = await client.get(url, follow_redirects=False)
    media.raise_for_status()
    if len(media.content) > 5 * 1024 * 1024:
        raise ValueError("LinkedIn images must be at most 5 MB")
    content_type = media.headers.get("content-type", "").split(";")[0]
    if content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise ValueError("LinkedIn images must be JPEG, PNG or WebP")
    init = await client.post("https://api.linkedin.com/rest/images?action=initializeUpload",
                             headers=_linkedin_headers(), json={"initializeUploadRequest": {"owner": author}})
    init.raise_for_status()
    value = init.json()["value"]
    uploaded = await client.put(value["uploadUrl"], headers={"Authorization": f"Bearer {settings.LINKEDIN_ACCESS_TOKEN}",
                                                           "Content-Type": content_type}, content=media.content)
    uploaded.raise_for_status()
    return value["image"]


def _linkedin_image_title(extras: dict | None) -> str:
    extras = extras or {}
    return (extras.get("title") or extras.get("media_alt") or "RubicHR").strip()[:200] or "RubicHR"


async def _post_linkedin(text: str, extras: dict | None = None) -> dict:
    author = _linkedin_author()
    if not settings.LINKEDIN_ACCESS_TOKEN or not author:
        return {"posted": False, "reason": "linkedin not configured"}
    organization = _is_organization_author(author)
    if not organization and not re.fullmatch(r"urn:li:person:[A-Za-z0-9_-]+", author):
        return {
            "posted": False,
            "error": "Invalid LinkedIn author URN. Use urn:li:organization:<numeric company ID> or urn:li:person:<member ID>.",
            "error_code": "invalid_author",
        }
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            image = None
            if extras and extras.get("media_url"):
                if not organization:
                    return {"posted": False, "error_code": "invalid_media",
                            "error": "Image publishing is available for LinkedIn company pages."}
                image = await _upload_linkedin_image(c, author, extras["media_url"])
            r = await c.post(
                "https://api.linkedin.com/rest/posts" if organization else "https://api.linkedin.com/v2/ugcPosts",
                headers={**_linkedin_headers(), "Content-Type": "application/json"},
                json={
                    "author": author,
                    "lifecycleState": "PUBLISHED",
                    "commentary": text,
                    "visibility": "PUBLIC",
                    "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
                    "isReshareDisabledByAuthor": False,
                    **({"content": {"media": {"id": image, "title": _linkedin_image_title(extras),
                                               "altText": extras.get("media_alt") or ""}}} if image else {}),
                } if organization else {
                    "author": author,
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
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 401:
            logger.warning("[social] LinkedIn authentication failed (HTTP 401)")
            return {
                "posted": False,
                "error": "LinkedIn authentication failed (HTTP 401). Renew the access token and restart the backend.",
                "error_code": "authentication_failed",
            }
        if exc.response.status_code == 403:
            logger.warning("[social] LinkedIn rejected a post due to insufficient permissions (HTTP 403)")
            return {
                "posted": False,
                "error": (
                    "LinkedIn denied organization posting (HTTP 403). Check w_organization_social and "
                    "the connected member's company-page role (Administrator, Content Admin or Direct Sponsored Content Poster)."
                    if organization else "LinkedIn rejected the post because the token lacks w_member_social publishing permission."
                ),
                "error_code": "insufficient_permissions",
            }
        message = _linkedin_error(exc.response, text)
        logger.warning("[social] LinkedIn rejected a post (HTTP %s)", exc.response.status_code)
        return {"posted": False, "error": message}
    except httpx.RequestError as exc:
        logger.warning("[social] LinkedIn request failed: %s", type(exc).__name__)
        return {"posted": False, "error": "Could not connect to LinkedIn. Check server connectivity and retry."}
    except (ValueError, KeyError) as exc:
        return {"posted": False, "error_code": "invalid_media", "error": str(exc) or "Invalid LinkedIn image response"}


async def verify_linkedin_connection() -> dict:
    """Validate token and author identity without publishing anything."""
    if not settings.LINKEDIN_ACCESS_TOKEN:
        return {
            "verified": False,
            "error_code": "not_configured",
            "message": "LINKEDIN_ACCESS_TOKEN is not configured.",
        }
    configured_urn = _linkedin_author()
    if configured_urn and not (_is_organization_author(configured_urn) or re.fullmatch(r"urn:li:person:[A-Za-z0-9_-]+", configured_urn)):
        return {"verified": False, "error_code": "invalid_author", "message": "Use urn:li:organization:<numeric ID> for a company page, or urn:li:person:<member ID>."}
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(
                "https://api.linkedin.com/v2/userinfo",
                headers={"Authorization": f"Bearer {settings.LINKEDIN_ACCESS_TOKEN}"},
            )
        if response.status_code == 401:
            return {
                "verified": False,
                "error_code": "authentication_failed",
                "message": "LinkedIn rejected the token. Renew it and restart the backend.",
            }
        if response.status_code == 403:
            return {
                "verified": False,
                "error_code": "insufficient_permissions",
                "message": "The token lacks openid/profile permissions. For a company page, also request w_organization_social.",
            }
        if response.status_code != 200:
            return {
                "verified": False,
                "error_code": "verification_failed",
                "message": f"LinkedIn identity verification failed (HTTP {response.status_code}).",
            }
        if _is_organization_author(configured_urn):
            return {
                "verified": True,
                "error_code": None,
                "message": "LinkedIn member token verified. Company-page access and w_organization_social must still be confirmed by a manual post.",
                "author_urn": configured_urn,
            }
        body = response.json()
        sub = body.get("sub")
        if not sub:
            return {
                "verified": False,
                "error_code": "identity_missing",
                "message": "LinkedIn did not return a member identity.",
            }
        expected_urn = f"urn:li:person:{sub}"
        if not configured_urn:
            return {
                "verified": False,
                "error_code": "author_not_configured",
                "message": f"Set LINKEDIN_AUTHOR_URN to {expected_urn}.",
                "member_urn": expected_urn,
            }
        if configured_urn != expected_urn:
            return {
                "verified": False,
                "error_code": "author_mismatch",
                "message": "LINKEDIN_AUTHOR_URN does not belong to the connected member.",
                "member_urn": expected_urn,
            }
        return {
            "verified": True,
            "error_code": None,
            "message": "LinkedIn token and author identity verified.",
            "member_urn": expected_urn,
        }
    except httpx.RequestError:
        return {
            "verified": False,
            "error_code": "connection_failed",
            "message": "Could not reach LinkedIn. Check server connectivity and retry.",
        }


async def _post_twitter(text: str, extras: dict | None = None) -> dict:
    if not settings.TWITTER_BEARER_TOKEN:
        return {"posted": False, "reason": "twitter not configured"}
    if extras and extras.get("media_url"):
        return {"posted": False, "error_code": "unsupported_media",
                "error": "X image publishing requires OAuth 1.0a user media upload; use LinkedIn or Buffer for this image."}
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


async def publish_posts(posts: dict, post_id: int | None = None, extras: dict | None = None) -> dict:
    if not settings.ENABLE_SOCIAL_POSTING:
        return {k: {"posted": False, "reason": "disabled"} for k in posts}

    results: dict[str, dict] = {}

    if settings.BUFFER_ACCESS_TOKEN and settings.BUFFER_PROFILE_IDS:
        for ch, text in posts.items():
            if ch == "linkedin" and (settings.N8N_SOCIAL_WEBHOOK_URL or settings.N8N_SOCIAL_WEBHOOK_TOKEN):
                results[ch] = await _post_linkedin_n8n(text, post_id, extras) if text else {"posted": False, "reason": "empty"}
            else:
                results[ch] = await _post_buffer(text, ch, extras) if text and extras and extras.get("media_url") else await _post_buffer(text, ch) if text else {"posted": False, "reason": "empty"}
        return results

    if posts.get("linkedin"):
        if settings.N8N_SOCIAL_WEBHOOK_URL or settings.N8N_SOCIAL_WEBHOOK_TOKEN:
            results["linkedin"] = await _post_linkedin_n8n(posts["linkedin"], post_id, extras)
        else:
            results["linkedin"] = await _post_linkedin(posts["linkedin"], extras) if extras and extras.get("media_url") else await _post_linkedin(posts["linkedin"])
    if posts.get("twitter"):
        results["twitter"] = await _post_twitter(posts["twitter"], extras) if extras and extras.get("media_url") else await _post_twitter(posts["twitter"])
    if posts.get("facebook"):
        results["facebook"] = {"posted": False, "reason": "use Buffer for Facebook"}
    return results