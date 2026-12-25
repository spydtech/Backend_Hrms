from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.api.v1.endpoints import todos
from app.models.user import UserRole


@pytest.mark.asyncio
async def test_team_lead_can_assign_to_team_member_only():
    session = AsyncMock()
    user = SimpleNamespace(id=1, role=UserRole.employee, company_id=7)
    session.get.return_value = SimpleNamespace(company_id=7)
    result = MagicMock()
    result.first.return_value = (3,)
    session.execute.return_value = result
    assert await todos._can_assign(session, user, 2, None)
    result.first.return_value = None
    assert not await todos._can_assign(session, user, 3, None)


@pytest.mark.asyncio
async def test_manager_can_assign_but_other_tenant_is_rejected():
    session = AsyncMock()
    manager = SimpleNamespace(id=1, role=UserRole.manager, company_id=7)
    assert await todos._can_assign(session, manager, 2, None)
    employee = SimpleNamespace(id=1, role=UserRole.employee, company_id=7)
    session.get.return_value = SimpleNamespace(company_id=8)
    assert not await todos._can_assign(session, employee, 2, None)


def test_project_team_lead_can_edit_but_other_employee_cannot():
    from app.api.v1.endpoints.projects import _can_edit_project
    project = SimpleNamespace(team_lead_id=2)
    assert _can_edit_project(SimpleNamespace(id=2, role=UserRole.employee), project)
    assert not _can_edit_project(SimpleNamespace(id=3, role=UserRole.employee), project)
    assert _can_edit_project(SimpleNamespace(id=3, role=UserRole.manager), project)


def test_task_schema_supports_priority_due_date_and_status():
    from datetime import datetime
    from app.schemas.todo import TodoCreate, TodoUpdate
    task = TodoCreate(text="Prepare report", assignee_id=2, priority="urgent",
                      due_date=datetime(2026, 12, 30), description="Monthly report", task_status="in_progress")
    assert task.priority == "urgent"
    assert task.task_status == "in_progress"
    assert task.due_date.day == 30
    assert TodoUpdate(due_date=None).model_fields_set == {"due_date"}


def test_standalone_task_does_not_require_project():
    from app.schemas.todo import TodoCreate, TodoUpdate
    task = TodoCreate(text="Follow up", assignee_id=2)
    assert task.project_id is None
    assert TodoUpdate(project_id=None).model_fields_set == {"project_id"}


@pytest.mark.asyncio
async def test_employee_can_edit_assigned_task_without_reassigning(monkeypatch):
    from datetime import datetime
    from app.models.todo import Todo
    from app.schemas.todo import TodoUpdate

    user = SimpleNamespace(id=3, company_id=7, role=UserRole.employee)
    task = Todo(id=1, company_id=7, user_id=3, assigned_by=2, text="Task", done=False,
                sort_order=1, priority="medium", task_status="todo",
                created_at=datetime(2026, 1, 1), updated_at=datetime(2026, 1, 1))
    task.user = SimpleNamespace(name="Employee")
    task.assigner = SimpleNamespace(name="Manager")
    monkeypatch.setattr(todos, "_get_owned_todo", AsyncMock(return_value=task))
    session = AsyncMock()
    session.get.return_value = SimpleNamespace(company_id=7)
    from fastapi import HTTPException
    with pytest.raises(HTTPException, match="status only"):
        await todos.update_todo(1, TodoUpdate(assignee_id=3, project_id=None, text="Updated"), session, user)
    result = await todos.update_todo(1, TodoUpdate(task_status="in_progress"), session, user)
    assert result.task_status == "in_progress"
    session.get.assert_not_awaited()
