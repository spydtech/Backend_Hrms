# app/schemas/role.py
from typing import Dict, Optional
from pydantic import BaseModel, Field


class RoleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    description: Optional[str] = None
    permissions: Dict[str, bool] = Field(default_factory=dict)


class RoleUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=80)
    description: Optional[str] = None
    permissions: Optional[Dict[str, bool]] = None


class RoleRead(BaseModel):
    id: int
    name: str
    description: Optional[str]
    kind: str
    is_active: bool
    permissions: Dict[str, bool]
    class Config: from_attributes = True


class PermissionCatalog(BaseModel):
    groups: Dict[str, list[str]]
    all: list[str]


def role_to_response(role) -> RoleRead:
    return RoleRead(
        id=role.id, name=role.name, description=role.description,
        kind=role.kind, is_active=role.is_active,
        permissions={p.permission_key: p.allowed for p in role.permissions},
    )