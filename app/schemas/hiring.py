# app/schemas/hiring.py
import json
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Stage = Literal["applied", "screening", "interview", "offer", "hired", "rejected"]
JobStatusT = Literal["draft", "open", "paused", "closed"]
InterviewStatusT = Literal["scheduled", "completed", "no_show", "cancelled"]
OfferStatusT = Literal["draft", "sent", "accepted", "declined", "expired"]


# ---------- Job ----------
class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    department: str | None = None
    location: str | None = None
    employment_type: Literal["Full-time", "Part-time", "Contract", "Intern"] = "Full-time"
    openings: int = Field(1, ge=1)
    salary_min: Decimal | None = None
    salary_max: Decimal | None = None
    description: str | None = None
    requirements: str | None = None
    status: JobStatusT = "open"


class JobUpdate(BaseModel):
    title: str | None = None
    department: str | None = None
    location: str | None = None
    employment_type: str | None = None
    openings: int | None = None
    salary_min: Decimal | None = None
    salary_max: Decimal | None = None
    description: str | None = None
    requirements: str | None = None
    status: JobStatusT | None = None


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    slug: str
    title: str
    department: str | None
    location: str | None
    employment_type: str
    openings: int
    salary_min: Decimal | None
    salary_max: Decimal | None
    description: str | None
    requirements: str | None
    status: str
    application_count: int = 0
    created_at: datetime


class JobPublicRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    slug: str
    title: str
    department: str | None
    location: str | None
    employment_type: str
    openings: int
    salary_min: Decimal | None
    salary_max: Decimal | None
    description: str | None
    requirements: str | None
    created_at: datetime


# ---------- Candidate ----------
class CandidateCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    phone: str | None = None
    portfolio_url: str | None = None
    linkedin_url: str | None = None
    current_ctc: Decimal | None = None
    expected_ctc: Decimal | None = None
    notice_period_days: int | None = None
    source: str | None = None


class CandidateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    phone: str | None
    resume_url: str | None
    portfolio_url: str | None
    linkedin_url: str | None
    current_ctc: Decimal | None
    expected_ctc: Decimal | None
    notice_period_days: int | None
    source: str | None
    created_at: datetime


# ---------- Application ----------
class ApplicationRead(BaseModel):
    id: int
    job_id: int
    job_title: str
    job_no: str | None = None
    candidate: CandidateRead
    stage: str
    status_token: str
    recruiter_id: int | None
    recruiter_name: str | None
    rejected_reason: str | None
    applied_at: datetime
    interview_count: int = 0
    offer_status: str | None = None


class ApplicationStageUpdate(BaseModel):
    stage: Stage
    rejected_reason: str | None = None
    recruiter_id: int | None = None


class ApplicationCreateInternal(BaseModel):
    """HR creating an application manually."""
    job_id: int
    candidate: CandidateCreate
    recruiter_id: int | None = None


# ---------- Interview ----------
class InterviewCreate(BaseModel):
    round_name: str = Field(min_length=1, max_length=60)
    interviewer_id: int | None = None
    scheduled_at: datetime
    duration_minutes: int = 45
    mode: Literal["video", "phone", "in-person"] = "video"
    meeting_link: str | None = None
    notes: str | None = None


class InterviewFeedback(BaseModel):
    score: int = Field(ge=1, le=5)
    feedback: str = Field(min_length=1)
    status: InterviewStatusT = "completed"


class InterviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    round_no: int
    round_name: str
    interviewer_id: int | None
    interviewer_name: str | None = None
    scheduled_at: datetime
    duration_minutes: int
    mode: str
    meeting_link: str | None
    notes: str | None
    score: int | None
    feedback: str | None
    status: str
    created_at: datetime


# ---------- Offer ----------
class OfferCreate(BaseModel):
    ctc: Decimal = Field(gt=0)
    joining_bonus: Decimal | None = None
    designation: str | None = None
    reporting_to_id: int | None = None
    start_date: date | None = None
    valid_until: date | None = None
    notes: str | None = None


class OfferRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    ctc: Decimal
    joining_bonus: Decimal | None
    designation: str | None
    reporting_to_id: int | None
    start_date: date | None
    valid_until: date | None
    offer_letter_url: str | None
    status: str
    sent_at: datetime | None
    responded_at: datetime | None
    notes: str | None
    created_at: datetime


# ---------- Onboarding ----------
class OnboardingTask(BaseModel):
    key: str
    label: str
    done: bool = False


class OnboardingRead(BaseModel):
    id: int
    application_id: int
    user_id: int | None
    tasks: list[OnboardingTask]
    status: str
    started_at: datetime | None
    completed_at: datetime | None


class OnboardingUpdate(BaseModel):
    tasks: list[OnboardingTask]


# ---------- Stats ----------
class HiringStats(BaseModel):
    open_jobs: int
    total_applications: int
    in_screening: int
    in_interview: int
    offers_pending: int
    hired_this_month: int