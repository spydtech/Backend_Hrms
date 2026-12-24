from app.schemas.platform import CompanyListOut
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.services.platform_service import PlatformService


def test_company_list_response_keeps_monitoring_fields():
    response = CompanyListOut.model_validate({
        "items": [{
            "id": 17,
            "name": "Northwind",
            "slug": "northwind",
            "billing_email": "billing@northwind.example",
            "total_users": 14,
            "active_users": 12,
            "subscription": None,
        }],
        "page": 1,
        "size": 50,
        "total": 1,
    })

    company = response.items[0]
    assert company.billing_email == "billing@northwind.example"
    assert company.total_users == 14
    assert company.active_users == 12


def test_company_list_response_defaults_missing_user_counts_to_zero():
    response = CompanyListOut.model_validate({
        "items": [{"id": 18, "name": "Contoso", "slug": "contoso"}],
    })

    company = response.items[0]
    assert company.total_users == 0
    assert company.active_users == 0


@pytest.mark.asyncio
async def test_company_list_filters_active_status_before_pagination():
    session = AsyncMock()
    count = MagicMock()
    count.scalar_one.return_value = 0
    rows = MagicMock()
    rows.scalars.return_value.all.return_value = []
    session.execute.side_effect = [count, rows]
    service = PlatformService(session)
    result = await service.list_companies(active=False)
    assert result["total"] == 0
    query = str(session.execute.await_args_list[0].args[0])
    assert "companies.is_active IS false" in query
