from datetime import date
from decimal import Decimal
import os
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from sqlalchemy.schema import CreateTable

from app.api.v1.endpoints import payroll
from app.api.v1.endpoints.payroll import _pf_rows, list_run_payslips, void_run
from app.api.deps import get_current_company, get_current_user
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.user import UserRole
from app.schemas.payroll import (
    EPFOPaymentCreate, EPFOPaymentRead, EPFOPaymentVoid, PFAccountUpsert, PFAllocationPreviewIn, PFSavedRulePreviewIn,
    PFMembershipCreate, PFStatutoryRuleCreate, PFStatutoryRuleRead, PayrollSettingsUpdate, RunCreateIn, RunPreviewIn,
)
from app.models.payroll import PFRunAllocation, Payslip
from app.services.payroll_engine import PFPolicy, PayrollEngine


class Result:
    def __init__(self, rows):
        self.rows = rows

    def scalars(self):
        return self

    def all(self):
        return self.rows

    def first(self):
        return self.rows[0] if self.rows else None


def pf_policy(**overrides):
    values = {
        "pf_applicable": True, "eps_applicable": True,
        "employee_rate": Decimal("12"), "employer_rate": Decimal("12"),
        "eps_rate": Decimal("8.33"), "pf_wage_ceiling": Decimal("15000"),
        "eps_wage_ceiling": Decimal("15000"), "pf_on_actual_basic": False,
    }
    return PFPolicy(**(values | overrides))


def test_effective_pf_policy_allocates_capped_wages_and_exempt_members():
    assert pf_policy().calculate(Decimal("20000")) == (
        Decimal("15000.00"), Decimal("15000"), Decimal("1800.00"),
        Decimal("550.50"), Decimal("1249.50"),
    )
    assert pf_policy(eps_applicable=False).calculate(Decimal("10000")) == (
        Decimal("10000.00"), Decimal("0"), Decimal("1200.00"),
        Decimal("1200.00"), Decimal("0.00"),
    )
    assert pf_policy(pf_applicable=False, eps_applicable=False).calculate(Decimal("20000")) == (
        Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0"),
    )
    with pytest.raises(ValueError):
        pf_policy().calculate(Decimal("-1"))
    with pytest.raises(ValidationError):
        PFMembershipCreate(
            user_id=1, effective_from=date(2026, 1, 1), effective_to=date(2026, 1, 31),
            pf_applicable=False, eps_applicable=True,
        )


@pytest.mark.asyncio
async def test_effective_pf_policy_drives_payslip_and_rejects_lop():
    settings = SimpleNamespace(
        lop_enabled=True, esi_enabled=False, pt_enabled=False, tds_enabled=False,
        rounding_type="No Round",
    )
    engine = PayrollEngine(None, 7, settings)
    engine.lop = AsyncMock(return_value=(20, Decimal("20"), Decimal("0")))
    member = SimpleNamespace(user_id=11, monthly_basic=Decimal("20000"), monthly_hra=0, monthly_allowances=0)
    slip = await engine.build_payslip(
        member=member, run_start=date(2026, 1, 1), run_end=date(2026, 1, 31), pf_policy=pf_policy(),
    )
    assert slip.pf_employee == Decimal("1800.00")
    assert slip.pf_employer == Decimal("1800.00")
    assert slip.net_amount == Decimal("18200.00")
    engine.lop = AsyncMock(return_value=(20, Decimal("19"), Decimal("1")))
    with pytest.raises(ValueError, match="loss-of-pay"):
        await engine.build_payslip(
            member=member, run_start=date(2026, 1, 1), run_end=date(2026, 1, 31), pf_policy=pf_policy(),
        )
    engine.lop = AsyncMock(return_value=(20, Decimal("20"), Decimal("0")))
    with pytest.raises(ValueError, match="bonuses or arrears"):
        await engine.build_payslip(
            member=member, run_start=date(2026, 1, 1), run_end=date(2026, 1, 31), pf_policy=pf_policy(),
            adjustments=[SimpleNamespace(user_id=11, kind="bonus", amount=100)],
        )


@pytest.mark.asyncio
async def test_rule_lookup_requires_full_coverage_and_valid_uan():
    rule = SimpleNamespace(
        id=1, effective_from=date(2026, 1, 1), effective_to=date(2026, 12, 31),
        employee_rate=Decimal("12"), employer_rate=Decimal("12"), eps_rate=Decimal("8.33"),
        pf_wage_ceiling=Decimal("15000"), eps_wage_ceiling=Decimal("15000"), pf_on_actual_basic=False,
    )
    membership = SimpleNamespace(
        id=2, user_id=11, effective_from=date(2026, 1, 1), effective_to=date(2026, 12, 31),
        pf_applicable=True, eps_applicable=True,
    )

    class Session:
        def __init__(self, account):
            self.results = iter([Result([rule]), Result([membership]), Result(account)])

        async def execute(self, _statement):
            return next(self.results)

    account = SimpleNamespace(user_id=11, uan="123456789012")
    selected, policies = await payroll._effective_pf_policies(
        Session([account]), 7, [11], date(2026, 1, 1), date(2026, 1, 31),
    )
    assert selected.id == 1 and policies[11][0].id == 2
    with pytest.raises(ConflictError, match="UAN"):
        await payroll._effective_pf_policies(Session([]), 7, [11], date(2026, 1, 1), date(2026, 1, 31))
    with pytest.raises(ConflictError, match="rule"):
        await payroll._effective_pf_policies(Session([account]), 7, [11], date(2026, 12, 1), date(2027, 1, 31))


