from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.exceptions import BadRequestError
from app.services import platform_social_service as social
from app.services import social_publisher


@pytest.fixture(autouse=True)
def isolated_social_config(monkeypatch):
    monkeypatch.setattr(social.settings, "N8N_SOCIAL_WEBHOOK_URL", None)
    monkeypatch.setattr(social.settings, "SOCIAL_HUB_DEMO_MODE", False)
    monkeypatch.setattr(social.settings, "ENABLE_SOCIAL_POSTING", True)


async def _factory():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.execute(text("""CREATE TABLE platform_social_posts (
            id INTEGER PRIMARY KEY, content TEXT NOT NULL, platforms JSON NOT NULL,
            status TEXT NOT NULL, source TEXT NOT NULL, scheduled_at DATETIME,
            published_at DATETIME, results JSON, created_by INTEGER,
            extras JSON,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)"""))
        await conn.execute(text("""CREATE TABLE platform_social_settings (
            id INTEGER PRIMARY KEY, auto_enabled BOOLEAN NOT NULL, interval_hours INTEGER NOT NULL,
            platforms JSON NOT NULL, last_auto_at DATETIME, template_index INTEGER NOT NULL)"""))
    return engine, async_sessionmaker(engine, expire_on_commit=False)


@pytest.mark.asyncio
async def test_manual_post_results_and_scheduling():
    engine, factory = await _factory()
    try:
        async with factory() as session:
            with pytest.raises(BadRequestError):
                await social.create_post(session, {"content": "x", "platforms": []}, 1)
            with pytest.raises(BadRequestError):
                await social.create_post(
                    session, {"content": "hi", "platforms": ["twitter"], "action": "schedule"}, 1)

            fake = AsyncMock(return_value={
                "twitter": {"posted": True}, "linkedin": {"posted": False, "reason": "linkedin not configured"}})
            with patch.object(social, "publish_posts", fake):
                post = await social.create_post(
                    session, {"content": "hello", "platforms": ["twitter", "linkedin"], "action": "now"}, 1)
                assert post["status"] == "partial"
                assert post["results"]["linkedin"]["message"] == "linkedin not configured"

                due = await social.create_post(session, {
                    "content": "later", "platforms": ["twitter"], "action": "schedule",
                    "scheduled_at": datetime.utcnow() - timedelta(minutes=1)}, 1)
                future = await social.create_post(session, {
                    "content": "future", "platforms": ["twitter"], "action": "schedule",
                    "scheduled_at": datetime.utcnow() + timedelta(days=1)}, 1)
                assert await social.publish_due(session) == 1
            posts = {p["id"]: p for p in await social.list_posts(session)}
            assert posts[due["id"]]["status"] == "published"
            assert posts[future["id"]]["status"] == "scheduled"
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_cannot_republish_successful_or_partial_posts():
    engine, factory = await _factory()
    try:
        async with factory() as session:
            fake = AsyncMock(return_value={
                "twitter": {"posted": True}, "linkedin": {"posted": False, "reason": "not configured"},
            })
            with patch.object(social, "publish_posts", fake):
                partial = await social.create_post(
                    session, {"content": "test", "platforms": ["twitter", "linkedin"], "action": "now"}, 1)
                published = await social.create_post(
                    session, {"content": "test", "platforms": ["twitter"], "action": "now"}, 1)
                for post in (partial, published):
                    with pytest.raises(BadRequestError):
                        await social.publish_by_id(session, post["id"])
                assert fake.await_count == 2
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_auto_promotion_respects_toggle_and_interval():
    engine, factory = await _factory()
    try:
        async with factory() as session:
            fake = AsyncMock(return_value={"twitter": {"posted": True}})
            with patch.object(social, "publish_posts", fake), \
                    patch.object(social.settings, "ENABLE_AI_MESSAGES", False):
                assert await social.run_auto_promotion(session) is None
                await social.update_settings(
                    session, {"auto_enabled": True, "interval_hours": 12, "platforms": ["twitter"]})
                first = await social.run_auto_promotion(session)
                assert first["source"] == "auto" and first["status"] == "published"
                assert await social.run_auto_promotion(session) is None
                second = await social.run_auto_promotion(session, force=True)
                assert second["content"] != first["content"]
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_auto_promotion_pauses_after_linkedin_auth_failure():
    engine, factory = await _factory()
    try:
        async with factory() as session:
            fake = AsyncMock(return_value={
                "linkedin": {"posted": False, "error": "Authentication failed", "error_code": "authentication_failed"}
            })
            with patch.object(social, "publish_posts", fake), \
                    patch.object(social.settings, "SOCIAL_HUB_DEMO_MODE", False), \
                    patch.object(social.settings, "ENABLE_AI_MESSAGES", False):
                await social.update_settings(session, {"auto_enabled": True, "platforms": ["linkedin"]})
                post = await social.run_auto_promotion(session)
                assert post["status"] == "failed"
                assert post["results"]["linkedin"]["error_code"] == "authentication_failed"
                assert (await social.read_settings(session))["auto_enabled"] is False
                assert await social.run_auto_promotion(session) is None
                fake.assert_awaited_once()
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_demo_posts_never_call_publisher_and_can_be_retried():
    engine, factory = await _factory()
    try:
        async with factory() as session:
            fake = AsyncMock(return_value={"twitter": {"posted": True}})
            with patch.object(social, "publish_posts", fake), \
                    patch.object(social.settings, "SOCIAL_HUB_DEMO_MODE", True), \
                    patch.object(social.settings, "ENABLE_SOCIAL_POSTING", True), \
                    patch.object(social.settings, "ENABLE_AI_MESSAGES", False):
                assert social.channel_status()["demo"] is True
                post = await social.create_post(
                    session, {"content": "demo", "platforms": ["twitter"], "action": "now"}, 1)
                assert post["status"] == "demo"
                assert post["published_at"] is None
                assert post["results"]["twitter"] == {"posted": False, "message": "Demo only - not sent"}
                due = await social.create_post(session, {
                    "content": "scheduled demo", "platforms": ["twitter"], "action": "schedule",
                    "scheduled_at": datetime.utcnow() - timedelta(minutes=1)}, 1)
                assert await social.publish_due(session) == 1
                assert (await social._get(session, due["id"])).status == "demo"
                auto = await social.run_auto_promotion(session, force=True)
                assert auto["status"] == "demo"
                fake.assert_not_awaited()
            with patch.object(social, "publish_posts", fake), \
                    patch.object(social.settings, "SOCIAL_HUB_DEMO_MODE", False):
                retried = await social.publish_by_id(session, post["id"])
                assert retried["status"] == "published"
                fake.assert_awaited_once()
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_linkedin_reports_rejection_without_exposing_credentials(monkeypatch):
    token = "example-test-token"
    author = "urn:li:person:example-person"
    content = "Test post text"
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_ACCESS_TOKEN", token)
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", author)
    request = httpx.Request("POST", "https://api.linkedin.com/v2/ugcPosts")
    response = httpx.Response(422, request=request, json={
        "message": f"Author cannot publish: {author}; token {token}; content {content}"
    })
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = response
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)
    result = await social_publisher._post_linkedin(content)
    assert result["posted"] is False
    assert "HTTP 422" in result["error"]
    assert "Author cannot publish" in result["error"]
    assert token not in result["error"]
    assert author not in result["error"]
    assert content not in result["error"]


