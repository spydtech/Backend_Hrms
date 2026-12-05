from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AIChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=3000)
    mode: Literal["workspace", "policy"] = "policy"

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Question cannot be blank")
        return value


class AISourceRead(BaseModel):
    document_id: int
    file_name: str
    page: int
    score: float


class AIChatResponse(BaseModel):
    answer: str
    sources: list[AISourceRead] = Field(default_factory=list)


class AIDocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    file_name: str
    status: str
    chunk_count: int
    error_message: str | None = None
    created_at: datetime
