from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest
from fastapi import FastAPI

from app.ai.workspace_assistant import answer_workspace_question
from app.api.deps import get_current_user, get_db
from app.api.v1.endpoints import appreciation, support
from app.exceptions import ForbiddenError, register_exception_handlers
from app.models.user import UserRole


def user(role, company_id=7):
    return SimpleNamespace(id=11, role=role, company_id=company_id)


@pytest.mark.parametrize("role", [UserRole.admin, UserRole.company_admin, UserRole.hr_admin])
def test_company_support_roles(role):
    support._require_company_support(user(role))


@pytest.mark.parametrize("role", [UserRole.employee, UserRole.manager, UserRole.hr, UserRole.super_admin])
@pytest.mark.asyncio
async def test_company_support_denied_for_other_roles(role):
    session = SimpleNamespace(get=AsyncMock(), execute=AsyncMock())
    actor = user(role)
    with pytest.raises(ForbiddenError):
        await support.my_company_tickets(session, actor)
    with pytest.raises(ForbiddenError):
        await support.create_ticket(
            support.TicketCreate(subject="Problem", description="A service issue"), session, actor
        )
    if role != UserRole.super_admin:
        with pytest.raises(ForbiddenError):
            await support._load_ticket(session, 1, actor)
    session.get.assert_not_awaited()
    session.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_support_ticket_from_another_company_is_denied():
    session = SimpleNamespace(get=AsyncMock(return_value=SimpleNamespace(company_id=8)))
    with pytest.raises(ForbiddenError):
        await support._load_ticket(session, 1, user(UserRole.admin))


@pytest.mark.parametrize(
    "role",
    [UserRole.admin, UserRole.company_admin, UserRole.hr, UserRole.hr_admin, UserRole.manager],
)
@pytest.mark.asyncio
async def test_authorized_roles_can_give_appreciation(role, monkeypatch):
    session = SimpleNamespace(
        get=AsyncMock(return_value=SimpleNamespace(id=12, company_id=7)),
        add=lambda item: None,
        commit=AsyncMock(),
        refresh=AsyncMock(),
    )
    monkeypatch.setattr(appreciation, "_serialize", AsyncMock(return_value=[{"ok": True}]))
    result = await appreciation.give(
        appreciation.AppreciationCreate(recipient_id=12, message="Great work"),
        session, user(role),
    )
    assert result == {"ok": True}
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_employee_cannot_create_or_delete_appreciation():
    session = SimpleNamespace(get=AsyncMock())
    with pytest.raises(ForbiddenError):
        await appreciation.give(
            appreciation.AppreciationCreate(recipient_id=12, message="Great work"),
            session, user(UserRole.employee),
        )
    with pytest.raises(ForbiddenError):
        await appreciation.remove(1, session, user(UserRole.employee))
    session.get.assert_not_awaited()


@pytest.mark.asyncio
async def test_manager_cannot_award_employee_of_month():
    session = SimpleNamespace(get=AsyncMock(return_value=SimpleNamespace(id=12, company_id=7)))
    with pytest.raises(ForbiddenError):
        await appreciation.give(
            appreciation.AppreciationCreate(
                recipient_id=12, message="Great work", is_employee_of_month=True
            ),
            session, user(UserRole.manager),
        )


@pytest.mark.asyncio
async def test_support_assistant_is_company_scoped_and_denies_employees():
    result = SimpleNamespace(all=lambda: [(1, "Service issue", "open")])
    session = SimpleNamespace(execute=AsyncMock(return_value=result))
    response = await answer_workspace_question("Support ticket status", session, user(UserRole.hr_admin), 7)
    statement = session.execute.await_args.args[0]
    assert "support_tickets.company_id" in str(statement)
    assert 7 in statement.compile().params.values()
    assert "#1 Service issue: open" in response["answer"]
    session.execute.reset_mock()
    response = await answer_workspace_question("Support ticket status", session, user(UserRole.employee), 7)
    assert "Only company administrators" in response["answer"]
    session.execute.assert_not_awaited()


@pytest.mark.parametrize("role", [UserRole.employee, UserRole.manager, UserRole.hr])
@pytest.mark.asyncio
async def test_http_endpoints_reject_unauthorized_support_access(role):
    session = SimpleNamespace(get=AsyncMock(), execute=AsyncMock())
    app = FastAPI()
    app.include_router(support.router)
    register_exception_handlers(app)
    app.dependency_overrides[get_current_user] = lambda: user(role)
    app.dependency_overrides[get_db] = lambda: session
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        responses = [
            await client.get("/support/tickets"),
            await client.post("/support/tickets", json={
                "subject": "Service issue", "description": "A service issue"
            }),
            await client.get("/support/tickets/1"),
            await client.post("/support/tickets/1/messages", json={"body": "Hello"}),
        ]
    assert [response.status_code for response in responses] == [403] * 4
    session.get.assert_not_awaited()
    session.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_http_endpoint_rejects_employee_appreciation():
    session = SimpleNamespace(get=AsyncMock())
    app = FastAPI()
    app.include_router(appreciation.router)
    register_exception_handlers(app)
    app.dependency_overrides[get_current_user] = lambda: user(UserRole.employee)
    app.dependency_overrides[get_db] = lambda: session
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post("/appreciation", json={
            "recipient_id": 12, "message": "Great work"
        })
    assert response.status_code == 403
    session.get.assert_not_awaited()
