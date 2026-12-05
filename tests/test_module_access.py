from types import SimpleNamespace
from decimal import Decimal

import pytest

from app.api.deps import require_service
from app.api.v1.endpoints.payments import (
    PreviewRequest, _ensure_module_approval, _ensure_paid_quote_matches_order,
    preview_billing,
)
from app.exceptions import BadRequestError, ForbiddenError
from app.models import Base
from app.models.user import UserRole


class ScalarResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value

    def scalar(self):
        return self.value


class ValuesResult:
    def __init__(self, values):
        self.values = values

    def scalars(self):
        return self

    def all(self):
        return self.values


class FakeSession:
    def __init__(self, results):
        self.results = iter(results)

    async def execute(self, _statement):
        return next(self.results)


@pytest.mark.asyncio
async def test_checkout_rejects_unapproved_module_additions():
    session = FakeSession([ScalarResult(None), ValuesResult([])])

    with pytest.raises(ForbiddenError, match="Super Admin approval is required"):
        await _ensure_module_approval(session, 9, ["payroll"])


@pytest.mark.asyncio
async def test_checkout_accepts_super_admin_approved_modules():
    session = FakeSession([
        ScalarResult(SimpleNamespace(selected_services=["core_hr"])),
        ValuesResult(["payroll"]),
    ])

    await _ensure_module_approval(session, 9, ["payroll"])


@pytest.mark.asyncio
async def test_checkout_cannot_suspend_an_active_module():
    session = FakeSession([
        ScalarResult(SimpleNamespace(selected_services=["core_hr", "payroll"])),
    ])

    with pytest.raises(BadRequestError, match="cannot be removed through checkout"):
        await _ensure_module_approval(session, 9, [])


@pytest.mark.asyncio
async def test_active_module_service_allows_tenant_api_access():
    session = FakeSession([
        ScalarResult(SimpleNamespace(selected_services=["core_hr", "projects"]))
    ])
    check_service = require_service("projects")

    await check_service(
        session,
        SimpleNamespace(role=UserRole.employee),
        SimpleNamespace(id=9),
    )


@pytest.mark.asyncio
async def test_suspended_module_service_blocks_tenant_api_access():
    session = FakeSession([
        ScalarResult(SimpleNamespace(selected_services=["core_hr"]))
    ])
    check_service = require_service("projects")

    with pytest.raises(ForbiddenError, match="has not subscribed"):
        await check_service(
            session,
            SimpleNamespace(role=UserRole.employee),
            SimpleNamespace(id=9),
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("services", ['["core_hr", "projects"]', "core_hr, projects"])
async def test_service_access_accepts_legacy_string_formats(services):
    session = FakeSession([ScalarResult(SimpleNamespace(selected_services=services))])

    await require_service("projects")(
        session,
        SimpleNamespace(role=UserRole.employee),
        SimpleNamespace(id=9),
    )


@pytest.mark.asyncio
async def test_service_access_does_not_match_partial_legacy_names():
    session = FakeSession([ScalarResult(SimpleNamespace(selected_services="projects_extra"))])

    with pytest.raises(ForbiddenError):
        await require_service("projects")(
            session,
            SimpleNamespace(role=UserRole.employee),
            SimpleNamespace(id=9),
        )


def test_module_access_table_is_registered_for_startup_creation():
    assert "company_module_access" in Base.metadata.tables


@pytest.mark.asyncio
async def test_preview_prices_existing_legacy_services_and_employee_overage():
    plan = SimpleNamespace(
        id=3, name="Enterprise", is_active=True, max_employees=100,
        included_employees=2, per_user_pricing=True, interval="monthly",
        per_employee_price=Decimal("10.50"), price=Decimal("100"),
        service_prices={"api": 12.25, "tickets": 5}, currency="INR",
    )

    class PreviewSession(FakeSession):
        async def get(self, _model, _id):
            return plan

    session = PreviewSession([
        ScalarResult(SimpleNamespace(selected_services=["core_hr", "api", "tickets"])),
        ScalarResult(4),
    ])
    payload = PreviewRequest(plan_id=3, selected_services=["core_hr", "api", "tickets"])
    result = await preview_billing(payload, SimpleNamespace(id=9), None, session)

    quote = result["quote"]
    assert quote["selected_services"] == ["core_hr", "api", "tickets"]
    assert quote["seats_billable"] == 2
    assert quote["total"] == 138.25


@pytest.mark.asyncio
async def test_preview_rejects_removing_active_services():
    class PreviewSession(FakeSession):
        async def get(self, _model, _id):
            return SimpleNamespace(id=3, is_active=True)

    session = PreviewSession([
        ScalarResult(SimpleNamespace(selected_services=["core_hr", "payroll"])),
    ])
    payload = PreviewRequest(plan_id=3, selected_services=["core_hr"])

    with pytest.raises(BadRequestError, match="cannot be removed through checkout"):
        await preview_billing(payload, SimpleNamespace(id=9), None, session)


@pytest.mark.asyncio
async def test_preview_rejects_plan_without_price_for_active_service():
    plan = SimpleNamespace(
        id=3, name="Starter", is_active=True, max_employees=100,
        included_employees=0, per_user_pricing=False, interval="monthly",
        per_employee_price=Decimal("0"), price=Decimal("100"),
        service_prices={}, currency="INR",
    )

    class PreviewSession(FakeSession):
        async def get(self, _model, _id):
            return plan

    session = PreviewSession([
        ScalarResult(SimpleNamespace(selected_services=["core_hr", "payroll"])),
        ScalarResult(4),
    ])
    payload = PreviewRequest(plan_id=3, selected_services=["core_hr", "payroll"])

    with pytest.raises(BadRequestError, match="not available on plan"):
        await preview_billing(payload, SimpleNamespace(id=9), None, session)


def test_payment_order_must_match_current_quote():
    quote = SimpleNamespace(total=Decimal("138.25"), currency="INR")
    _ensure_paid_quote_matches_order(quote, {"amount": 13825, "currency": "INR"})

    with pytest.raises(BadRequestError, match="price changed"):
        _ensure_paid_quote_matches_order(quote, {"amount": 13800, "currency": "INR"})