@pytest.mark.asyncio
async def test_linkedin_handles_non_json_error(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_ACCESS_TOKEN", "test-token")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", "urn:li:person:test")
    request = httpx.Request("POST", "https://api.linkedin.com/v2/ugcPosts")
    response = httpx.Response(422, request=request, text="unstructured response")
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = response
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)
    result = await social_publisher._post_linkedin("test")
    assert result["posted"] is False
    assert "HTTP 422" in result["error"]
    assert "unstructured response" not in result["error"]


@pytest.mark.asyncio
async def test_linkedin_authentication_failure_has_actionable_code(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_ACCESS_TOKEN", "test-token")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", "urn:li:person:test")
    request = httpx.Request("POST", "https://api.linkedin.com/v2/ugcPosts")
    response = httpx.Response(401, request=request)
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = response
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)
    result = await social_publisher._post_linkedin("test")
    assert result["posted"] is False
    assert result["error_code"] == "authentication_failed"
    assert "Renew the access token" in result["error"]


@pytest.mark.asyncio
async def test_linkedin_connection_verification_checks_author(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_ACCESS_TOKEN", "test-token")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", "urn:li:person:8675309")
    request = httpx.Request("GET", "https://api.linkedin.com/v2/userinfo")
    response = httpx.Response(200, request=request, json={"sub": "real-member-id"})
    client = AsyncMock()
    client.__aenter__.return_value.get.return_value = response
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)

    result = await social_publisher.verify_linkedin_connection()

    assert result["verified"] is False
    assert result["error_code"] == "author_mismatch"
    assert result["member_urn"] == "urn:li:person:real-member-id"


