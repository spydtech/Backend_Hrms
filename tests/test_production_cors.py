import httpx
import pytest

from app.core.config import settings
from app.main import create_app


@pytest.mark.asyncio
@pytest.mark.parametrize("origin", ["https://localhost", "https://www.rubichr.com"])
async def test_production_origins_are_allowed_even_when_custom_origins_are_set(monkeypatch, origin):
    monkeypatch.setattr(settings, "CORS_ORIGINS", ["https://example.test"])
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=create_app()), base_url="http://test"
    ) as client:
        response = await client.options(
            "/api/v1/auth/profile",
            headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
        )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin


@pytest.mark.asyncio
async def test_unrelated_origins_remain_blocked(monkeypatch):
    monkeypatch.setattr(settings, "CORS_ORIGINS", [])
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=create_app()), base_url="http://test"
    ) as client:
        response = await client.options(
            "/api/v1/auth/profile",
            headers={"Origin": "https://unrelated.example", "Access-Control-Request-Method": "GET"},
        )
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
