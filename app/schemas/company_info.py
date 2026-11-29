# app/schemas/company_info.py
import re

from pydantic import BaseModel, Field, field_validator

# India PAN: 5 letters, 4 digits, 1 letter — ABCDE1234F
PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
# India TAN: 4 letters, 5 digits, 1 letter — AAAA99999A
TAN_RE = re.compile(r"^[A-Z]{4}[0-9]{5}[A-Z]$")


class CompanyInfoUpdate(BaseModel):
    """Partial update — every field is optional; only what you send is applied."""

    hrmsid: str | None = Field(default=None, min_length=1, max_length=50)
    companyName: str | None = Field(default=None, min_length=1, max_length=255)
    Tan: str | None = Field(default=None, max_length=20)
    PAN: str | None = Field(default=None, max_length=20)
    Address: str | None = None
    MainPhone: str | None = Field(default=None, max_length=30)
    Industry: str | None = Field(default=None, max_length=100)
    website: str | None = Field(default=None, max_length=255)

    @field_validator("PAN")
    @classmethod
    def _validate_pan(cls, v: str | None) -> str | None:
        if not v:
            return v
        v = v.strip().upper()
        if not PAN_RE.match(v):
            raise ValueError("PAN must be in format ABCDE1234F")
        return v

    @field_validator("Tan")
    @classmethod
    def _validate_tan(cls, v: str | None) -> str | None:
        if not v:
            return v
        v = v.strip().upper()
        if not TAN_RE.match(v):
            raise ValueError("TAN must be in format AAAA99999A")
        return v


class CompanyInfoRead(BaseModel):
    """Exact keys the frontend reads from `companyInfo[field]`."""

    hrmsid: str
    companyName: str
    Tan: str | None = None
    PAN: str | None = None
    Address: str | None = None
    MainPhone: str | None = None
    Industry: str | None = None
    website: str | None = None
    Createdon: str
    Modified: str