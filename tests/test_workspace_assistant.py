from datetime import date
from types import SimpleNamespace

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.ai import workspace_assistant
from app.api.v1.endpoints.ai_assistant import chat_with_policy_assistant
from app.models.user import UserRole
from app.schemas.ai_assistant import AIChatRequest


class Result:
    def __init__(self, rows):
        self.rows = rows

    def all(self):
        return self.rows

    def scalars(self):
        return self


class Session:
    def __init__(self, rows):
        self.rows = rows
        self.statements = []

    async def execute(self, statement):
        self.statements.append(statement)
        return Result(self.rows)


USER = SimpleNamespace(id=11, role=UserRole.employee)


@pytest.mark.asyncio
async def test_leave_requests_are_scoped_to_user_and_company():
    session = Session([(SimpleNamespace(value="sick"), date(2026, 12, 1),
                        date(2026, 12, 2), SimpleNamespace(value="pending"))])
    result = await workspace_assistant.answer_workspace_question(
        "My leave requests", session, USER, 7
    )
    statement = session.statements[0]
    sql = str(statement)
    assert "leave_applications.company_id" in sql
    assert "leave_applications.user_id" in sql
    assert set(statement.compile().params.values()) >= {7, 11}
    assert "2026-12-01 to 2026-12-02" in result["answer"]
    assert "pending" in result["answer"]
    assert result["sources"] == []


@pytest.mark.asyncio
async def test_leave_requests_exclude_other_users_and_companies():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as connection:
            await connection.execute(text(
                "CREATE TABLE leave_applications ("
                "id INTEGER PRIMARY KEY, company_id INTEGER, user_id INTEGER, "
                "leave_type TEXT, from_date DATE, to_date DATE, status TEXT, applied_at DATETIME)"
            ))
            await connection.execute(text(
                "INSERT INTO leave_applications VALUES "
                "(1, 7, 11, 'sick', '2026-12-01', '2026-12-02', 'pending', '2026-12-01'), "
                "(2, 7, 12, 'casual', '2026-12-03', '2026-12-04', 'approved', '2026-12-02'), "
                "(3, 8, 11, 'earned', '2026-12-05', '2026-12-06', 'rejected', '2026-12-03')"
            ))
        async with async_sessionmaker(engine)() as session:
            result = await workspace_assistant.answer_workspace_question(
                "My leave requests", session, USER, 7
            )
        assert "2026-12-01 to 2026-12-02" in result["answer"]
        assert "2026-12-03" not in result["answer"]
        assert "2026-12-05" not in result["answer"]
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_disabled_attendance_does_not_query_records(monkeypatch):
    async def disabled(*_args):
        return False

    monkeypatch.setattr(workspace_assistant, "_has_service", disabled)
    session = Session([])
    result = await workspace_assistant.answer_workspace_question(
        "My recent attendance", session, USER, 7
    )
    assert "not enabled" in result["answer"]
    assert not session.statements


@pytest.mark.asyncio
async def test_payslip_status_is_company_user_and_final_status_scoped(monkeypatch):
    async def enabled(*_args):
        return True

    monkeypatch.setattr(workspace_assistant, "_has_service", enabled)
    session = Session([(date(2026, 11, 1), date(2026, 11, 30), "Paid")])
    result = await workspace_assistant.answer_workspace_question(
        "My payslip status", session, USER, 7
    )
    statement = session.statements[0]
    sql = str(statement)
    params = statement.compile().params
    assert "payslips.company_id" in sql and "payslips.user_id" in sql
    assert "payroll_runs.company_id" in sql
    assert 7 in params.values() and 11 in params.values()
    assert ["Finalized", "Paid"] in params.values()
    assert "2026-11-30: Paid" in result["answer"]


