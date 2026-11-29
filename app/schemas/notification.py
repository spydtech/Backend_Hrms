# app/schemas/notification.py
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class NotificationActor(BaseModel):
    id: int
    name: str
    profile_image: str | None = None


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    actor_id: int | None = None
    type: str
    title: str
    body: str | None = None
    link: str | None = None
    related_id: int | None = None
    is_read: bool
    read_at: datetime | None = None
    created_at: datetime
    actor: NotificationActor | None = None


class NotificationListResponse(BaseModel):
    total: int
    unread: int
    items: list[NotificationRead]


class UnreadCountResponse(BaseModel):
    total: int
    by_type: dict[str, int] = {}


class NotificationStats(BaseModel):
    total: int
    unread: int
    by_type: dict[str, int] = {}


class BroadcastRequest(BaseModel):
    """HR-only: send a manual notification to a chosen audience."""

    audience: Literal["all", "role", "users"] = "all"
    roles: list[str] | None = Field(
        default=None,
        description="Required when audience='role'. e.g. ['employee'] or ['hr_admin','admin']",
    )
    user_ids: list[int] | None = Field(
        default=None, description="Required when audience='users'"
    )
    title: str = Field(min_length=1, max_length=200)
    body: str | None = None
    link: str | None = None


class BroadcastResponse(BaseModel):
    success: bool = True
    sent_to: int