# from typing import Annotated

# import jwt
# from fastapi import Depends
# from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.core.security import decode_access_token
# from app.db.session import get_db
# from app.exceptions import ForbiddenError, UnauthorizedError
# from app.models.user import User, UserRole
# from app.repositories.user_repository import UserRepository
# from app.services.user_service import UserService


# bearer_scheme = HTTPBearer(auto_error=False)

# DbSession = Annotated[AsyncSession, Depends(get_db)]


# def get_user_service(session: DbSession) -> UserService:
#     return UserService(UserRepository(session))


# UserServiceDep = Annotated[UserService, Depends(get_user_service)]


# async def _user_from_credentials(
#     service: UserService, credentials: HTTPAuthorizationCredentials | None
# ) -> User | None:
#     if credentials is None:
#         return None
#     try:
#         payload = decode_access_token(credentials.credentials)
#         user_id = int(payload["sub"])
#     except (jwt.PyJWTError, KeyError, ValueError):
#         return None
#     return await service.repo.get(user_id)


# async def get_current_user(
#     service: UserServiceDep,
#     credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
# ) -> User:
#     user = await _user_from_credentials(service, credentials)
#     if user is None:
#         raise UnauthorizedError("Not authenticated")
#     if not user.is_active:
#         raise UnauthorizedError("Account is disabled")
#     return user


# async def get_optional_current_user(
#     service: UserServiceDep,
#     credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
# ) -> User | None:
#     return await _user_from_credentials(service, credentials)


# CurrentUser = Annotated[User, Depends(get_current_user)]
# OptionalUser = Annotated[User | None, Depends(get_optional_current_user)]


# def require_roles(*roles: UserRole):
#     async def _checker(user: CurrentUser) -> User:
#         if user.role not in roles:
#             raise ForbiddenError("Insufficient permissions")
#         return user

#     return _checker


# def require_super_admin(user: CurrentUser) -> User:
#     if user.role != UserRole.super_admin:
#         raise ForbiddenError("Super admin access required")
#     return user


# CurrentSuperAdmin = Annotated[User, Depends(require_super_admin)]


# # app/api/deps.py
# from typing import Annotated

# import jwt
# from fastapi import Depends, Header, HTTPException, status
# from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.core.security import decode_access_token
# from app.db.session import get_db
# from app.exceptions import ForbiddenError, UnauthorizedError
# from app.models.user import User, UserRole
# from app.models.company import Company
# from app.repositories.user_repository import UserRepository
# from app.services.user_service import UserService
# from app.services.platform_service import PlatformService
# from app.models.role import Role, RolePermission
# from app.core.permissions import ALL_PERMISSIONS, FULL_ACCESS_ROLES


# bearer_scheme = HTTPBearer(auto_error=False)

# DbSession = Annotated[AsyncSession, Depends(get_db)]


# def get_user_service(session: DbSession) -> UserService:
#     return UserService(UserRepository(session))


# UserServiceDep = Annotated[UserService, Depends(get_user_service)]


# async def _user_from_credentials(
#     service: UserService, credentials: HTTPAuthorizationCredentials | None
# ) -> User | None:
#     if credentials is None:
#         return None
#     try:
#         payload = decode_access_token(credentials.credentials)
#         user_id = int(payload["sub"])
#     except (jwt.PyJWTError, KeyError, ValueError):
#         return None
#     return await service.repo.get(user_id)


# async def get_current_user(
#     service: UserServiceDep,
#     credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
# ) -> User:
#     user = await _user_from_credentials(service, credentials)
#     if user is None:
#         raise UnauthorizedError("Not authenticated")
#     if not user.is_active:
#         raise UnauthorizedError("Account is disabled")
#     return user


# async def get_optional_current_user(
#     service: UserServiceDep,
#     credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
# ) -> User | None:
#     return await _user_from_credentials(service, credentials)


# CurrentUser = Annotated[User, Depends(get_current_user)]
# OptionalUser = Annotated[User | None, Depends(get_optional_current_user)]


# def require_roles(*roles: UserRole):
#     async def _checker(user: CurrentUser) -> User:
#         if user.role not in roles:
#             raise ForbiddenError("Insufficient permissions")
#         return user
#     return _checker


# async def require_super_admin(user: CurrentUser) -> User:
#     if user.role != UserRole.super_admin:
#         raise ForbiddenError("Super admin access required")
#     return user


# SuperAdmin = Annotated[User, Depends(require_super_admin)]