@pytest.mark.asyncio
async def test_effective_payroll_creates_allocation_snapshot(monkeypatch):
    policy = pf_policy()
    membership = SimpleNamespace(id=12)
    rule = SimpleNamespace(id=3)
    member = SimpleNamespace(user_id=11, is_active=True, joined_on=date(2026, 1, 1))
    batch = SimpleNamespace(id=2, company_id=7, members=[member])
    slip = Payslip(company_id=7, user_id=11, basic=Decimal("20000"), pf_employee=1800, pf_employer=1800)

    class Session:
        def __init__(self):
            self.added = []

        async def get(self, _model, _id):
            return batch

        async def execute(self, _statement):
            return Result([])

        def add(self, item):
            self.added.append(item)

        async def flush(self):
            for item in self.added:
                if isinstance(item, payroll.PayrollRun):
                    item.id = 99

        async def refresh(self, item, _attributes):
            item.payslips = [slip]

    session = Session()
    monkeypatch.setattr(payroll, "_settings", AsyncMock(return_value=SimpleNamespace()))
    monkeypatch.setattr(payroll, "_effective_pf_policies", AsyncMock(return_value=(
        rule, {11: (membership, "123456789012", policy)},
    )))
    build = AsyncMock(return_value=slip)
    monkeypatch.setattr(payroll.PayrollEngine, "build_payslip", build)
    monkeypatch.setattr(payroll, "compute_run_totals", lambda _run: None)
    payload = RunPreviewIn(
        batch_id=2, pay_period_start=date(2026, 1, 1), pay_period_end=date(2026, 1, 31),
        use_effective_pf_rules=True,
    )
    _, _, allocations = await payroll._build_run(session, SimpleNamespace(id=1), SimpleNamespace(id=7), payload, commit=False)
    assert build.await_args.kwargs["pf_policy"] == policy
    assert len(allocations) == 1 and isinstance(allocations[0], PFRunAllocation)
    assert allocations[0].payroll_run_id == 99 and allocations[0].employer_eps == Decimal("1249.50")
    assert allocations[0].uan == "123456789012" and allocations[0] in session.added
    with pytest.raises(ValidationError, match="Preview"):
        RunCreateIn(**payload.model_dump())
    with pytest.raises(ConflictError, match="changed since preview"):
        await payroll._build_run(
            Session(), SimpleNamespace(id=1), SimpleNamespace(id=7),
            RunCreateIn(**payload.model_dump(), preview_fingerprint="0" * 64), commit=True,
        )
    with pytest.raises(ConflictError, match="full calendar-month"):
        await payroll._build_run(
            session, SimpleNamespace(id=1), SimpleNamespace(id=7),
            payload.model_copy(update={"pay_period_end": date(2026, 1, 15)}), commit=False,
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "opening,as_of,employee,employer,total,warning",
    [
        ("1000", date(2026, 1, 31), 240, 240, 1480, False),
        ("0", None, 360, 360, 720, False),
        ("1000", None, 360, 360, None, True),
        ("1000", date(2026, 2, 15), 0, 0, None, True),
    ],
)
async def test_pf_balance_does_not_double_count(opening, as_of, employee, employer, total, warning):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.execute(text(
                "CREATE TABLE payroll_runs (id INTEGER, company_id INTEGER, pay_period_start DATE, pay_period_end DATE)"
            ))
            await conn.execute(text(
                "CREATE TABLE payslips (payroll_run_id INTEGER, company_id INTEGER, user_id INTEGER, "
                "status TEXT, pf_employee NUMERIC, pf_employer NUMERIC)"
            ))
            await conn.execute(text(
                "INSERT INTO payroll_runs VALUES "
                "(1, 7, '2026-01-01', '2026-01-31'), "
                "(2, 7, '2026-02-01', '2026-02-28'), "
                "(3, 8, '2026-02-01', '2026-02-28')"
            ))
            await conn.execute(text(
                "INSERT INTO payslips VALUES "
                "(1, 7, 11, 'Paid', 120, 120), "
                "(2, 7, 11, 'Finalized', 240, 240), "
                "(2, 7, 11, 'Draft', 999, 999), "
                "(3, 8, 11, 'Paid', 999, 999)"
            ))
        async with async_sessionmaker(engine)() as db:
            class Session:
                calls = 0

                async def execute(self, statement):
                    self.calls += 1
                    if self.calls == 1:
                        return Result([SimpleNamespace(id=11, name="Test", employee_id="E1")])
                    if self.calls == 2:
                        return Result([SimpleNamespace(
                            user_id=11, uan=None, pf_account_number=None,
                            opening_balance=Decimal(opening), opening_balance_as_of=as_of,
                        )])
                    return await db.execute(statement)

            row = (await _pf_rows(Session(), 7))[0]
            assert row.employee_contribution == employee
            assert row.employer_contribution == employer
            assert row.total_balance == total
            assert bool(row.balance_warning) is warning
    finally:
        await engine.dispose()