@pytest.mark.asyncio
async def test_linkedin_company_urn_is_not_compared_to_member_identity(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_ACCESS_TOKEN", "test-token")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", "urn:li:organization:123456")
    request = httpx.Request("GET", "https://api.linkedin.com/v2/userinfo")
    client = AsyncMock()
    client.__aenter__.return_value.get.return_value = httpx.Response(200, request=request)
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)

    result = await social_publisher.verify_linkedin_connection()

    assert result["verified"] is True
    assert result["author_urn"] == "urn:li:organization:123456"
    assert "manual post" in result["message"]


@pytest.mark.asyncio
async def test_company_post_uses_versioned_rest_api_and_returns_id(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_ACCESS_TOKEN", "test-token")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", "urn:li:organization:123456")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_API_VERSION", "202611")
    request = httpx.Request("POST", "https://api.linkedin.com/rest/posts")
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = httpx.Response(
        201, request=request, headers={"x-restli-id": "urn:li:share:123"},
    )
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)

    result = await social_publisher._post_linkedin("Company promotion")

    assert result == {"posted": True, "id": "urn:li:share:123"}
    call = client.__aenter__.return_value.post.await_args
    assert call.args[0] == "https://api.linkedin.com/rest/posts"
    assert call.kwargs["headers"]["Linkedin-Version"] == "202611"
    assert call.kwargs["json"] == {
        "author": "urn:li:organization:123456", "commentary": "Company promotion",
        "visibility": "PUBLIC", "lifecycleState": "PUBLISHED",
        "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
        "isReshareDisabledByAuthor": False,
    }


@pytest.mark.asyncio
async def test_company_post_403_explains_organization_permissions(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_ACCESS_TOKEN", "test-token")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", "urn:li:organization:123456")
    request = httpx.Request("POST", "https://api.linkedin.com/rest/posts")
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = httpx.Response(403, request=request)
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)

    result = await social_publisher._post_linkedin("Company promotion")

    assert result["error_code"] == "insufficient_permissions"
    assert "w_organization_social" in result["error"]
    assert "company-page role" in result["error"]


@pytest.mark.asyncio
async def test_legacy_company_urn_is_normalized_for_posting_and_verification(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_ACCESS_TOKEN", "test-token")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", "urn:li:company:123456")
    client = AsyncMock()
    client.__aenter__.return_value.get.return_value = httpx.Response(
        200, request=httpx.Request("GET", "https://api.linkedin.com/v2/userinfo"), json={"sub": "member"},
    )
    client.__aenter__.return_value.post.return_value = httpx.Response(
        201, request=httpx.Request("POST", "https://api.linkedin.com/rest/posts"),
        headers={"x-restli-id": "urn:li:share:123"},
    )
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)

    assert (await social_publisher.verify_linkedin_connection())["author_urn"] == "urn:li:organization:123456"
    assert (await social_publisher._post_linkedin("promotion"))["posted"] is True
    call = client.__aenter__.return_value.post.await_args
    assert call.args[0] == "https://api.linkedin.com/rest/posts"
    assert call.kwargs["json"]["author"] == "urn:li:organization:123456"


