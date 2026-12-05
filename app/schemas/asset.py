# app/schemas/asset.py
from __future__ import annotations
from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field

# The frontend sends ISO dates from HTML date inputs, but we need to map them carefully
class AssetBase(BaseModel):
    name: str
    employee_name: str
    employee_id_str: str
    employee_email: str
    categories: List[str]
    items: List[str]
    purchase_date: date
    warranty_months: int = 12
    status: str = "Active"

class AssetCreate(AssetBase):
    pass

class AssetUpdate(AssetBase):
    pass

class AssetOut(BaseModel):
    id: int
    asset_tag: str
    name: str
    employee_name: str
    employee_id_str: str
    employee_email: str
    categories: List[str]
    items: List[str]
    
    # We'll format these as strings in the router to match the UI exactly
    purchase_date_str: str
    end_date_str: str
    warranty_str: str
    status: str

    model_config = ConfigDict(from_attributes=True)