@pytest.mark.asyncio
@pytest.mark.skipif(os.environ.get("HRMS_RUN_LOCAL_MYSQL_TESTS") != "1", reason="Local MySQL test is opt-in")
async def test_pf_balance_query_on_local_mysql():
    from app.core.config import settings

    if settings.MYSQL_HOST not in ("localhost", "127.0.0.1", "::1"):
        pytest.fail("The MySQL PF test must only run against a local server")
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    try:
        async with engine.connect() as conn:
            try:
                await conn.execute(text(
                    "CREATE TEMPORARY TABLE payroll_runs "
                    "(id BIGINT, company_id BIGINT, pay_period_start DATE, pay_period_end DATE)"
                ))
                await conn.execute(text(
                    "CREATE TEMPORARY TABLE payslips "
                    "(payroll_run_id BIGINT, company_id BIGINT, user_id BIGINT, status VARCHAR(20), "
                    "pf_employee DECIMAL(12,2), pf_employer DECIMAL(12,2))"
                ))
                await conn.execute(text(
                    "INSERT INTO payroll_runs VALUES "
                    "(1, 7, '2026-01-01', '2026-01-31'), (2, 7, '2026-02-01', '2026-02-28')"
                ))
                await conn.execute(text(
                    "INSERT INTO payslips VALUES "
                    "(1, 7, 11, 'Paid', 120, 120), (2, 7, 11, 'Finalized', 240, 240), "
                    "(2, 7, 11, 'Draft', 999, 999), (2, 8, 11, 'Paid', 999, 999)"
                ))

                class Session:
                    calls = 0

                    async def execute(self, statement):
                        self.calls += 1
                        if self.calls == 1:
                            return Result([SimpleNamespace(id=11, name="Test", employee_id="E1")])
                        if self.calls == 2:
                            return Result([SimpleNamespace(
                                user_id=11, uan=None, pf_account_number=None,
                                opening_balance=Decimal("1000"), opening_balance_as_of=date(2026, 1, 31),
                            )])
                        return await conn.execute(statement)

                row = (await _pf_rows(Session(), 7))[0]
                assert row.employee_contribution == 240
                assert row.employer_contribution == 240
                assert row.total_balance == 1480
                assert row.balance_warning is None
            finally:
                await conn.execute(text("DROP TEMPORARY TABLE IF EXISTS payslips"))
                await conn.execute(text("DROP TEMPORARY TABLE IF EXISTS payroll_runs"))
    finally:
        await engine.dispose()


def test_pf_account_rejects_invalid_balance_and_uan():
    for data in (
        {"opening_balance": 10},
        {"opening_balance": float("inf")},
        {"uan": "１２３４５６７８９０１２"},
    ):
        with pytest.raises(ValidationError):
            PFAccountUpsert(**data)


@pytest.mark.parametrize(
    "values",
    [
        {"pf_employee_rate": -1},
        {"pf_employer_rate": 101},
        {"pf_wage_ceiling": -1},
        {"pf_wage_ceiling": float("inf")},
        {"pf_enabled": None},
        {"pf_employee_rate": None},
        {"pf_wage_ceiling": ""},
    ],
)
def test_invalid_pf_settings_are_rejected(values):
    with pytest.raises(ValidationError):
        PayrollSettingsUpdate(**values)


def test_partial_pf_settings_accept_zero_values():
    settings = PayrollSettingsUpdate(pf_employee_rate=0, pf_wage_ceiling=0, pf_enabled=False)
    assert settings.model_dump(exclude_unset=True) == {
        "pf_employee_rate": 0, "pf_wage_ceiling": 0, "pf_enabled": False,
    }


def allocation_input(**overrides):
    values = {
        "period_start": "2026-10-01", "period_end": "2026-10-31",
        "rule_effective_from": "2026-10-01", "rule_effective_to": "2026-12-31",
        "pf_wages": "20000", "eps_wages": "20000",
        "employee_rate": "12", "employer_rate": "12", "eps_rate": "8.33",
        "eps_applicable": True,
    }
    return PFAllocationPreviewIn(**(values | overrides))


