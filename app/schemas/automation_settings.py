# app/schemas/automation_settings.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AutomationSettingsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    auto_mode_enabled: bool
    paused_at: datetime | None = None
    paused_by_id: int | None = None
    updated_at: datetime


class AutomationSettingsUpdate(BaseModel):
    auto_mode_enabled: bool