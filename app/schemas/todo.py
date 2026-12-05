# app/schemas/todo.py
from __future__ import annotations
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class TodoBase(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)
    done: bool = False
    project_id: Optional[int] = None


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    text: Optional[str] = Field(None, min_length=1, max_length=500)
    done: Optional[bool] = None
    sort_order: Optional[int] = None


class TodoOut(TodoBase):
    id: int
    company_id: int
    user_id: int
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