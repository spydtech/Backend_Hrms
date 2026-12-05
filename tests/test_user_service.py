from unittest.mock import AsyncMock

import pytest

from app.services.user_service import UserService


@pytest.mark.asyncio
async def test_list_users_uses_repository_list_all():
    repository = AsyncMock()
    repository.list_all.return_value = ["user"]
    service = UserService(repository)

    assert await service.list_users(offset=3, limit=7) == ["user"]
    repository.list_all.assert_awaited_once_with(offset=3, limit=7)
