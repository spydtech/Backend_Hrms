import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ThemePreferenceUpdate(BaseModel):
    theme: str = Field(min_length=1, max_length=30)
    mode: Literal["light", "dark"]
    custom_colors: list[str] = Field(min_length=1, max_length=3)

    @field_validator("theme")
    @classmethod
    def validate_theme(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9_-]+", value):
            raise ValueError("Theme key contains unsupported characters")
        return value

    @field_validator("custom_colors")
    @classmethod
    def validate_colors(cls, values: list[str]) -> list[str]:
        if any(not re.fullmatch(r"#[0-9a-fA-F]{6}", color) for color in values):
            raise ValueError("Custom colors must be six-digit hex values")
        return values
