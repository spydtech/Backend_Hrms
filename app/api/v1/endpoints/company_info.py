# app/api/v1/endpoints/company_info.py
from datetime import datetime

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.exceptions import ForbiddenError
from app.models.company_info import CompanyInformation
from app.models.user import User, UserRole
from app.schemas.company_info import CompanyInfoRead, CompanyInfoUpdate

router = APIRouter(prefix="/company-info", tags=["company-info"])

HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


def _is_hr(u) -> bool:
    return u.role in HR_ROLES


# Seed used only on first GET — mirrors the mock in your frontend.
DEFAULTS: dict = {
    "hrmsid": "SPYD32323",
    "company_name": "SPY D Technology",
    "tan": "HYDS75973C",
    "pan": "ABKCS8757J",
    "address": (
        "Plot no,518,Meea complex, Madhapur-Hyderabad,"
        "Hyderabad,Ts,India-500081"
    ),
    "main_phone": "99124-5759",
    "industry": "Information Technology",
    "website": "http://spydtech.com",
}


def _fmt(dt: datetime | None) -> str:
    """`Jul 24, 2024 at 03:28 PM` — the exact shape the frontend renders."""
    if not dt:
        return "—"
    return dt.strftime("%b %d, %Y at %I:%M %p")


def _serialize(
    ci: CompanyInformation,
    created_by: str | None = None,
) -> dict:
    created_on = _fmt(ci.created_at)
    if created_by:
        created_on = f"{created_on}, by {created_by}"

    return {
        "hrmsid": ci.hrmsid,
        "companyName": ci.company_name,
        "Tan": ci.tan,
        "PAN": ci.pan,
        "Address": ci.address,
        "MainPhone": ci.main_phone,
        "Industry": ci.industry,
        "website": ci.website,
        "Createdon": created_on,
        "Modified": _fmt(ci.updated_at),
    }


async def _get_or_create(
    session, current_user: CurrentUser
) -> CompanyInformation:
    result = await session.execute(select(CompanyInformation).limit(1))
    ci = result.scalar_one_or_none()
    if ci:
        return ci

    ci = CompanyInformation(**DEFAULTS, created_by_id=current_user.id)
    session.add(ci)
    await session.commit()
    await session.refresh(ci)
    return ci


@router.get("", response_model=CompanyInfoRead)
async def get_company_info(session: DbSession, current_user: CurrentUser):
    ci = await _get_or_create(session, current_user)

    created_by = None
    if ci.created_by_id:
        u = await session.get(User, ci.created_by_id)
        if u:
            created_by = u.name

    return _serialize(ci, created_by)


@router.put("", response_model=CompanyInfoRead)
async def update_company_info(
    payload: CompanyInfoUpdate,
    session: DbSession,
    current_user: CurrentUser,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR/Admin can update company information")

    ci = await _get_or_create(session, current_user)

    data = payload.model_dump(exclude_unset=True)

    # Frontend key  →  DB column
    field_map = {
        "hrmsid": "hrmsid",
        "companyName": "company_name",
        "Tan": "tan",
        "PAN": "pan",
        "Address": "address",
        "MainPhone": "main_phone",
        "Industry": "industry",
        "website": "website",
    }
    for src, dst in field_map.items():
        if src in data and data[src] is not None:
            setattr(ci, dst, data[src])

    ci.modified_by_id = current_user.id
    await session.commit()
    await session.refresh(ci)

    created_by = None
    if ci.created_by_id:
        u = await session.get(User, ci.created_by_id)
        if u:
            created_by = u.name

    return _serialize(ci, created_by)