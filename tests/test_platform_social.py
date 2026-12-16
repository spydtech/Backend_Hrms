from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.exceptions import BadRequestError
from app.services import platform_social_service as social


async def _factory():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.execute(text("""CREATE TABLE platform_social_posts (
            id INTEGER PRIMARY KEY, content TEXT NOT NULL, platforms JSON NOT NULL,
            status TEXT NOT NULL, source TEXT NOT NULL, scheduled_at DATETIME,
            published_at DATETIME, results JSON, created_by INTEGER,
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
