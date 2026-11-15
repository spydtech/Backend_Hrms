# # app/schemas/post.py
# from datetime import datetime

# from pydantic import BaseModel, ConfigDict, Field


# class PostAuthor(BaseModel):
#     id: int
#     name: str
#     role: str
#     profile_image: str | None = None


# class PostRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     content: str | None = None
#     image_url: str | None = None
#     author: PostAuthor
#     likes_count: int = 0
#     comments_count: int = 0
#     liked_by_me: bool = False
#     is_mine: bool = False
#     created_at: datetime


# class CommentRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     content: str
#     author: PostAuthor
#     created_at: datetime


# class CommentCreate(BaseModel):
#     content: str = Field(min_length=1, max_length=2000)



# app/schemas/post.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PostAuthor(BaseModel):
    id: int
    name: str
    role: str
    profile_image: str | None = None


class PostRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str | None = None
    image_url: str | None = None
    author: PostAuthor
    likes_count: int = 0
    comments_count: int = 0
    liked_by_me: bool = False
    is_mine: bool = False
    is_auto: bool = False
    auto_type: str | None = None
    created_at: datetime


class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    author: PostAuthor
    created_at: datetime


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=2000)