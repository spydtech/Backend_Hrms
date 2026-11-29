# app/api/v1/endpoints/todos.py
from __future__ import annotations
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

# ── These two lines are the only thing that needs fixing ──────
from app.db.session import get_db                        # ✅ correct in your project?
from app.api.deps import get_current_user                # ✅ was app.dependencies
# ──────────────────────────────────────────────────────────────

from app.models.user import User
from app.models.project import Project
from app.models.todo import Todo
from app.schemas.todo import (
    TodoCreate,
    TodoOut,
    TodoUpdate,
    TodoListResponse,
)

router = APIRouter(prefix="/todos", tags=["Todos"])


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
                Todo.user_id == user_id,
            )
        )
    ).scalar_one_or_none()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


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
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=500),
):
    company_id = _company_id(current_user)

    base = select(Todo).where(
        Todo.company_id == company_id,
        Todo.user_id == current_user.id,
    )
    if done is not None:
        base = base.where(Todo.done.is_(done))
    if project_id is not None:
        base = base.where(Todo.project_id == project_id)
    if search:
        base = base.where(Todo.text.ilike(f"%{search}%"))

    ordered = base.order_by(
        Todo.done.asc(), Todo.sort_order.asc(), Todo.created_at.desc()
    )
    items = (await db.execute(ordered.offset(skip).limit(limit))).scalars().all()

    total = (
        await db.execute(
            select(func.count())
            .select_from(Todo)
            .where(
                Todo.company_id == company_id,
                Todo.user_id == current_user.id,
            )
        )
    ).scalar_one()

    done_count = (
        await db.execute(
            select(func.count())
            .select_from(Todo)
            .where(
                Todo.company_id == company_id,
                Todo.user_id == current_user.id,
                Todo.done.is_(True),
            )
        )
    ).scalar_one()

    return TodoListResponse(
        items=[TodoOut.model_validate(i) for i in items],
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

    order = await _next_sort_order(db, company_id, current_user.id)
    todo = Todo(
        company_id=company_id,
        user_id=current_user.id,
        text=payload.text.strip(),
        done=payload.done,
        project_id=payload.project_id,
        sort_order=order,
        completed_at=datetime.utcnow() if payload.done else None,
    )
    db.add(todo)
    await db.commit()
    await db.refresh(todo)
    return TodoOut.model_validate(todo)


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

    if payload.text is not None:
        todo.text = payload.text.strip()
    if payload.sort_order is not None:
        todo.sort_order = payload.sort_order
    if payload.done is not None and payload.done != todo.done:
        todo.done = payload.done
        todo.completed_at = datetime.utcnow() if payload.done else None

    await db.commit()
    await db.refresh(todo)
    return TodoOut.model_validate(todo)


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
    todo.completed_at = datetime.utcnow() if todo.done else None
    await db.commit()
    await db.refresh(todo)
    return TodoOut.model_validate(todo)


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