@pytest.mark.asyncio
async def test_pf_allocation_preview_and_authorization():
    company = SimpleNamespace(id=7)
    hr = SimpleNamespace(role=UserRole.hr)
    result = await payroll.preview_pf_allocation(allocation_input(), hr, company)
    assert result.employee_pf == Decimal("2400.00")
    assert result.employer_total == Decimal("2400.00")
    assert result.employer_eps == Decimal("1666.00")
    assert result.employer_epf == Decimal("734.00")
    no_eps = await payroll.preview_pf_allocation(
        allocation_input(eps_applicable=False, eps_wages="0"), hr, company,
    )
    assert no_eps.employer_eps == Decimal("0.00")
    assert no_eps.employer_epf == no_eps.employer_total
    with pytest.raises(ForbiddenError):
        await payroll.preview_pf_allocation(allocation_input(), SimpleNamespace(role=UserRole.employee), company)
    with pytest.raises(ConflictError):
        await payroll.preview_pf_allocation(allocation_input(employer_rate="1"), hr, company)


@pytest.mark.parametrize("overrides", [
    {"rule_effective_to": "2026-10-15"},
    {"period_end": "2026-09-30"},
    {"eps_wages": "20001"},
    {"eps_applicable": False},
    {"employee_rate": "NaN"},
])
def test_pf_allocation_rejects_invalid_inputs(overrides):
    with pytest.raises(ValidationError):
        allocation_input(**overrides)


def test_pf_allocation_http_validation_and_authorization():
    app = FastAPI()
    app.include_router(payroll.router, prefix="/api/v1")
    app.dependency_overrides[payroll.router.dependencies[0].dependency] = lambda: None
    app.dependency_overrides[get_current_company] = lambda: SimpleNamespace(id=7)
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role=UserRole.hr)
    from app.exceptions import register_exception_handlers
    register_exception_handlers(app)
    payload = allocation_input().model_dump(mode="json")
    with TestClient(app) as client:
        response = client.post("/api/v1/payroll/pf-allocation/preview", json=payload)
        assert response.status_code == 200
        assert Decimal(response.json()["employer_eps"]) == Decimal("1666.00")
        payload["rule_effective_to"] = "2026-10-15"
        assert client.post("/api/v1/payroll/pf-allocation/preview", json=payload).status_code == 422
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role=UserRole.employee)
        payload["rule_effective_to"] = "2026-12-31"
        assert client.post("/api/v1/payroll/pf-allocation/preview", json=payload).status_code == 403


@pytest.mark.asyncio
async def test_pf_rule_registry_is_company_scoped_and_rejects_overlaps():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.execute(text("CREATE TABLE companies (id INTEGER PRIMARY KEY)"))
            await conn.execute(text("INSERT INTO companies VALUES (7), (8)"))
            await conn.execute(text(
                "CREATE TABLE pf_statutory_rules (id INTEGER PRIMARY KEY AUTOINCREMENT, company_id INTEGER NOT NULL, "
                "effective_from DATE NOT NULL, effective_to DATE NOT NULL, employee_rate NUMERIC NOT NULL, "
                "employer_rate NUMERIC NOT NULL, eps_rate NUMERIC NOT NULL, pf_wage_ceiling NUMERIC NOT NULL, "
                "eps_wage_ceiling NUMERIC NOT NULL, pf_on_actual_basic BOOLEAN NOT NULL, created_by_id INTEGER, "
                "created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL)"
            ))
            await conn.execute(text(
                "CREATE TABLE payroll_activities (id INTEGER PRIMARY KEY AUTOINCREMENT, company_id INTEGER, "
                "user_id INTEGER, action TEXT, description TEXT, entity_type TEXT, entity_id INTEGER, "
                "created_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
            ))
        values = {
            "effective_from": date(2026, 1, 1), "effective_to": date(2026, 12, 31),
            "employee_rate": "12", "employer_rate": "12", "eps_rate": "8.33",
            "pf_wage_ceiling": "15000", "eps_wage_ceiling": "15000", "pf_on_actual_basic": False,
        }
        hr = SimpleNamespace(id=42, role=UserRole.hr)
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            rule = await payroll.create_pf_rule(PFStatutoryRuleCreate(**values), session, hr, SimpleNamespace(id=7))
            assert rule.employee_rate == Decimal("12.00")
            assert PFStatutoryRuleRead.model_validate(rule).created_by_id == 42
            preview = PFSavedRulePreviewIn(
                period_start=date(2026, 10, 1), period_end=date(2026, 10, 31),
                pf_wages=15000, eps_wages=15000, eps_applicable=True,
            )
            result = await payroll.preview_saved_pf_rule(rule.id, preview, session, hr, SimpleNamespace(id=7))
            assert result.employee_pf == Decimal("1800.00")
            assert result.employer_eps == Decimal("1249.50")
            with pytest.raises(NotFoundError):
                await payroll.preview_saved_pf_rule(rule.id, preview, session, hr, SimpleNamespace(id=8))
            with pytest.raises(ConflictError):
                await payroll.preview_saved_pf_rule(
                    rule.id, preview.model_copy(update={"period_end": date(2027, 1, 1)}),
                    session, hr, SimpleNamespace(id=7),
                )
            with pytest.raises(ConflictError):
                await payroll.preview_saved_pf_rule(
                    rule.id, preview.model_copy(update={"pf_wages": Decimal(15001)}),
                    session, hr, SimpleNamespace(id=7),
                )
            with pytest.raises(ConflictError):
                await payroll.create_pf_rule(
                    PFStatutoryRuleCreate(**(values | {"effective_from": date(2026, 12, 31)})),
                    session, hr, SimpleNamespace(id=7),
                )
            await session.rollback()
            await payroll.create_pf_rule(
                PFStatutoryRuleCreate(**values), session, hr, SimpleNamespace(id=8),
            )
            rules = await payroll.list_pf_rules(session, hr, SimpleNamespace(id=7))
            assert len(rules) == 1 and rules[0].company_id == 7
            with pytest.raises(ForbiddenError):
                await payroll.list_pf_rules(session, SimpleNamespace(role=UserRole.employee), SimpleNamespace(id=7))
            assert (await session.execute(text("SELECT COUNT(*) FROM payroll_activities"))).scalar_one() == 2
        with pytest.raises(ValidationError):
            PFStatutoryRuleCreate(**(values | {"eps_rate": "13"}))
    finally:
        await engine.dispose()


