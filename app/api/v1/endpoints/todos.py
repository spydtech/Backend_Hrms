# app/api/v1/endpoints/todos.py
from __future__ import annotations
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select, delete, update, or_
from sqlalchemy.ext.asyncio import AsyncSession

# ── These two lines are the only thing that needs fixing ──────
from app.db.session import get_db                        # ✅ correct in your project?
from app.api.deps import get_current_user                # ✅ was app.dependencies
# ──────────────────────────────────────────────────────────────

from app.models.user import User, UserRole
from app.models.team import Team, team_members
from app.models.project import Project
from app.models.todo import Todo
from app.schemas.todo import (
    TodoCreate,
    TodoOut,
    TodoUpdate,
    TodoListResponse,
)

router = APIRouter(prefix="/todos", tags=["Todos"])


def _can_manage(user: User) -> bool:
    return user.role in {UserRole.super_admin, UserRole.company_admin, UserRole.admin, UserRole.hr_admin, UserRole.hr, UserRole.manager}


async def _can_assign(db, user: User, target_id: int, project_id: int | None) -> bool:
    if user.id == target_id or _can_manage(user):
        return True
    if project_id:
        project = await db.get(Project, project_id)
        if project and project.team_lead_id == user.id:
            return True
    target = await db.get(User, target_id)
    if not target or target.company_id != user.company_id:
        return False
    team = (await db.execute(select(team_members.c.team_id).join(Team, Team.id == team_members.c.team_id).where(
        Team.company_id == user.company_id, Team.lead_id == user.id, team_members.c.user_id == target_id,
    ))).first()
    if team:
        return True
    project_team = (await db.execute(select(team_members.c.team_id).join(
        Project, Project.team_id == team_members.c.team_id,
    ).where(Project.company_id == user.company_id, Project.team_lead_id == user.id,
            team_members.c.user_id == target_id))).first()
    return bool(project_team)


def _visible(user):
    return or_(Todo.user_id == user.id, Todo.assigned_by == user.id)


def _todo_out(todo):
    return TodoOut.model_validate(todo).model_copy(update={
        "assignee_name": todo.user.name if todo.user else None,
        "assigner_name": todo.assigner.name if todo.assigner else None,
        "priority": todo.priority or "medium", "task_status": todo.task_status or ("done" if todo.done else "todo"),
    })


def _date(value):
    return value.astimezone(timezone.utc).replace(tzinfo=None) if value and value.utcoffset() is not None else value


# ────────────────────────────────────────────────────────────
# Helpers — every query is scoped by company_id AND user_id
# ────────────────────────────────────────────────────────────
def _company_id(user: User) -> int:
    cid = getattr(user, "company_id", None)
    if not cid:
        raise HTTPException(
            status_code=403,
            detail="Your account is not linked to a company.",
        )
    return int(cid)


async def _get_owned_todo(
    db: AsyncSession, todo_id: int, company_id: int, user_id: int
) -> Todo:
    todo = (
        await db.execute(
            select(Todo).where(
                Todo.id == todo_id,
                Todo.company_id == company_id,
                or_(Todo.user_id == user_id, Todo.assigned_by == user_id),
            )
        )
    ).scalar_one_or_none()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.get("/assignees")
async def list_assignees(
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user),
):
    company_id = _company_id(current_user)
    if _can_manage(current_user):
        rows = (await db.execute(select(User.id, User.name, User.email).where(
            User.company_id == company_id, User.is_active.is_(True),
        ).order_by(User.name))).all()
    else:
        rows = (await db.execute(select(User.id, User.name, User.email).join(
            team_members, team_members.c.user_id == User.id,
        ).join(Team, Team.id == team_members.c.team_id).where(
            Team.company_id == company_id, Team.lead_id == current_user.id, User.is_active.is_(True),
        ).distinct().order_by(User.name))).all()
        project_rows = (await db.execute(select(User.id, User.name, User.email).join(
            team_members, team_members.c.user_id == User.id,
        ).join(Project, Project.team_id == team_members.c.team_id).where(
            Project.company_id == company_id, Project.team_lead_id == current_user.id, User.is_active.is_(True),
        ).distinct().order_by(User.name))).all()
        rows = list({row.id: row for row in [*rows, *project_rows]}.values())
    return [{"id": row.id, "name": row.name, "email": row.email} for row in rows if row.id != current_user.id]


async def _next_sort_order(db: AsyncSession, company_id: int, user_id: int) -> int:
    max_order = (
        await db.execute(
            select(func.coalesce(func.max(Todo.sort_order), 0)).where(
                Todo.company_id == company_id, Todo.user_id == user_id
            )
        )
    ).scalar_one()
    return int(max_order or 0) + 1