@pytest.mark.asyncio
async def test_invalid_author_pauses_auto_promotion():
    engine, factory = await _factory()
    try:
        async with factory() as session:
            fake = AsyncMock(return_value={
                "linkedin": {"posted": False, "error": "Invalid author", "error_code": "invalid_author"},
            })
            with patch.object(social, "publish_posts", fake), \
                    patch.object(social.settings, "SOCIAL_HUB_DEMO_MODE", True), \
                    patch.object(social.settings, "ENABLE_AI_MESSAGES", False):
                await social.update_settings(session, {"auto_enabled": True, "platforms": ["linkedin"]})
            with patch.object(social, "publish_posts", fake), \
                    patch.object(social.settings, "SOCIAL_HUB_DEMO_MODE", False), \
                    patch.object(social.settings, "ENABLE_AI_MESSAGES", False):
                assert (await social.run_auto_promotion(session))["status"] == "failed"
                assert (await social.read_settings(session))["auto_enabled"] is False
                assert await social.run_auto_promotion(session) is None
                fake.assert_awaited_once()
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_n8n_routes_linkedin_and_preserves_direct_channels(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "ENABLE_SOCIAL_POSTING", True)
    monkeypatch.setattr(social_publisher.settings, "BUFFER_ACCESS_TOKEN", None)
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_URL", "https://n8n.example.test/webhook/social")
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_TOKEN", "webhook-secret")
    monkeypatch.setattr(social_publisher.settings, "LINKEDIN_AUTHOR_URN", "urn:li:organization:123")
    request = httpx.Request("POST", "https://n8n.example.test/webhook/social")
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = httpx.Response(
        200, request=request, json={"posted": True, "id": "urn:li:share:123"},
    )
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)
    direct = AsyncMock(return_value={"posted": True})
    monkeypatch.setattr(social_publisher, "_post_twitter", direct)

    result = await social_publisher.publish_posts({"linkedin": "promotion", "twitter": "promotion"})

    assert result["linkedin"] == {"posted": True, "id": "urn:li:share:123"}
    assert result["twitter"] == {"posted": True}
    direct.assert_awaited_once()
    call = client.__aenter__.return_value.post.await_args
    assert "X-RubicHR-Signature" in call.kwargs["headers"]
    import json
    assert json.loads(call.kwargs["content"]) == {
        "platform": "linkedin", "content": "promotion", "author": "urn:li:organization:123",
    }


