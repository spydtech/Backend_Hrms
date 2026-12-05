# # app/schemas/org.py
# from __future__ import annotations

# from datetime import date
# from typing import Optional

# from pydantic import BaseModel, ConfigDict, Field


# class DepartmentCreate(BaseModel):
#     name: str = Field(..., min_length=1, max_length=150)
#     code: str = Field(..., min_length=1, max_length=20)
#     head_user_id: Optional[int] = None


# class DepartmentUpdate(BaseModel):
#     name: Optional[str] = None
#     code: Optional[str] = None
#     head_user_id: Optional[int] = None
#     is_active: Optional[bool] = None


# class DepartmentRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id: int
#     name: str
#     code: str
#     head_user_id: Optional[int] = None
#     head_name: Optional[str] = None
#     headcount: int = 0
#     is_active: bool


# class DesignationCreate(BaseModel):
#     title: str
#     level: str = "Mid Level"


# class DesignationRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id: int
#     title: str
#     level: str
#     is_active: bool


# class BranchCreate(BaseModel):
#     name: str
#     address: str


# class BranchRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#     id: int
#     name: str
#     address: str
#     is_active: bool


# class TeamOrgCreate(BaseModel):
#     department_id: int
#     team_name: str
#     description: Optional[str] = None
#     lead_id: Optional[int] = None


# class EmployeeOrgUpdate(BaseModel):
#     department_id: Optional[int] = None
#     team_id: Optional[int] = None
#     designation_id: Optional[int] = None
#     branch_id: Optional[int] = None
#     manager_id: Optional[int] = None
#     employment_type: Optional[str] = None
#     date_of_joining: Optional[date] = None


# class OrgNode(BaseModel):
#     id: int
#     user_id: int
#     name: str
#     email: Optional[str] = None
#     employee_id: Optional[str] = None
#     profile_image: Optional[str] = None
#     designation: Optional[str] = None
#     designation_level: Optional[str] = None
#     department: Optional[str] = None
#     team: Optional[str] = None
#     branch: Optional[str] = None
#     manager_id: Optional[int] = None
#     employment_type: Optional[str] = None
#     children: list["OrgNode"] = []


# OrgNode.model_rebuild()



# app/schemas/org.py
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class _ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ── Departments ────────────────────────────────────────────
class DepartmentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    code: str = Field(..., min_length=1, max_length=30)
    head_user_id: Optional[int] = None


class DepartmentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=150)
    code: Optional[str] = Field(None, min_length=1, max_length=30)
    head_user_id: Optional[int] = None
    is_active: Optional[bool] = None


class DepartmentRead(_ORMBase):
    id: int
    name: str
    code: str
    head_user_id: Optional[int] = None
    head_name: Optional[str] = None
    headcount: int = 0
    is_active: bool = True


# ── Teams ──────────────────────────────────────────────────
class TeamOrgCreate(BaseModel):
    department_id: int
    team_name: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = None
    lead_id: Optional[int] = None


# ── Designations ───────────────────────────────────────────
class DesignationCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    level: Optional[str] = None          # ✅ model is String(40), not int


class DesignationRead(_ORMBase):
    id: int
    title: str
    level: Optional[str] = None          # ✅ model is String(40), not int
    is_active: bool = True


# ── Branches ───────────────────────────────────────────────
class BranchCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    address: str = Field(..., min_length=1)


class BranchRead(_ORMBase):
    id: int
    name: str
    address: str
    is_active: bool = True


# ── Employee org assignment ───────────────────────────────
class EmployeeOrgUpdate(BaseModel):
    department_id: Optional[int] = None
    team_id: Optional[int] = None
    designation_id: Optional[int] = None
    branch_id: Optional[int] = None
    manager_id: Optional[int] = None
    employment_type: Optional[str] = None
    date_of_joining: Optional[date] = None


# ── Org tree node ──────────────────────────────────────────
class OrgNode(BaseModel):
    id: int
    user_id: int
    name: str = ""
    email: Optional[str] = None
    employee_id: Optional[str] = None
    profile_image: Optional[str] = None
    designation: Optional[str] = None
    designation_level: Optional[str] = None     # ✅ model is String(40), not int
    department: Optional[str] = None
    team: Optional[str] = None
    branch: Optional[str] = None
    manager_id: Optional[int] = None
    employment_type: Optional[str] = None
    department_id: Optional[int] = None
    team_id: Optional[int] = None
    designation_id: Optional[int] = None
    branch_id: Optional[int] = None
    children: list["OrgNode"] = Field(default_factory=list)


OrgNode.model_rebuild()