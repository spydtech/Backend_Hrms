from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from sqlalchemy import func, select

from app.api.deps import DbSession, SuperAdmin
from app.models.website_enquiry import WebsiteEnquiry

router = APIRouter(tags=["website enquiries"])


class EnquiryCreate(BaseModel):
    kind: Literal["customer", "investor"]
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=254)
    company: str | None = Field(default=None, max_length=150)
    message: str = Field(min_length=1, max_length=2000)

    @field_validator("name", "message", "company", mode="before")
    @classmethod
    def trim_fields(cls, value):
        return value.strip() if isinstance(value, str) else value


class EnquiryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kind: str
    name: str
    email: str
    company: str | None
    message: str
    created_at: datetime


@router.post("/website/enquiries", status_code=status.HTTP_201_CREATED)
async def create_enquiry(payload: EnquiryCreate, session: DbSession):
    enquiry = WebsiteEnquiry(**payload.model_dump())
    session.add(enquiry)
    await session.commit()
    return {"message": "Enquiry submitted."}


@router.get("/platform/enquiries")
async def list_enquiries(
    _: SuperAdmin,
    session: DbSession,
    kind: Literal["customer", "investor"] | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    where = [WebsiteEnquiry.kind == kind] if kind else []
    total = await session.scalar(select(func.count()).select_from(WebsiteEnquiry).where(*where))
    rows = (await session.execute(
        select(WebsiteEnquiry).where(*where)
        .order_by(WebsiteEnquiry.created_at.desc(), WebsiteEnquiry.id.desc())
        .offset((page - 1) * size).limit(size)
    )).scalars().all()
    return {"data": [EnquiryRead.model_validate(row) for row in rows], "total": total, "page": page, "size": size}
