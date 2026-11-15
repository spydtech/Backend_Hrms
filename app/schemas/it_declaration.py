from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ITDeclarationCreate(BaseModel):
    user_id: int
    financial_year: str = Field(min_length=4, max_length=20)
    declaration_name: str = Field(min_length=1, max_length=150)
    amount: Decimal = Field(ge=0)
    verified: bool = False
    status: str = "pending"


class ITDeclarationRead(BaseModel):
    id: int
    user_id: int
    employee_name: str | None = None
    employee_code: str | None = None
    financial_year: str
    declaration_name: str
    section: str
    max_limit: Decimal
    amount: Decimal
    verified: bool
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ITDeclarationStats(BaseModel):
    employee_count: int
    total_count: int
    unverified_count: int
    pending_count: int


class ITReturnRequestCreate(BaseModel):
    user_id: int
    financial_year: str | None = None
    message: str | None = None


class ITReturnRequestRead(BaseModel):
    id: int
    user_id: int
    financial_year: str | None
    message: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)