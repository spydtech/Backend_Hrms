from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LineItem(BaseModel):
    label: str = Field(min_length=1, max_length=150)
    amount: float = Field(ge=0)


class BankDetails(BaseModel):
    ifsc: str = Field(min_length=1, max_length=20)
    bankName: str = Field(min_length=1, max_length=150)
    branchName: str = Field(min_length=1, max_length=150)
    nameOnAccount: str = Field(min_length=1, max_length=150)
    accountNumber: str = Field(min_length=1, max_length=30)


class CompensationUpdate(BaseModel):
    payment_method: Literal["Cash", "Bank Deposit"] | None = None
    earnings: list[dict] | None = None
    allowances: list[LineItem] | None = None
    deductions: list[LineItem] | None = None
    yearly_allowances: list[LineItem] | None = None
    bank_details: BankDetails | None = None


class CompensationRead(BaseModel):
    user_id: int
    employee_name: str | None = None
    employee_code: str | None = None
    payment_method: str
    earnings: list[dict]
    allowances: list[LineItem]
    deductions: list[LineItem]
    yearly_allowances: list[LineItem]
    bank_details: BankDetails | None = None
    modified_on: datetime | None = None
    modified_by: str | None = None

    model_config = ConfigDict(from_attributes=True)