# ────────────────────────────────────────────────────────────
# List
# ────────────────────────────────────────────────────────────
@router.get("", response_model=TodoListResponse)
async def list_todos(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    done: Optional[bool] = Query(None),
    project_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    assignee_id: Optional[int] = Query(None),
    assigned: Optional[bool] = Query(None),
    priority: Optional[str] = Query(None),
    task_status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=500),
):
    company_id = _company_id(current_user)

    base = select(Todo).where(
        Todo.company_id == company_id,
        _visible(current_user),
    )
    if done is not None:
        base = base.where(Todo.done.is_(done))
    if project_id is not None:
        base = base.where(Todo.project_id == project_id)
    if search:
        base = base.where(Todo.text.ilike(f"%{search}%"))
    if assignee_id is not None:
        base = base.where(Todo.user_id == assignee_id)
    if assigned is not None:
        base = base.where(Todo.assigned_by.is_not(None) if assigned else Todo.assigned_by.is_(None))
    if priority:
        base = base.where(Todo.priority == priority)
    if task_status:
        base = base.where(Todo.task_status == task_status)
    filters = base.whereclause

    ordered = base.order_by(
        Todo.done.asc(), Todo.sort_order.asc(), Todo.created_at.desc()
    )
    items = (await db.execute(ordered.offset(skip).limit(limit))).scalars().all()

    total = (
        await db.execute(
            select(func.count())
            .select_from(Todo)
            .where(filters)
        )
    ).scalar_one()

    done_count = (
        await db.execute(
            select(func.count())
            .select_from(Todo)
            .where(filters, Todo.done.is_(True))
        )
    ).scalar_one()

    return TodoListResponse(
        items=[_todo_out(i) for i in items],
        total=int(total),
        pending=int(total) - int(done_count),
        done=int(done_count),
    )


