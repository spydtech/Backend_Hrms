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




# app/schemas/chat.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChatUserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    name: str
    role: str
    employee_id: str | None = None
    profileImage: str | None = Field(
        default=None, validation_alias="profile_image"
    )
    online: bool = False


class ChatMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sender_id: int
    receiver_id: int
    content: str | None = None
    file_url: str | None = None
    file_name: str | None = None
    file_type: str | None = None
    is_read: bool
    created_at: datetime


class ChatConversationRead(BaseModel):
    user_id: int
    name: str
    role: str
    profile_image: str | None = None
    last_message: str | None = None
    last_message_at: datetime
    last_message_sender_id: int
    unread_count: int = 0


class UnreadCountRead(BaseModel):
    total: int
    by_sender: dict[int, int] = {}