# app/api/v1/roles.py
from fastapi import APIRouter, status
from sqlalchemy import select

from app.api.deps import (
    CurrentCompany, CurrentUser, DbSession,
    _user_is_full_access, _role_name_for_user,
)
from app.core.permissions import ALL_PERMISSIONS, PERMISSION_GROUPS
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.billing import CompanySubscription
from app.models.role import RoleKind
from app.models.user import UserRole
from app.repositories.role_repository import RoleRepository
from app.schemas.role import (
    PermissionCatalog, RoleCreate, RoleRead, RoleUpdate, role_to_response,
)

router = APIRouter(prefix="/roles", tags=["roles"])


def _is_admin(user) -> bool:
    return user.role in (UserRole.super_admin, UserRole.admin, UserRole.hr_admin)


def _can_view(user) -> bool:
    return user.role in (UserRole.super_admin, UserRole.admin, UserRole.hr_admin)


@router.get("/permissions/catalog", response_model=PermissionCatalog)
async def permission_catalog(_: CurrentUser):
    return PermissionCatalog(groups=PERMISSION_GROUPS, all=ALL_PERMISSIONS)


@router.get("/me", response_model=dict)
async def my_permissions(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    """
    Current user's effective permission map.

    Admin / Super Admin / HR Admin → every key True.
    Others → their role's stored permission map (looked up by role name).
    """
    subscription = (
        await session.execute(
            select(CompanySubscription)
            .where(
                CompanySubscription.company_id == company.id,
                CompanySubscription.status.in_(["active", "trialing"]),
            )
            .order_by(CompanySubscription.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    active_services = list(subscription.selected_services or []) if subscription else ["core_hr"]
    if "core_hr" not in active_services:
        active_services.insert(0, "core_hr")
    if current_user.role == UserRole.super_admin:
        active_services = [
            "core_hr", "payroll", "hiring", "projects", "attendance", "social",
        ]

    if _user_is_full_access(current_user):
        return {
            "role": current_user.role.value,
            "role_name": "Admin",
            "full_access": True,
            "permissions": {k: True for k in ALL_PERMISSIONS},
            "active_services": active_services,
        }

    role_name = _role_name_for_user(current_user)

    repo = RoleRepository(session)
    role = await repo.get_by_name(role_name, company.id)
    perms = {p.permission_key: p.allowed for p in role.permissions} if role else {}

    return {
        "role": current_user.role.value,
        "role_name": role_name,
        "full_access": False,
        "permissions": {k: bool(perms.get(k, False)) for k in ALL_PERMISSIONS},
        "active_services": active_services,
    }


@router.get("", response_model=list[RoleRead])
async def list_roles(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _can_view(current_user):
        raise ForbiddenError("You cannot view roles")
    repo = RoleRepository(session)
    roles = await repo.list_for_company(company.id)
    return [role_to_response(r) for r in roles]


@router.post("", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
async def create_role(
    payload: RoleCreate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_admin(current_user):
        raise ForbiddenError("Only Admin can create roles")
    repo = RoleRepository(session)
    if await repo.get_by_name(payload.name.strip(), company.id):
        raise ConflictError(f"Role '{payload.name}' already exists")
    unknown = set(payload.permissions) - set(ALL_PERMISSIONS)
    if unknown:
        raise ConflictError(f"Unknown permission keys: {sorted(unknown)}")
    role = await repo.create(
        company.id,
        name=payload.name.strip(),
        description=(payload.description or "").strip() or None,
        kind=RoleKind.custom.value,
        perms=payload.permissions,
    )
    await session.commit()
    await session.refresh(role, attribute_names=["permissions"])
    return role_to_response(role)


@router.put("/{role_id}", response_model=RoleRead)
async def update_role(
    role_id: int, payload: RoleUpdate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_admin(current_user):
        raise ForbiddenError("Only Admin can edit roles")
    repo = RoleRepository(session)
    role = await repo.get(role_id, company.id)
    if not role:
        raise NotFoundError("Role not found")

    # Admin role is protected: permissions on it can NEVER be modified.
    if role.name in ("Admin", "Super Admin"):
        raise ForbiddenError("Admin and Super Admin roles are protected and cannot be modified")

    if role.kind == RoleKind.system.value:
        if payload.name and payload.name.strip() != role.name:
            raise ConflictError("System roles cannot be renamed")
    else:
        if payload.name:
            new_name = payload.name.strip()
            if new_name != role.name:
                clash = await repo.get_by_name(new_name, company.id)
                if clash and clash.id != role.id:
                    raise ConflictError(f"Role '{new_name}' already exists")
                role.name = new_name
        if payload.description is not None:
            role.description = payload.description.strip() or None

    if payload.permissions is not None:
        unknown = set(payload.permissions) - set(ALL_PERMISSIONS)
        if unknown:
            raise ConflictError(f"Unknown permission keys: {sorted(unknown)}")
        await repo.replace_permissions(role, payload.permissions)

    await session.commit()
    await session.refresh(role, attribute_names=["permissions"])
    return role_to_response(role)


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: int, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_admin(current_user):
        raise ForbiddenError("Only Admin can delete roles")
    repo = RoleRepository(session)
    role = await repo.get(role_id, company.id)
    if not role:
        raise NotFoundError("Role not found")
    if role.kind == RoleKind.system.value:
        raise ConflictError("System roles cannot be deleted")
    if role.name in ("Admin", "Super Admin"):
        raise ForbiddenError("Admin and Super Admin roles are protected")
    await session.delete(role)
    await session.commit()
    return None