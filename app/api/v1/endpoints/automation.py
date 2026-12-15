# # app/api/v1/endpoints/automation.py
# from fastapi import APIRouter

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError
# from app.models.user import UserRole
# from app.schemas.automation_settings import (
#     AutomationSettingsRead,
#     AutomationSettingsUpdate,
# )
# from app.services.automation_service import get_settings, set_auto_mode

# router = APIRouter(prefix="/automation", tags=["automation"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# @router.get("/settings", response_model=AutomationSettingsRead)
# async def read_settings(session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     return await get_settings(session)


# @router.patch("/settings", response_model=AutomationSettingsRead)
# async def update_settings(
#     payload: AutomationSettingsUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("HR only")
#     return await set_auto_mode(
#         session, payload.auto_mode_enabled, current_user.id
#     )



# app/api/v1/endpoints/automation.py
from fastapi import APIRouter
from pydantic import BaseModel

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅
from app.exceptions import ForbiddenError
from app.models.user import UserRole
from app.schemas.automation_settings import (
    AutomationSettingsRead,
    AutomationSettingsUpdate,
)
from app.services.automation_service import get_settings, set_auto_mode

router = APIRouter(prefix="/automation", tags=["automation"])

HR_ROLES = (UserRole.super_admin, UserRole.company_admin, UserRole.hr_admin, UserRole.admin)


def _is_hr(u) -> bool:
    return u.role in HR_ROLES


@router.get("/settings", response_model=AutomationSettingsRead)
async def read_settings(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    return await get_settings(session, company.id)


@router.patch("/settings", response_model=AutomationSettingsRead)
async def update_settings(
    payload: AutomationSettingsUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    if not _is_hr(current_user):
        raise ForbiddenError("HR only")
    return await set_auto_mode(
        session, payload.auto_mode_enabled, current_user.id, company.id
    )


class N8nOnboardingUpdate(BaseModel):
    enabled: bool


def _require_n8n_admin(user):
    if user.role not in (UserRole.super_admin, UserRole.company_admin, UserRole.admin, UserRole.hr_admin):
        raise ForbiddenError("Company administrator access required")


@router.get("/n8n/onboarding")
async def n8n_onboarding_settings(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    from app.models.n8n_automation import N8nCompanySettings
    from app.services.n8n_automation import configured

    _require_n8n_admin(current_user)
    tenant = await session.get(N8nCompanySettings, company.id)
    return {"enabled": bool(tenant and tenant.onboarding_enabled), "configured": configured()}


@router.put("/n8n/onboarding")
async def set_n8n_onboarding(payload: N8nOnboardingUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    from app.exceptions import BadRequestError
    from app.models.n8n_automation import N8nCompanySettings
    from app.services.n8n_automation import configured

    _require_n8n_admin(current_user)
    if payload.enabled and not configured():
        raise BadRequestError("n8n onboarding is not configured by the platform administrator")
    tenant = await session.get(N8nCompanySettings, company.id)
    if tenant is None:
        tenant = N8nCompanySettings(company_id=company.id)
        session.add(tenant)
    tenant.onboarding_enabled = payload.enabled
    await session.commit()
    return {"enabled": tenant.onboarding_enabled, "configured": configured()}