@pytest.mark.asyncio
async def test_holidays_are_company_scoped_and_empty_is_explicit():
    session = Session([])
    result = await workspace_assistant.answer_workspace_question(
        "Upcoming holidays", session, USER, 7
    )
    statement = session.statements[0]
    assert "holidays.company_id" in str(statement)
    assert 7 in statement.compile().params.values()
    assert "No upcoming" in result["answer"]


@pytest.mark.asyncio
async def test_leave_balance_reuses_existing_calculation(monkeypatch):
    seen = []

    def calculate(user, applications, types):
        seen.append((user, applications, types))
        return {"casual": 1.5, "sick": 2, "earned": 3}

    monkeypatch.setattr(workspace_assistant, "compute_balance", calculate)

    class BalanceSession(Session):
        async def execute(self, statement):
            self.statements.append(statement)
            return Result([SimpleNamespace(is_active=True)] if len(self.statements) == 1 else [])

    session = BalanceSession([])
    result = await workspace_assistant.answer_workspace_question(
        "My leave balance", session, USER, 7
    )
    assert "Casual: 1.50 days" in result["answer"]
    assert seen[0][0] is USER
    assert "leave_types.company_id" in str(session.statements[0])
    assert "leave_applications.user_id" in str(session.statements[1])
    assert "leave_applications.company_id" in str(session.statements[1])
    assert set(session.statements[1].compile().params.values()) >= {7, 11}


@pytest.mark.asyncio
async def test_natural_language_leave_balance_question_uses_existing_calculation(monkeypatch):
    monkeypatch.setattr(
        workspace_assistant,
        "compute_balance",
        lambda *_args: {"casual": 2, "sick": 1, "earned": 0},
    )

    class BalanceSession(Session):
        async def execute(self, statement):
            self.statements.append(statement)
            return Result([SimpleNamespace(is_active=True)] if len(self.statements) == 1 else [])

    result = await workspace_assistant.answer_workspace_question(
        "How many leaves do I have?", BalanceSession([]), USER, 7
    )
    assert "Casual: 2.00 days" in result["answer"]


@pytest.mark.asyncio
async def test_attrition_by_department_is_hr_only_and_transparent():
    hr_user = SimpleNamespace(id=20, role=UserRole.hr_admin)
    session = Session([("Engineering", 5, 4), ("Sales", 3, 3)])
    result = await workspace_assistant.answer_workspace_question(
        "Show attrition by department", session, hr_user, 7
    )
    statement = session.statements[0]
    assert "employee_org.company_id" in str(statement)
    assert 7 in statement.compile().params.values()
    assert "Engineering: 4 active, 1 inactive" in result["answer"]
    assert "not an attrition rate" in result["answer"]

    forbidden = Session([])
    result = await workspace_assistant.answer_workspace_question(
        "Show attrition by department", forbidden, USER, 7
    )
    assert "Only HR administrators" in result["answer"]
    assert not forbidden.statements


@pytest.mark.asyncio
async def test_pending_tasks_are_scoped_to_user_and_company():
    session = Session([("Complete timesheet",)])
    result = await workspace_assistant.answer_workspace_question(
        "My pending tasks", session, USER, 7
    )
    statement = session.statements[0]
    assert "todos.company_id" in str(statement) and "todos.user_id" in str(statement)
    assert set(statement.compile().params.values()) >= {7, 11}
    assert "Complete timesheet" in result["answer"]


@pytest.mark.asyncio
async def test_workspace_mode_never_uses_policy_provider_for_unknown_question(monkeypatch):
    async def forbidden_provider(*_args):
        raise AssertionError("Workspace questions must stay local")

    monkeypatch.setattr(
        "app.api.v1.endpoints.ai_assistant.answer_question", forbidden_provider
    )
    session = Session([])
    result = await chat_with_policy_assistant(
        AIChatRequest(question="Show someone else's leave", mode="workspace"),
        USER,
        SimpleNamespace(id=7),
        session,
    )
    assert "cannot" in result["answer"]
    assert not session.statements