# ────────────────────────────────────────────────────────────
# Create
# ────────────────────────────────────────────────────────────
@router.post("", response_model=TodoOut, status_code=status.HTTP_201_CREATED)
async def create_todo(
    payload: TodoCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company_id = _company_id(current_user)

    if payload.project_id is not None:
        proj = (
            await db.execute(
                select(Project).where(
                    Project.id == payload.project_id,
                    Project.company_id == company_id,
                )
            )
        ).scalar_one_or_none()
        if not proj:
            raise HTTPException(
                status_code=404,
                detail="Project not found in your company",
            )
    assignee_id = payload.assignee_id or current_user.id
    if assignee_id != current_user.id:
        if not await _can_assign(db, current_user, assignee_id, payload.project_id):
            raise HTTPException(status_code=403, detail="You cannot assign tasks to this employee")
        assignee = await db.get(User, assignee_id)
        if not assignee or assignee.company_id != company_id:
            raise HTTPException(status_code=404, detail="Assignee not found in your company")
        if payload.project_id is not None:
            project = await db.get(Project, payload.project_id)
            if project and project.team_id:
                member = (await db.execute(select(team_members.c.user_id).where(
                    team_members.c.team_id == project.team_id, team_members.c.user_id == assignee_id,
                ))).first()
                if not member and project.team_lead_id != assignee_id and not _can_manage(current_user):
                    raise HTTPException(status_code=403, detail="Assignee must belong to this project team")

    order = await _next_sort_order(db, company_id, assignee_id)
    todo = Todo(
        company_id=company_id,
        user_id=assignee_id,
        assigned_by=current_user.id if assignee_id != current_user.id else None,
        text=payload.text.strip(),
        description=payload.description, priority=payload.priority, due_date=_date(payload.due_date),
        task_status="done" if payload.done else payload.task_status,
        done=payload.done or payload.task_status == "done",
        project_id=payload.project_id,
        sort_order=order,
        completed_at=datetime.utcnow() if payload.done or payload.task_status == "done" else None,
    )
    db.add(todo)
    await db.commit()
    await db.refresh(todo)
    return _todo_out(todo)


# ────────────────────────────────────────────────────────────
# Update
# ────────────────────────────────────────────────────────────
@router.patch("/{todo_id}", response_model=TodoOut)
async def update_todo(
    todo_id: int,
    payload: TodoUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company_id = _company_id(current_user)
    todo = await _get_owned_todo(db, todo_id, company_id, current_user.id)
    if todo.user_id != current_user.id and todo.assigned_by != current_user.id:
        raise HTTPException(status_code=403, detail="Only the assignee or assigner can edit this task")
    if todo.assigned_by and todo.assigned_by != current_user.id and not _can_manage(current_user):
        if any(key in payload.model_fields_set for key in ("text", "description", "priority", "due_date", "sort_order", "project_id", "assignee_id")):
            raise HTTPException(status_code=403, detail="Assigned task details are managed by the assigner. You can update the status only.")
    if payload.assignee_id is not None and payload.assignee_id != todo.user_id:
        if todo.assigned_by not in {None, current_user.id} and not _can_manage(current_user):
            raise HTTPException(status_code=403, detail="Only the assigner can reassign this task")
        if not await _can_assign(db, current_user, payload.assignee_id, todo.project_id):
            raise HTTPException(status_code=403, detail="You cannot assign tasks to this employee")
        assignee = await db.get(User, payload.assignee_id)
        if not assignee or assignee.company_id != company_id:
            raise HTTPException(status_code=404, detail="Assignee not found in your company")
        todo.user_id = assignee.id
        todo.assigned_by = current_user.id if assignee.id != current_user.id else None
    if "project_id" in payload.model_fields_set and payload.project_id != todo.project_id:
        if todo.assigned_by and todo.assigned_by != current_user.id and not _can_manage(current_user):
            raise HTTPException(status_code=403, detail="Only the assigner can change the project")
        if payload.project_id is not None:
            project = await db.get(Project, payload.project_id)
            if not project or project.company_id != company_id:
                raise HTTPException(status_code=404, detail="Project not found in your company")
        todo.project_id = payload.project_id
    if "description" in payload.model_fields_set:
        todo.description = payload.description
    if payload.priority is not None:
        todo.priority = payload.priority
    if "due_date" in payload.model_fields_set:
        todo.due_date = _date(payload.due_date)
    if payload.task_status is not None:
        todo.task_status = payload.task_status
        todo.done = payload.task_status == "done"
        todo.completed_at = datetime.utcnow() if todo.done else None

    if payload.text is not None:
        todo.text = payload.text.strip()
    if payload.sort_order is not None:
        todo.sort_order = payload.sort_order
    if payload.done is not None and payload.done != todo.done:
        todo.done = payload.done
        todo.task_status = "done" if payload.done else "todo"
        todo.completed_at = datetime.utcnow() if payload.done else None

    await db.commit()
    await db.refresh(todo)
    return _todo_out(todo)


# ────────────────────────────────────────────────────────────
# Toggle
# ────────────────────────────────────────────────────────────
@router.post("/{todo_id}/toggle", response_model=TodoOut)
async def toggle_todo(
    todo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company_id = _company_id(current_user)
    todo = await _get_owned_todo(db, todo_id, company_id, current_user.id)
    todo.done = not todo.done
    todo.task_status = "done" if todo.done else "todo"
    todo.completed_at = datetime.utcnow() if todo.done else None
    await db.commit()
    await db.refresh(todo)
    return _todo_out(todo)


# ────────────────────────────────────────────────────────────
# Delete
# ────────────────────────────────────────────────────────────
@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company_id = _company_id(current_user)
    todo = await _get_owned_todo(db, todo_id, company_id, current_user.id)
    if todo.assigned_by and todo.assigned_by != current_user.id:
        raise HTTPException(status_code=403, detail="Only the assigner can delete this task")
    await db.delete(todo)
    await db.commit()
    return


# ────────────────────────────────────────────────────────────
# Bulk: clear done
# ────────────────────────────────────────────────────────────
@router.delete("/done/all", status_code=status.HTTP_200_OK)
async def clear_completed(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company_id = _company_id(current_user)
    result = await db.execute(
        delete(Todo).where(
            Todo.company_id == company_id,
            Todo.user_id == current_user.id,
            Todo.done.is_(True),
        )
    )
    await db.commit()
    return {"deleted": result.rowcount or 0}


# ────────────────────────────────────────────────────────────
# Bulk: reorder
# ────────────────────────────────────────────────────────────
@router.post("/reorder", response_model=dict)
async def reorder_todos(
    order: List[int],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Body: JSON array of todo IDs in desired order, e.g. [12, 3, 7, 9]
    """
    company_id = _company_id(current_user)
    if not order:
        return {"updated": 0}

    owned = (
        await db.execute(
            select(Todo.id).where(
                Todo.company_id == company_id,
                Todo.user_id == current_user.id,
                Todo.id.in_(order),
            )
        )
    ).scalars().all()
    owned_set = set(owned)

    updated = 0
    for idx, tid in enumerate(order):
        if tid not in owned_set:
            continue
        await db.execute(
            update(Todo)
            .where(
                Todo.id == tid,
                Todo.company_id == company_id,
                Todo.user_id == current_user.id,
            )
            .values(sort_order=idx)
        )
        updated += 1

    await db.commit()
    return {"updated": updated}