@pytest.mark.asyncio
@pytest.mark.skipif(os.environ.get("HRMS_RUN_LOCAL_MYSQL_TESTS") != "1", reason="Local MySQL test is opt-in")
async def test_pf_rule_registry_on_local_mysql(monkeypatch):
    from app.core.config import settings

    if settings.MYSQL_HOST not in ("localhost", "127.0.0.1", "::1"):
        pytest.fail("The MySQL PF test must only run against a local server")
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    try:
        async with engine.connect() as conn:
            try:
                for model in (payroll.User, payroll.PayrollBatch, payroll.PayrollBatchMember, payroll.PayrollRun,
                              Payslip, payroll.PayrollAdjustment, payroll.LoanAdvance):
                    ddl = str(CreateTable(model.__table__, include_foreign_key_constraints=[]).compile(
                        dialect=engine.sync_engine.dialect,
                    ))
                    await conn.execute(text(ddl.replace("CREATE TABLE", "CREATE TEMPORARY TABLE", 1)))
                await conn.execute(text("CREATE TEMPORARY TABLE companies (id BIGINT PRIMARY KEY) ENGINE=InnoDB"))
                await conn.execute(text("INSERT INTO companies VALUES (7), (8)"))
                await conn.execute(text(
                    "CREATE TEMPORARY TABLE pf_statutory_rules ("
                    "id BIGINT PRIMARY KEY AUTO_INCREMENT, company_id BIGINT NOT NULL, "
                    "effective_from DATE NOT NULL, effective_to DATE NOT NULL, "
                    "employee_rate DECIMAL(5,2) NOT NULL, employer_rate DECIMAL(5,2) NOT NULL, "
                    "eps_rate DECIMAL(5,2) NOT NULL, pf_wage_ceiling DECIMAL(12,2) NOT NULL, "
                    "eps_wage_ceiling DECIMAL(12,2) NOT NULL, pf_on_actual_basic BOOLEAN NOT NULL, "
                    "created_by_id BIGINT, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, "
                    "UNIQUE KEY uq_test_company_start (company_id, effective_from)) ENGINE=InnoDB"
                ))
                await conn.execute(text(
                    "CREATE TEMPORARY TABLE payroll_activities (id BIGINT PRIMARY KEY AUTO_INCREMENT, "
                    "company_id BIGINT, user_id BIGINT, action VARCHAR(100), description TEXT, "
                    "entity_type VARCHAR(50), entity_id BIGINT, "
                    "created_at DATETIME DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB"
                ))
                await conn.execute(text(
                    "CREATE TEMPORARY TABLE epfo_payment_records (id BIGINT PRIMARY KEY AUTO_INCREMENT, "
                    "company_id BIGINT NOT NULL, wage_month DATE NOT NULL, challan_reference VARCHAR(120) NOT NULL, "
                    "filing_reference VARCHAR(120), amount DECIMAL(14,2) NOT NULL, paid_on DATE NOT NULL, "
                    "status VARCHAR(16) NOT NULL, created_by_id BIGINT, "
                    "created_at DATETIME DEFAULT CURRENT_TIMESTAMP, voided_by_id BIGINT, "
                    "voided_at DATETIME, void_reason VARCHAR(500)) ENGINE=InnoDB"
                ))
                await conn.execute(text(
                    "CREATE TEMPORARY TABLE employee_pf_memberships (id BIGINT PRIMARY KEY AUTO_INCREMENT, "
                    "company_id BIGINT NOT NULL, user_id BIGINT NOT NULL, effective_from DATE NOT NULL, "
                    "effective_to DATE NOT NULL, pf_applicable BOOLEAN NOT NULL, eps_applicable BOOLEAN NOT NULL, "
                    "created_by_id BIGINT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB"
                ))
                await conn.execute(text(
                    "CREATE TEMPORARY TABLE employee_pf_accounts (id BIGINT PRIMARY KEY AUTO_INCREMENT, "
                    "company_id BIGINT NOT NULL, user_id BIGINT NOT NULL, uan VARCHAR(12), "
                    "pf_account_number VARCHAR(40), opening_balance DECIMAL(14,2), opening_balance_as_of DATE, "
                    "created_at DATETIME DEFAULT CURRENT_TIMESTAMP, updated_at DATETIME DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB"
                ))
                await conn.execute(text(
                    "CREATE TEMPORARY TABLE pf_run_allocations (id BIGINT PRIMARY KEY AUTO_INCREMENT, "
                    "company_id BIGINT NOT NULL, payroll_run_id BIGINT NOT NULL, user_id BIGINT NOT NULL, "
                    "rule_id BIGINT NOT NULL, membership_id BIGINT NOT NULL, uan VARCHAR(12), "
                    "pf_wages DECIMAL(12,2) NOT NULL, eps_wages DECIMAL(12,2) NOT NULL, "
                    "employee_pf DECIMAL(12,2) NOT NULL, employer_epf DECIMAL(12,2) NOT NULL, "
                    "employer_eps DECIMAL(12,2) NOT NULL) ENGINE=InnoDB"
                ))
                await conn.execute(text(
                    "INSERT INTO employee_pf_accounts (company_id, user_id, uan, opening_balance) "
                    "VALUES (7, 11, '123456789012', 0)"
                ))
                await conn.commit()
                payload = PFStatutoryRuleCreate(
                    effective_from=date(2026, 1, 1), effective_to=date(2026, 12, 31),
                    employee_rate=12, employer_rate=12, eps_rate="8.33",
                    pf_wage_ceiling=15000, eps_wage_ceiling=15000, pf_on_actual_basic=False,
                )
                async with async_sessionmaker(bind=conn, expire_on_commit=False)() as session:
                    hr = SimpleNamespace(id=42, role=UserRole.hr)
                    rule = await payroll.create_pf_rule(payload, session, hr, SimpleNamespace(id=7))
                    rule_id = rule.id
                    with pytest.raises(ConflictError):
                        await payroll.create_pf_rule(payload, session, hr, SimpleNamespace(id=7))
                    await session.rollback()
                    assert len(await payroll.list_pf_rules(session, hr, SimpleNamespace(id=7))) == 1
                    assert len(await payroll.list_pf_rules(session, hr, SimpleNamespace(id=8))) == 0
                    original_get = session.get
                    session.get = AsyncMock(return_value=SimpleNamespace(company_id=7))
                    membership_payload = PFMembershipCreate(
                        user_id=11, effective_from=date(2026, 1, 1), effective_to=date(2026, 12, 31),
                        pf_applicable=True, eps_applicable=True,
                    )
                    membership = await payroll.create_pf_membership(
                        membership_payload, session, hr, SimpleNamespace(id=7),
                    )
                    membership_id = membership.id
                    with pytest.raises(ConflictError):
                        await payroll.create_pf_membership(membership_payload, session, hr, SimpleNamespace(id=7))
                    await session.rollback()
                    session.get = original_get
                    _, policies = await payroll._effective_pf_policies(
                        session, 7, [11], date(2026, 1, 1), date(2026, 1, 31),
                    )
                    wages, eps_wages, employee, epf, eps = policies[11][2].calculate(Decimal("20000"))
                    session.add(PFRunAllocation(
                        company_id=7, payroll_run_id=99, user_id=11, rule_id=rule_id, membership_id=membership_id,
                        uan=policies[11][1], pf_wages=wages, eps_wages=eps_wages, employee_pf=employee,
                        employer_epf=epf, employer_eps=eps,
                    ))
                    await session.commit()
                    stored = (await session.execute(select(PFRunAllocation))).scalar_one()
                    assert stored.employer_eps == Decimal("1249.50")
                    payment = await payroll.create_epfo_payment(
                        EPFOPaymentCreate(
                            wage_month=date(2026, 1, 1), paid_on=date(2026, 2, 1),
                            challan_reference="TRRN-123", amount="2400",
                        ), session, hr, SimpleNamespace(id=7),
                    )
                    payment_id = payment.id
                    payment = await payroll.void_epfo_payment(
                        payment_id, EPFOPaymentVoid(reason="Incorrect amount"), session, hr, SimpleNamespace(id=7),
                    )
                    assert payment.status == "Voided"
                    assert not await payroll.list_epfo_payments(session, hr, SimpleNamespace(id=8))

                    batch = payroll.PayrollBatch(
                        company_id=7, name="Synthetic PF payroll",
                        members=[payroll.PayrollBatchMember(
                            company_id=7, user_id=11, monthly_basic=Decimal("20000"),
                            monthly_hra=0, monthly_allowances=0, joined_on=date(2026, 1, 1),
                        )],
                    )
                    session.add(batch)
                    await session.commit()
                    batch_id = batch.id
                    monkeypatch.setattr(payroll, "_settings", AsyncMock(return_value=SimpleNamespace(
                        lop_enabled=False, esi_enabled=False, pt_enabled=False,
                        tds_enabled=False, rounding_type="No Round",
                    )))
                    monkeypatch.setattr(PayrollEngine, "lop", AsyncMock(
                        return_value=(20, Decimal("20"), Decimal("0")),
                    ))
                    preview_input = RunPreviewIn(
                        batch_id=batch_id, pay_period_start=date(2026, 1, 1),
                        pay_period_end=date(2026, 1, 31), use_effective_pf_rules=True,
                    )
                    preview = await payroll.preview_run(preview_input, session, hr, SimpleNamespace(id=7))
                    assert preview["pf_allocations"][0]["employer_eps"] == "1249.50"
                    create_input = RunCreateIn(
                        **preview_input.model_dump(), preview_fingerprint=preview["preview_fingerprint"],
                    )
                    batch = await session.get(payroll.PayrollBatch, batch_id)
                    batch.members[0].monthly_basic = Decimal("21000")
                    await session.commit()
                    with pytest.raises(ConflictError, match="changed since preview"):
                        await payroll.create_run(create_input, session, hr, SimpleNamespace(id=7))
                    await session.rollback()
                    batch = await session.get(payroll.PayrollBatch, batch_id)
                    batch.members[0].monthly_basic = Decimal("20000")
                    await session.commit()
                    run = await payroll.create_run(create_input, session, hr, SimpleNamespace(id=7))
                    allocations = await payroll.list_run_pf_allocations(run.id, session, hr, SimpleNamespace(id=7))
                    assert len(allocations) == 1 and allocations[0].employer_eps == Decimal("1249.50")
                    with pytest.raises(NotFoundError):
                        await payroll.list_run_pf_allocations(run.id, session, hr, SimpleNamespace(id=8))
                    with pytest.raises(ForbiddenError):
                        await payroll.list_run_pf_allocations(
                            run.id, session, SimpleNamespace(role=UserRole.employee), SimpleNamespace(id=7),
                        )
            finally:
                for table in ("pf_run_allocations", "employee_pf_accounts", "employee_pf_memberships",
                              "epfo_payment_records", "payroll_activities", "pf_statutory_rules", "companies",
                              "payroll_loans", "payroll_adjustments", "payslips", "payroll_runs",
                              "payroll_batch_members", "payroll_batches", "users"):
                    await conn.execute(text(f"DROP TEMPORARY TABLE IF EXISTS {table}"))
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_manual_epfo_payment_records_are_scoped_audited_and_correctable():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.execute(text("CREATE TABLE companies (id INTEGER PRIMARY KEY)"))
            await conn.execute(text("INSERT INTO companies VALUES (7), (8)"))
            await conn.execute(text(
                "CREATE TABLE epfo_payment_records (id INTEGER PRIMARY KEY AUTOINCREMENT, company_id INTEGER, "
                "wage_month DATE, challan_reference TEXT, filing_reference TEXT, amount NUMERIC, paid_on DATE, "
                "status TEXT, created_by_id INTEGER, created_at DATETIME DEFAULT CURRENT_TIMESTAMP, "
                "voided_by_id INTEGER, voided_at DATETIME, void_reason TEXT)"
            ))
            await conn.execute(text(
                "CREATE TABLE payroll_activities (id INTEGER PRIMARY KEY AUTOINCREMENT, company_id INTEGER, "
                "user_id INTEGER, action TEXT, description TEXT, entity_type TEXT, entity_id INTEGER, "
                "created_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
            ))
        hr = SimpleNamespace(id=42, role=UserRole.hr)
        company = SimpleNamespace(id=7)
        payload = EPFOPaymentCreate(
            wage_month=date(2026, 1, 1), paid_on=date(2026, 2, 1),
            challan_reference=" trrn-123 ", amount="2400.00",
        )
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            record = await payroll.create_epfo_payment(payload, session, hr, company)
            assert record.challan_reference == "TRRN-123" and record.status == "Recorded"
            assert EPFOPaymentRead.model_validate(record).created_by_id == 42
            record_id = record.id
            with pytest.raises(ConflictError):
                await payroll.create_epfo_payment(payload, session, hr, company)
            await session.rollback()
            with pytest.raises(NotFoundError):
                await payroll.void_epfo_payment(
                    record_id, EPFOPaymentVoid(reason="Incorrect amount"), session, hr, SimpleNamespace(id=8),
                )
            await session.rollback()
            record = await payroll.void_epfo_payment(
                record_id, EPFOPaymentVoid(reason="Incorrect amount"), session, hr, company,
            )
            assert record.status == "Voided" and record.voided_at and record.void_reason == "Incorrect amount"
            assert EPFOPaymentRead.model_validate(record).voided_by_id == 42
            replacement = await payroll.create_epfo_payment(payload, session, hr, company)
            assert replacement.id != record.id
            assert len(await payroll.list_epfo_payments(session, hr, company)) == 2
            with pytest.raises(ForbiddenError):
                await payroll.list_epfo_payments(session, SimpleNamespace(role=UserRole.employee), company)
            assert (await session.execute(text("SELECT COUNT(*) FROM payroll_activities"))).scalar_one() == 3
        with pytest.raises(ValidationError):
            EPFOPaymentCreate(wage_month=date(2026, 1, 2), paid_on=date(2026, 2, 1), challan_reference="X", amount=0)
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_employee_run_payslips_query_is_user_and_status_scoped():
    class Session:
        async def execute(self, statement):
            self.statement = statement
            return Result([])

    session = Session()
    result = await list_run_payslips(
        3, session, SimpleNamespace(id=11, role=UserRole.employee), SimpleNamespace(id=7)
    )
    assert result == []
    sql = str(session.statement)
    params = session.statement.compile().params.values()
    assert "payslips.user_id" in sql and "payslips.status" in sql
    assert 11 in params and ["Finalized", "Paid"] in params


