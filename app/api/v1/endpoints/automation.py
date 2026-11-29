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

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅
from app.exceptions import ForbiddenError
from app.models.user import UserRole
from app.schemas.automation_settings import (
    AutomationSettingsRead,
    AutomationSettingsUpdate,
)
from app.services.automation_service import get_settings, set_auto_mode

router = APIRouter(prefix="/automation", tags=["automation"])

HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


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