# async def get_current_company(
#     user: CurrentUser,
#     session: DbSession,
#     x_company_id: Annotated[int | None, Header(alias="X-Company-Id")] = None,
# ) -> Company:
#     if user.role == UserRole.super_admin:
#         if x_company_id is None:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="X-Company-Id header required for super admin",
#             )
#         company_id = x_company_id
#     else:
#         if user.company_id is None:
#             raise ForbiddenError("User has no company assigned")
#         company_id = user.company_id

#     company = await session.get(Company, company_id)
#     if not company or not company.is_active:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Company not found or inactive",
#         )
#     return company


# CurrentCompany = Annotated[Company, Depends(get_current_company)]


# async def get_platform_service(session: DbSession) -> PlatformService:
#     return PlatformService(session)


# PlatformServiceDep = Annotated[PlatformService, Depends(get_platform_service)]


# # ─────────────────────────────────────────────────────────────
# # Role-name helpers + permission checker
# # ─────────────────────────────────────────────────────────────

# def _user_is_full_access(user: User) -> bool:
#     """
#     Admin / Super Admin / HR Admin (and hr / hr_manager aliases) bypass
#     all per-key permission checks.
#     """
#     if user is None or user.role is None:
#         return False
#     role_value = user.role.value if hasattr(user.role, "value") else str(user.role)
#     return role_value.lower() in FULL_ACCESS_ROLES


# def _role_name_for_user(user: User) -> str:
#     """
#     Map DB enum role -> seeded role name in the roles table.
#     NOTE: hr_admin maps to 'HR Admin' (a real seeded role, full perms).
#     """
#     return {
#         UserRole.super_admin: "Super Admin",
#         UserRole.admin:       "Admin",
#         UserRole.hr_admin:    "HR Admin",     # ✅ fixed: was "HR Manager"
#         UserRole.manager:     "Manager",
#         UserRole.employee:    "Employee",
#     }.get(user.role, "Employee")


# def require_permission(permission_key: str):
#     """
#     FastAPI dependency — enforces a specific permission for the current user's role.
#     Full-access roles (admin / super_admin / hr_admin) bypass the check.
#     """
#     async def _checker(
#         session: DbSession,
#         current_user: CurrentUser,
#         company: CurrentCompany,
#     ):
#         if _user_is_full_access(current_user):
#             return

#         row = (
#             await session.execute(
#                 select(RolePermission.id)
#                 .join(Role, Role.id == RolePermission.role_id)
#                 .where(
#                     Role.company_id == company.id,
#                     Role.name == _role_name_for_user(current_user),
#                     RolePermission.permission_key == permission_key,
#                     RolePermission.allowed.is_(True),
#                 )
#             )
#         ).first()
#         if not row:
#             raise ForbiddenError(f"Missing permission: {permission_key}")

#     return _checker





# app/api/deps.py
import json
from typing import Annotated

import jwt
from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db.session import get_db
from app.exceptions import ForbiddenError, UnauthorizedError
from app.models.user import User, UserRole
from app.models.company import Company
from app.models.role import Role, RolePermission
from app.models.billing import CompanySubscription  # ✅ Added import
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService
from app.services.platform_service import PlatformService
from app.services.tenant_access import (
    SUSPENDED_MESSAGE,
    is_payment_admin,
    path_allowed_while_suspended,
)
from app.core.permissions import ALL_PERMISSIONS, FULL_ACCESS_ROLES


bearer_scheme = HTTPBearer(auto_error=False)

DbSession = Annotated[AsyncSession, Depends(get_db)]


def get_user_service(session: DbSession) -> UserService:
    return UserService(UserRepository(session))


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


async def _user_from_credentials(
    service: UserService, credentials: HTTPAuthorizationCredentials | None
) -> User | None:
    if credentials is None:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError, TypeError):
        return None
    return await service.repo.get(user_id)