def test_n8n_signed_webhook_rejects_replay_and_invalid_signature(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_TOKEN", "webhook-secret")
    payload = {"content": "promotion"}
    import json
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
    headers = social_publisher._signed_payload(payload)
    assert social_publisher.validate_social_webhook(
        body, headers["X-RubicHR-Timestamp"], headers["X-RubicHR-Nonce"], headers["X-RubicHR-Signature"],
    )
    assert not social_publisher.validate_social_webhook(
        body, headers["X-RubicHR-Timestamp"], headers["X-RubicHR-Nonce"], headers["X-RubicHR-Signature"],
    )
    assert not social_publisher.validate_social_webhook(
        b"tampered", headers["X-RubicHR-Timestamp"], headers["X-RubicHR-Nonce"], headers["X-RubicHR-Signature"],
    )


def test_n8n_signature_survives_json_reordering_and_whitespace(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_TOKEN", "webhook-secret")
    import json
    payload = {"platform": "linkedin", "content": "RubicHR", "post_id": 1}
    headers = social_publisher._signed_payload(payload)
    forwarded = json.dumps({"post_id": 1, "content": "RubicHR", "platform": "linkedin"}, indent=2).encode()
    assert social_publisher.validate_social_webhook(
        forwarded, headers["X-RubicHR-Timestamp"], headers["X-RubicHR-Nonce"], headers["X-RubicHR-Signature"],
    )


@pytest.mark.asyncio
async def test_n8n_pending_post_is_not_retried_and_callback_publishes(monkeypatch):
    engine, factory = await _factory()
    try:
        async with factory() as session:
            fake = AsyncMock(return_value={"linkedin": {"posted": False, "pending": True, "reason": "Queued"}})
            monkeypatch.setattr(social.settings, "N8N_SOCIAL_WEBHOOK_URL", "https://n8n.example.test/webhook/social")
            monkeypatch.setattr(social.settings, "SOCIAL_HUB_DEMO_MODE", False)
            monkeypatch.setattr(social, "publish_posts", fake)
            post = await social.create_post(session, {
                "content": "promotion", "platforms": ["linkedin"], "action": "now",
            }, 1)
            assert post["status"] == "pending"
            assert post["results"]["linkedin"]["pending"] is True
            assert fake.await_args.kwargs["post_id"] == post["id"]
            with pytest.raises(BadRequestError, match="awaiting n8n approval"):
                await social.publish_by_id(session, post["id"])
            result = await social.complete_n8n_post(session, post["id"], "published")
            assert result["status"] == "published"
            assert result["results"]["linkedin"]["posted"] is True
            assert (await social.complete_n8n_post(session, post["id"], "rejected"))["status"] == "published"
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_composer_persists_title_link_hashtags_and_image():
    engine, factory = await _factory()
    try:
        async with factory() as session:
            post = await social.create_post(session, {
                "content": "RubicHR makes payroll easier.", "platforms": ["linkedin"],
                "title": "Payroll, simplified", "link_url": "https://www.rubichr.com",
                "hashtags": ["#RubicHR", "HRMS", "RubicHR"],
                "media_url": "https://cdn.example.com/promo.png", "media_alt": "Payroll dashboard",
            }, 1)
            assert post["rendered_content"] == "Payroll, simplified\n\nRubicHR makes payroll easier.\n\nhttps://www.rubichr.com\n\n#RubicHR #HRMS"
            assert post["hashtags"] == ["RubicHR", "HRMS"]
            assert post["media_url"] == "https://cdn.example.com/promo.png"
            assert (await social.list_posts(session))[0]["media_alt"] == "Payroll dashboard"
            with pytest.raises(BadRequestError, match="Hashtags"):
                await social.create_post(session, {"content": "test", "platforms": ["linkedin"], "hashtags": ["bad tag"]}, 1)
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_image_alt_is_optional_and_generated_from_title_or_content():
    engine, factory = await _factory()
    try:
        async with factory() as session:
            post = await social.create_post(session, {
                "content": "Attendance made easy.", "platforms": ["linkedin"],
                "title": "Attendance demo", "media_url": "https://cdn.example.com/promo.png",
            }, 1)
            assert post["media_alt"] == "Attendance demo"
            other = await social.create_post(session, {
                "content": "Payroll made easy.", "platforms": ["linkedin"],
                "media_url": "https://cdn.example.com/payroll.png",
            }, 1)
            assert other["media_alt"] == "Payroll made easy."
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_n8n_receives_image_metadata(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_URL", "https://n8n.example.test/webhook/social")
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_TOKEN", "test")
    request = httpx.Request("POST", "https://n8n.example.test/webhook/social")
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = httpx.Response(202, request=request, json={"pending": True})
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)
    result = await social_publisher._post_linkedin_n8n("promotion", 7, {
        "media_url": "https://cdn.example.com/promo.png", "media_alt": "Payroll", "title": "Payroll",
    })
    assert result["pending"] is True
    import json
    payload = json.loads(client.__aenter__.return_value.post.await_args.kwargs["content"])
    assert payload["media_url"] == "https://cdn.example.com/promo.png"
    assert payload["media_alt"] == "Payroll"
    assert payload["post_id"] == 7


def test_linkedin_image_title_never_empty():
    assert social_publisher._linkedin_image_title(None) == "RubicHR"
    assert social_publisher._linkedin_image_title({"title": "  "}) == "RubicHR"
    assert social_publisher._linkedin_image_title({"media_alt": "Payroll dashboard"}) == "Payroll dashboard"
    assert social_publisher._linkedin_image_title({"title": "Payroll", "media_alt": "Dashboard"}) == "Payroll"


def test_social_upload_uses_public_origin_in_production(monkeypatch):
    monkeypatch.setattr(social.settings, "SOCIAL_HUB_PUBLIC_URL", None)
    monkeypatch.setattr(social.settings, "ENVIRONMENT", "production")
    assert social.social_media_url("http://127.0.0.1:8000/", "image.png") == "https://api.rubichr.com/uploads/social/image.png"
    monkeypatch.setattr(social.settings, "SOCIAL_HUB_PUBLIC_URL", "https://api.rubichr.com")
    assert social.social_media_url("http://10.0.0.2:8000/", "image.png") == "https://api.rubichr.com/uploads/social/image.png"


def test_public_hostname_is_not_rejected_as_private():
    assert social._extras({"media_url": "https://api.rubichr.com/uploads/social/image.png"})["media_url"] == "https://api.rubichr.com/uploads/social/image.png"


@pytest.mark.asyncio
async def test_n8n_failure_does_not_fall_back_to_direct_publishing(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "ENABLE_SOCIAL_POSTING", True)
    monkeypatch.setattr(social_publisher.settings, "BUFFER_ACCESS_TOKEN", None)
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_URL", "https://n8n.example.test/webhook/social")
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_TOKEN", "webhook-secret")
    request = httpx.Request("POST", "https://n8n.example.test/webhook/social")
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = httpx.Response(503, request=request)
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)
    direct = AsyncMock()
    monkeypatch.setattr(social_publisher, "_post_linkedin", direct)

    result = await social_publisher.publish_posts({"linkedin": "promotion"})

    assert result["linkedin"]["error_code"] == "n8n_validation_unavailable"
    assert "Deploy the latest backend" in result["linkedin"]["error"]
    direct.assert_not_awaited()


@pytest.mark.asyncio
async def test_n8n_probe_reports_validation_outage(monkeypatch):
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_URL", "https://n8n.example.test/webhook/social")
    monkeypatch.setattr(social_publisher.settings, "N8N_SOCIAL_WEBHOOK_TOKEN", "test")
    client = AsyncMock()
    client.__aenter__.return_value.post.return_value = httpx.Response(
        503, request=httpx.Request("POST", "https://n8n.example.test/webhook/social"),
    )
    monkeypatch.setattr(social_publisher.httpx, "AsyncClient", lambda **kwargs: client)
    result = await social_publisher.probe_n8n_webhook()
    assert result["reachable"] is True
    assert "Deploy the latest backend" in result["message"]


@pytest.mark.asyncio
async def test_n8n_scheduler_requires_bearer_token(monkeypatch):
    from app.api.v1.endpoints.platform import social_automation_tick
    from app.exceptions import ForbiddenError

    monkeypatch.setattr(social.settings, "N8N_SOCIAL_WEBHOOK_TOKEN", "scheduler-secret")
    session = AsyncMock()
    with pytest.raises(ForbiddenError):
        await social_automation_tick(session, None)
    with pytest.raises(ForbiddenError):
        await social_automation_tick(session, "Bearer wrong")
    session.commit.assert_not_awaited()

    with patch.object(social, "publish_due", AsyncMock(return_value=2)), \
            patch.object(social, "run_auto_promotion", AsyncMock(return_value={"id": 5})):
        assert await social_automation_tick(session, "Bearer scheduler-secret") == {
            "data": {"scheduled_processed": 2, "promotion_id": 5},
        }
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_n8n_callback_retries_closed_database_transport(monkeypatch):
    from app.api.v1.endpoints.platform import SocialCallback, social_automation_callback
    from app.db import session as db_session

    monkeypatch.setattr(social_publisher, "valid_social_callback", lambda post_id, token: True)
    session = AsyncMock()
    context = AsyncMock()
    context.__aenter__.return_value = session
    factory = lambda: context
    monkeypatch.setattr(db_session, "SessionLocal", factory)
    dispose = AsyncMock()
    from types import SimpleNamespace
    monkeypatch.setattr(db_session, "engine", SimpleNamespace(dispose=dispose))
    complete = AsyncMock(side_effect=[
        RuntimeError("unable to perform operation on <TCPTransport closed=True>; the handler is closed"),
        {"id": 1, "status": "published"},
    ])
    monkeypatch.setattr(social, "complete_n8n_post", complete)

    result = await social_automation_callback(1, SocialCallback(status="published"), "Bearer callback")

    assert result == {"data": {"id": 1, "status": "published"}}
    assert complete.await_count == 2
    dispose.assert_awaited_once()