@pytest.mark.asyncio
async def test_voiding_run_releases_only_its_applied_adjustments():
    run = SimpleNamespace(id=3, company_id=7, status="Review")
    adjustment = SimpleNamespace(status="applied", applied_run_id=3)

    class Session:
        get = AsyncMock(return_value=run)
        commit = AsyncMock()
        refresh = AsyncMock()

        async def execute(self, statement):
            self.statement = statement
            return Result([adjustment])

        def add(self, _item):
            pass

    session = Session()
    await void_run(3, session, SimpleNamespace(id=11, role=UserRole.hr), SimpleNamespace(id=7))
    assert run.status == "Voided"
    assert adjustment.status == "pending" and adjustment.applied_run_id is None
    sql = str(session.statement)
    assert "payroll_adjustments.company_id" in sql and "payroll_adjustments.applied_run_id" in sql
    assert {3, 7, "applied"}.issubset(set(session.statement.compile().params.values()))
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_payroll_excludes_future_adjustments(monkeypatch):
    class StopQuery(Exception):
        pass

    batch = SimpleNamespace(company_id=7, members=[SimpleNamespace(user_id=11, is_active=True)])

    class Session:
        get = AsyncMock(return_value=batch)

        async def execute(self, statement):
            self.statement = statement
            raise StopQuery

    monkeypatch.setattr(payroll, "_settings", AsyncMock(return_value=SimpleNamespace()))
    session = Session()
    payload = RunPreviewIn(
        batch_id=1, pay_period_start=date(2026, 1, 1), pay_period_end=date(2026, 1, 31)
    )
    with pytest.raises(StopQuery):
        await payroll._build_run(session, SimpleNamespace(id=1), SimpleNamespace(id=7), payload, commit=False)
    assert "payroll_adjustments.effective_date <=" in str(session.statement)
    assert date(2026, 1, 31) in session.statement.compile().params.values()


