# app/schemas/settings.py
from typing import Optional, Dict, List
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class EmployeeTypeCreate(BaseModel):
    name: str

class EmployeeTypeRead(BaseModel):
    id: int
    name: str
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class IDCardSettingUpdate(BaseModel):
    auto_generate: Optional[bool] = None
    prefix: Optional[str] = None
    suffix: Optional[str] = None
    starting_number: Optional[int] = None
    template_id: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    text_color: Optional[str] = None
    company_name: Optional[str] = None
    blood_group: Optional[str] = None

class IDCardSettingRead(BaseModel):
    id: int
    auto_generate: bool
    prefix: str
    suffix: Optional[str]
    starting_number: int
    template_id: str
    primary_color: str
    secondary_color: str
    text_color: str
    company_name: Optional[str]
    blood_group: Optional[str]
    model_config = ConfigDict(from_attributes=True)

class WorkShiftCreate(BaseModel):
    shift_name: str
    description: Optional[str] = None
    hours_type: str = "Daily"
    full_day_in: str
    full_day_out: str
    full_day_duration: str
    half_day_in: str
    half_day_out: str
    half_day_duration: str
    is_enable_switch_settings: bool = False
    custom_settings: Optional[Dict] = None

class WorkShiftRead(WorkShiftCreate):
    id: int
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class HolidayPolicyCreate(BaseModel):
    policy_name: str
    description: Optional[str] = None
    is_active: bool = True

class HolidayPolicyRead(HolidayPolicyCreate):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# ── Work Schedule Policies ──
class WorkSchedulePolicyCreate(BaseModel):
    policy_name: str
    description: Optional[str] = None
    status: str = "Active"
    work_schedule: Dict[str, bool]

class WorkSchedulePolicyRead(WorkSchedulePolicyCreate):
    id: int
    created_at: datetime
    employee_count: int = 0  # ✅ Added to show how many employees are assigned
    model_config = ConfigDict(from_attributes=True)