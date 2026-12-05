# # app/schemas/chat.py
# from datetime import datetime

# from pydantic import BaseModel, ConfigDict, Field


# class ChatUserRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)

#     id: int
#     name: str
#     role: str
#     employee_id: str | None = None
#     profileImage: str | None = Field(default=None, validation_alias="profile_image")
#     online: bool = False


# class ChatMessageRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     sender_id: int
#     receiver_id: int
#     content: str | None = None
#     file_url: str | None = None
#     file_name: str | None = None
#     file_type: str | None = None
#     is_read: bool
#     created_at: datetime


# class ChatConversationRead(BaseModel):
#     user_id: int
#     name: str
#     role: str
#     profile_image: str | None = None
#     last_message: str | None = None
#     last_message_at: datetime
#     last_message_sender_id: int
#     unread_count: int = 0


# class UnreadCountRead(BaseModel):
#     total: int
#     by_sender: dict[int, int] = {}




# # app/schemas/chat.py
# from datetime import datetime

# from pydantic import BaseModel, ConfigDict, Field


# class ChatUserRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True, populate_by_name=True)

#     id: int
#     name: str
#     role: str
#     employee_id: str | None = None
#     profileImage: str | None = Field(
#         default=None, validation_alias="profile_image"
#     )
#     online: bool = False


# class ChatMessageRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     sender_id: int
#     receiver_id: int
#     content: str | None = None
#     file_url: str | None = None
#     file_name: str | None = None
#     file_type: str | None = None
#     is_read: bool
#     created_at: datetime


# class ChatConversationRead(BaseModel):
#     user_id: int
#     name: str
#     role: str
#     profile_image: str | None = None
#     last_message: str | None = None
#     last_message_at: datetime
#     last_message_sender_id: int
#     unread_count: int = 0


# class UnreadCountRead(BaseModel):
#     total: int
#     by_sender: dict[int, int] = {}


# app/schemas/chat.py — full replacement
from __future__ import annotations
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ChatUserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    name: str
    role: str
    employee_id: Optional[str] = None
    profileImage: Optional[str] = Field(default=None, validation_alias="profile_image")
    online: bool = False


class ChatMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sender_id: int
    receiver_id: Optional[int] = None
    group_id: Optional[int] = None
    content: Optional[str] = None
    file_url: Optional[str] = None
    file_name: Optional[str] = None
    file_type: Optional[str] = None
    is_read: bool
    created_at: datetime


class ChatConversationRead(BaseModel):
    """Unified row for both DMs and groups."""
    kind: str = "dm"               # "dm" | "group"
    user_id: Optional[int] = None  # for DMs
    group_id: Optional[int] = None # for groups
    name: str
    role: str = ""
    profile_image: Optional[str] = None
    last_message: Optional[str] = None
    last_message_at: datetime
    last_message_sender_id: int
    unread_count: int = 0
    member_count: int = 0          # groups only


class UnreadCountRead(BaseModel):
    total: int
    by_sender: dict[int, int] = {}


# ── Groups ─────────────────────────────────────────────
class ChatGroupMemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    user_id: int
    name: str
    role: str = ""
    profileImage: Optional[str] = Field(default=None, validation_alias="profile_image")
    is_admin: bool = False


class ChatGroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: Optional[str] = None
    avatar_url: Optional[str] = None
    created_by: Optional[int] = None
    created_at: datetime
    members: List[ChatGroupMemberRead] = []


class ChatGroupCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = Field(None, max_length=255)
    member_ids: List[int] = Field(default_factory=list)


class ChatGroupUpdateMembers(BaseModel):
    add_ids: List[int] = Field(default_factory=list)
    remove_ids: List[int] = Field(default_factory=list)


# ── Call logs ──────────────────────────────────────────
class CallLogCreate(BaseModel):
    peer_user_id: Optional[int] = None
    group_id: Optional[int] = None
    call_type: str = Field(..., pattern="^(audio|video)$")
    direction: str = Field(..., pattern="^(in|out)$")
    outcome: str = Field(..., pattern="^(completed|missed|rejected|failed)$")
    duration_sec: int = 0


class CallLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int
    peer_user_id: Optional[int] = None
    group_id: Optional[int] = None
    call_type: str
    direction: str
    outcome: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    duration_sec: int