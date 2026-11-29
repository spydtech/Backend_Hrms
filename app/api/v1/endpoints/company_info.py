# # app/api/v1/endpoints/company_info.py
# from datetime import datetime

# from fastapi import APIRouter
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError
# from app.models.company_info import CompanyInformation
# from app.models.user import User, UserRole
# from app.schemas.company_info import CompanyInfoRead, CompanyInfoUpdate

# router = APIRouter(prefix="/company-info", tags=["company-info"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# # Seed used only on first GET — mirrors the mock in your frontend.
# DEFAULTS: dict = {
#     "hrmsid": "SPYD32323",
#     "company_name": "SPY D Technology",
#     "tan": "HYDS75973C",
#     "pan": "ABKCS8757J",
#     "address": (
#         "Plot no,518,Meea complex, Madhapur-Hyderabad,"
#         "Hyderabad,Ts,India-500081"
#     ),
#     "main_phone": "99124-5759",
#     "industry": "Information Technology",
#     "website": "http://spydtech.com",
# }


# def _fmt(dt: datetime | None) -> str:
#     """`Jul 24, 2024 at 03:28 PM` — the exact shape the frontend renders."""
#     if not dt:
#         return "—"
#     return dt.strftime("%b %d, %Y at %I:%M %p")


# def _serialize(
#     ci: CompanyInformation,
#     created_by: str | None = None,
# ) -> dict:
#     created_on = _fmt(ci.created_at)
#     if created_by:
#         created_on = f"{created_on}, by {created_by}"

#     return {
#         "hrmsid": ci.hrmsid,
#         "companyName": ci.company_name,
#         "Tan": ci.tan,
#         "PAN": ci.pan,
#         "Address": ci.address,
#         "MainPhone": ci.main_phone,
#         "Industry": ci.industry,
#         "website": ci.website,
#         "Createdon": created_on,
#         "Modified": _fmt(ci.updated_at),
#     }


# async def _get_or_create(
#     session, current_user: CurrentUser
# ) -> CompanyInformation:
#     result = await session.execute(select(CompanyInformation).limit(1))
#     ci = result.scalar_one_or_none()
#     if ci:
#         return ci

#     ci = CompanyInformation(**DEFAULTS, created_by_id=current_user.id)
#     session.add(ci)
#     await session.commit()
#     await session.refresh(ci)
#     return ci


# @router.get("", response_model=CompanyInfoRead)
# async def get_company_info(session: DbSession, current_user: CurrentUser):
#     ci = await _get_or_create(session, current_user)

#     created_by = None
#     if ci.created_by_id:
#         u = await session.get(User, ci.created_by_id)
#         if u:
#             created_by = u.name

#     return _serialize(ci, created_by)


# @router.put("", response_model=CompanyInfoRead)
# async def update_company_info(
#     payload: CompanyInfoUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR/Admin can update company information")

#     ci = await _get_or_create(session, current_user)

#     data = payload.model_dump(exclude_unset=True)

#     # Frontend key  →  DB column
#     field_map = {
#         "hrmsid": "hrmsid",
#         "companyName": "company_name",
#         "Tan": "tan",
#         "PAN": "pan",
#         "Address": "address",
#         "MainPhone": "main_phone",
#         "Industry": "industry",
#         "website": "website",
#     }
#     for src, dst in field_map.items():
#         if src in data and data[src] is not None:
#             setattr(ci, dst, data[src])

#     ci.modified_by_id = current_user.id
#     await session.commit()
#     await session.refresh(ci)

#     created_by = None
#     if ci.created_by_id:
#         u = await session.get(User, ci.created_by_id)
#         if u:
#             created_by = u.name

#     return _serialize(ci, created_by)


# app/api/v1/endpoints/company_info.py
from fastapi import APIRouter
from pydantic import BaseModel

from app.api.deps import CurrentUser, CurrentCompany, DbSession
from app.exceptions import ForbiddenError
from app.models.user import UserRole

router = APIRouter(prefix="/company-info", tags=["company-info"])

HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


class CompanyInfoUpdate(BaseModel):
    """Accepts the PascalCase field names the frontend sends."""
    hrmsid: str | None = None          # readonly — ignored on save
    companyName: str | None = None
    Tan: str | None = None
    PAN: str | None = None
    Address: str | None = None
    MainPhone: str | None = None
    Industry: str | None = None
    website: str | None = None
    # Allow updating billing fields too
    billing_email: str | None = None
    legal_name: str | None = None
    domain: str | None = None


def _serialize_company(company) -> dict:
    """
    Return the company in the exact shape the frontend expects.
    Mixes snake_case (internal) with PascalCase (frontend legacy) so
    either naming convention works.
    """
    return {
        "id": company.id,
        "hrmsid": f"HRMS{company.id:05d}",       # derived from id
        "companyName": company.name,
        "name": company.name,
        "slug": company.slug,
        "domain": company.domain,
        "legal_name": company.legal_name,
        "Tan": company.tan or "",
        "PAN": company.pan or "",
        "Address": company.address or "",
        "MainPhone": company.billing_phone or "",
        "Industry": company.industry or "",
        "website": company.website or "",
        "billing_email": company.billing_email,
        "billing_phone": company.billing_phone,
        "timezone": company.timezone,
        "currency": company.currency,
        "is_active": company.is_active,
        "Createdon": (
            company.created_at.isoformat() if company.created_at else None
        ),
        "Modified": (
            company.updated_at.isoformat() if company.updated_at else None
        ),
    }


@router.get("")
async def get_company_info(
    current_user: CurrentUser,
    company: CurrentCompany,
):
    """Fetch the registered company details for the current user's company."""
    if current_user.role not in HR_ROLES:
        raise ForbiddenError("Only HR/Admin can view company information")
    return _serialize_company(company)


@router.put("")
async def update_company_info(
    payload: CompanyInfoUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    """Update the company's details. Field names are mapped from the
    frontend's PascalCase to the database's snake_case."""
    if current_user.role not in HR_ROLES:
        raise ForbiddenError("Only HR/Admin can update company information")

    # ✅ Explicit mapping — do NOT set hrmsid (it's derived from id)
    field_map = {
        "companyName": "name",
        "Tan": "tan",
        "PAN": "pan",
        "Address": "address",
        "MainPhone": "billing_phone",
        "Industry": "industry",
        "website": "website",
        "billing_email": "billing_email",
        "legal_name": "legal_name",
        "domain": "domain",
    }

    data = payload.model_dump(exclude_unset=True)
    for frontend_key, db_key in field_map.items():
        if frontend_key in data and data[frontend_key] is not None:
            setattr(company, db_key, data[frontend_key])

    await session.commit()
    await session.refresh(company)
    return _serialize_company(company)