# app/schemas/todo.py
from __future__ import annotations
from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class TodoBase(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)
    done: bool = False
    project_id: Optional[int] = None


class TodoCreate(TodoBase):
    assignee_id: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=3000)
    priority: Literal["low", "medium", "high", "urgent"] = "medium"
    due_date: datetime | None = None
    task_status: Literal["todo", "in_progress", "done"] = "todo"


class TodoUpdate(BaseModel):
    text: Optional[str] = Field(None, min_length=1, max_length=500)
    done: Optional[bool] = None
    sort_order: Optional[int] = None
    assignee_id: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=3000)
    priority: Literal["low", "medium", "high", "urgent"] | None = None
    due_date: datetime | None = None
    task_status: Literal["todo", "in_progress", "done"] | None = None
    project_id: int | None = Field(default=None, gt=0)


class TodoOut(TodoBase):
    id: int
    company_id: int
    user_id: int
    assigned_by: int | None = None
    assignee_name: str | None = None
    assigner_name: str | None = None
    description: str | None = None
    priority: str = "medium"
    due_date: datetime | None = None
    task_status: str = "todo"
    sort_order: int
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class TodoListResponse(BaseModel):
    items: List[TodoOut]
    total: int
    pending: int
    done: int