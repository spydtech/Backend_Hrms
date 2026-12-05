from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PerformanceReviewCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    employee_user_id: int = Field(gt=0)
    period_start: date
    period_end: date
    rating: float = Field(ge=1, le=5)
    strengths: str = Field(min_length=1, max_length=5000)
    improvements: str = Field(min_length=1, max_length=5000)
    goals: str = Field(min_length=1, max_length=5000)
    status: Literal["draft", "published"] = "draft"

    @model_validator(mode="after")
    def validate_period(self):
        if self.period_end < self.period_start:
            raise ValueError("period_end must be on or after period_start")
        return self

    @field_validator("strengths", "improvements", "goals")
    @classmethod
    def reject_blank_feedback(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Feedback cannot be blank")
        return cleaned


class PerformanceReviewUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    period_start: date | None = None
    period_end: date | None = None
    rating: float | None = Field(default=None, ge=1, le=5)
    strengths: str | None = Field(default=None, min_length=1, max_length=5000)
    improvements: str | None = Field(default=None, min_length=1, max_length=5000)
    goals: str | None = Field(default=None, min_length=1, max_length=5000)
    status: Literal["draft", "published"] | None = None

    @field_validator("strengths", "improvements", "goals")
    @classmethod
    def reject_blank_feedback(cls, value: str | None) -> str | None:
        if value is None:
            return value
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Feedback cannot be blank")
        return cleaned
