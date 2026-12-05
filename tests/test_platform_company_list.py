from app.schemas.platform import CompanyListOut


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
