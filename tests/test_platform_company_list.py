from app.schemas.platform import CompanyListOut, CreateCompanyRequest
from unittest.mock import AsyncMock, MagicMock

import pytest
from pydantic import ValidationError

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


def test_company_form_coerces_plan_id_and_normalizes_fields():
    data = CreateCompanyRequest.model_validate({
        "name": "  Acme  ", "slug": " acme ", "plan_id": "3",
        "billing_email": "billing@example.com", "admin_email": "admin@example.com",
    })
    assert data.name == "Acme"
    assert data.slug == "acme"
    assert data.plan_id == 3
    with pytest.raises(ValidationError):
        CreateCompanyRequest.model_validate({"name": "Acme", "plan_id": 0})
    with pytest.raises(ValidationError):
        CreateCompanyRequest.model_validate({"name": "Acme", "plan_id": 3, "billing_email": "invalid"})
