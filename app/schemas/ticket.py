# app/schemas/ticket.py
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TicketPriority = Literal["High", "Medium", "Low"]
TicketStatus = Literal["Pending", "In Progress", "Resolved", "Rejected", "Closed"]


class TicketCreate(BaseModel):
    subject: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=2, max_length=5000)
    category: str = Field(default="IT Support", max_length=50)
    priority: TicketPriority = "Medium"
    # For admin/HR creating on behalf of an employee
    employee_email: str | None = None
    assigned_to_id: int | None = None


class TicketUpdate(BaseModel):
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_to_id: int | None = None
    category: str | None = None


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_no: str
    subject: str
    description: str | None = None
    category: str
    priority: str
    status: str

    created_by_id: int
    created_by_name: str | None = None
    created_by_email: str | None = None
    created_by_image: str | None = None

    assigned_to_id: int | None = None
    assigned_to_name: str | None = None
    assigned_to_image: str | None = None

    assigned_by_id: int | None = None
    assigned_by_name: str | None = None

    message_count: int = 0
    unread_count: int = 0

    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None = None


class TicketListResponse(BaseModel):
    total: int
    items: list[TicketRead]


class TicketMessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)


class TicketMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    sender_id: int
    sender_name: str | None = None
    sender_role: str | None = None
    sender_image: str | None = None
    content: str
    is_read: bool
    created_at: datetime


class TicketStats(BaseModel):
    total: int
    pending: int
    in_progress: int
    resolved: int
    rejected: int
    closed: int