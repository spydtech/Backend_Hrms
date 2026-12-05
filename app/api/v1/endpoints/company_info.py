# app/api/v1/endpoints/company_info.py
from fastapi import APIRouter
from pydantic import BaseModel

from app.api.deps import CurrentUser, CurrentCompany, DbSession
from app.exceptions import ForbiddenError
from app.models.user import UserRole

router = APIRouter(prefix="/company-info", tags=["company-info"])

HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


class CompanyInfoUpdate(BaseModel):
    hrmsid: str | None = None
    companyName: str | None = None
    Tan: str | None = None
    PAN: str | None = None
    Address: str | None = None
    MainPhone: str | None = None
    Industry: str | None = None
    website: str | None = None
    billing_email: str | None = None
    legal_name: str | None = None
    domain: str | None = None


def _serialize_company(company) -> dict:
    return {
        "id": company.id,
        "hrmsid": f"HRMS{company.id:05d}",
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
        "logo_url": company.logo_url,
        "Createdon": company.created_at.isoformat() if company.created_at else None,
        "Modified": company.updated_at.isoformat() if company.updated_at else None,
    }


@router.get("")
async def get_company_info(
    current_user: CurrentUser,
    company: CurrentCompany,
):
    """
    Any authenticated user of the company can READ company info.
    (Previously restricted to HR/Admin — employees now need read access.)
    """
    return _serialize_company(company)


@router.put("")
async def update_company_info(
    payload: CompanyInfoUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    # WRITE is still HR/Admin only — unchanged.
    if current_user.role not in HR_ROLES:
        raise ForbiddenError("Only HR/Admin can update company information")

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