@pytest.mark.asyncio
async def test_employee_pf_account_uses_authenticated_company_and_user(monkeypatch):
    rows = AsyncMock(return_value=[{"user_id": 11}])
    monkeypatch.setattr(payroll, "_pf_rows", rows)
    session = object()
    result = await payroll.my_pf_account(
        session, SimpleNamespace(id=11, role=UserRole.employee), SimpleNamespace(id=7)
    )
    rows.assert_awaited_once_with(session, 7, [11])
    assert result == {"user_id": 11}


@pytest.mark.asyncio
@pytest.mark.parametrize("role", [UserRole.employee, UserRole.manager])
async def test_sensitive_payroll_lists_reject_non_hr(role):
    session = SimpleNamespace(execute=AsyncMock(), get=AsyncMock())
    actor = SimpleNamespace(id=11, role=role)
    company = SimpleNamespace(id=7)
    calls = [
        payroll.list_batches(session, actor, company),
        payroll.get_batch(1, session, actor, company),
        payroll.list_employee_salaries(session, actor, company),
        payroll.list_runs(session, actor, company),
        payroll.get_run(1, session, actor, company),
        payroll.list_adjustments(session, actor, company),
    ]
    for call in calls:
        with pytest.raises(ForbiddenError):
            await call
    session.execute.assert_not_awaited()
    session.get.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("role", [UserRole.hr, UserRole.hr_admin, UserRole.admin, UserRole.company_admin])
async def test_hr_can_access_payroll_lists(role):
    session = SimpleNamespace(execute=AsyncMock(return_value=Result([])))
    actor = SimpleNamespace(id=11, role=role)
    company = SimpleNamespace(id=7)
    assert await payroll.list_batches(session, actor, company) == []
    assert await payroll.list_employee_salaries(session, actor, company) == []
    assert await payroll.list_runs(session, actor, company) == []
    assert await payroll.list_adjustments(session, actor, company) == []