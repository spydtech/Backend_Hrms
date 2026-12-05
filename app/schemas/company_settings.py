# app/schemas/company_settings.py
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class LocationCreate(BaseModel):
    location_name: str
    city: str
    state: str
    latitude: float
    longitude: float

class LocationRead(LocationCreate):
    id: int
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class LogoUpdate(BaseModel):
    logo_url: str