async def get_current_user(
    request: Request,
    service: UserServiceDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    user = await _user_from_credentials(service, credentials)
    if user is None:
        raise UnauthorizedError("Not authenticated")
    if not user.is_active:
        raise UnauthorizedError("Account is disabled")
    if user.role != UserRole.super_admin and user.company_id:
        company = await service.repo.session.get(Company, user.company_id)
        if company is not None and not company.is_active:
            if not is_payment_admin(user.role):
                raise ForbiddenError(SUSPENDED_MESSAGE)
            if not path_allowed_while_suspended(request.url.path):
                raise ForbiddenError(
                    "Company is suspended for pending payment. Only payment access is allowed."
                )
    return user


async def get_optional_current_user(
    service: UserServiceDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User | None:
    return await _user_from_credentials(service, credentials)


CurrentUser = Annotated[User, Depends(get_current_user)]
OptionalUser = Annotated[User | None, Depends(get_optional_current_user)]


def require_roles(*roles: UserRole):
    async def _checker(user: CurrentUser) -> User:
        if user.role not in roles:
            raise ForbiddenError("Insufficient permissions")
        return user
    return _checker


async def require_super_admin(user: CurrentUser) -> User:
    if user.role != UserRole.super_admin:
        raise ForbiddenError("Super admin access required")
    return user


SuperAdmin = Annotated[User, Depends(require_super_admin)]


async def get_current_company(
    user: CurrentUser,
    session: DbSession,
    x_company_id: Annotated[int | None, Header(alias="X-Company-Id")] = None,
) -> Company:
    if user.role == UserRole.super_admin:
        if x_company_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="X-Company-Id header required for super admin",
            )
        company_id = x_company_id
    else:
        if user.company_id is None:
            raise ForbiddenError("User has no company assigned")
        company_id = user.company_id

    company = await session.get(Company, company_id)
    if not company or not company.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found or inactive",
        )
    return company


CurrentCompany = Annotated[Company, Depends(get_current_company)]


async def get_billing_company(
    user: CurrentUser,
    session: DbSession,
    x_company_id: Annotated[int | None, Header(alias="X-Company-Id")] = None,
) -> Company:
    """Resolve the tenant for billing recovery even while its access is suspended."""
    if user.role == UserRole.super_admin:
        if x_company_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="X-Company-Id header required for super admin",
            )
        company_id = x_company_id
    else:
        if user.company_id is None:
            raise ForbiddenError("User has no company assigned")
        company_id = user.company_id

    company = await session.get(Company, company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )
    return company


BillingCompany = Annotated[Company, Depends(get_billing_company)]


async def get_platform_service(session: DbSession) -> PlatformService:
    return PlatformService(session)


PlatformServiceDep = Annotated[PlatformService, Depends(get_platform_service)]


# ─────────────────────────────────────────────────────────────
# Role-name helpers + permission checker
# ─────────────────────────────────────────────────────────────

def _user_is_full_access(user: User) -> bool:
    if user is None or user.role is None:
        return False
    role_value = user.role.value if hasattr(user.role, "value") else str(user.role)
    return role_value.lower() in FULL_ACCESS_ROLES


def _role_name_for_user(user: User) -> str:
    return {
        UserRole.super_admin: "Super Admin",
        UserRole.admin:       "Admin",
        UserRole.hr_admin:    "HR Admin",
        UserRole.manager:     "Manager",
        UserRole.employee:    "Employee",
    }.get(user.role, "Employee")


def require_permission(permission_key: str):
    async def _checker(
        session: DbSession,
        current_user: CurrentUser,
        company: CurrentCompany,
    ):
        if _user_is_full_access(current_user):
            return

        row = (
            await session.execute(
                select(RolePermission.id)
                .join(Role, Role.id == RolePermission.role_id)
                .where(
                    Role.company_id == company.id,
                    Role.name == _role_name_for_user(current_user),
                    RolePermission.permission_key == permission_key,
                    RolePermission.allowed.is_(True),
                )
            )
        ).first()
        if not row:
            raise ForbiddenError(f"Missing permission: {permission_key}")

    return _checker


# ─────────────────────────────────────────────────────────────
# ✅ NEW: Service Subscription Checker
# ─────────────────────────────────────────────────────────────

async def company_has_active_service(
    session: AsyncSession, company_id: int, service_code: str
) -> bool:
    result = await session.execute(
        select(CompanySubscription)
        .where(
            CompanySubscription.company_id == company_id,
            CompanySubscription.status.in_(["active", "trialing"]),
        )
        .order_by(CompanySubscription.id.desc())
        .limit(1)
    )
    subscription = result.scalar_one_or_none()
    if not subscription:
        return False
    services = subscription.selected_services or []
    if isinstance(services, str):
        try:
            services = json.loads(services)
        except json.JSONDecodeError:
            services = [item.strip() for item in services.split(",")]
    return isinstance(services, list) and service_code in services


def require_service(service_code: str):
    """
    FastAPI dependency — enforces that the current company has an active 
    subscription that includes the specified service (e.g., 'payroll', 'hiring').
    """
    async def _checker(
        session: DbSession,
        current_user: CurrentUser,
        company: CurrentCompany,
    ):
        # Super admins bypass service checks
        if current_user.role == UserRole.super_admin:
            return

        if not await company_has_active_service(session, company.id, service_code):
            raise ForbiddenError(
                f"Your company has not subscribed to the '{service_code}' service. "
                "Please upgrade your plan."
            )

    return _checker