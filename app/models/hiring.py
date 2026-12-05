# # app/models/hiring.py
# import secrets
# from datetime import date, datetime
# from decimal import Decimal
# from enum import Enum as PyEnum

# from sqlalchemy import (
#     Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class JobStatus(str, PyEnum):
#     draft = "draft"
#     open = "open"
#     paused = "paused"
#     closed = "closed"


# class ApplicationStage(str, PyEnum):
#     applied = "applied"
#     screening = "screening"
#     interview = "interview"
#     offer = "offer"
#     hired = "hired"
#     rejected = "rejected"


# class InterviewStatus(str, PyEnum):
#     scheduled = "scheduled"
#     completed = "completed"
#     no_show = "no_show"
#     cancelled = "cancelled"


# class OfferStatus(str, PyEnum):
#     draft = "draft"
#     sent = "sent"
#     accepted = "accepted"
#     declined = "declined"
#     expired = "expired"


# class OnboardingStatus(str, PyEnum):
#     pending = "pending"
#     in_progress = "in_progress"
#     completed = "completed"


# def _slug(n: int = 10) -> str:
#     return secrets.token_urlsafe(n)[:n]


# class JobOpening(Base):
#     __tablename__ = "job_openings"
#     __table_args__ = (
#         Index("ix_job_status", "status"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     slug: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False, default=_slug)
#     title: Mapped[str] = mapped_column(String(200), nullable=False)
#     department: Mapped[str | None] = mapped_column(String(100), nullable=True)
#     location: Mapped[str | None] = mapped_column(String(150), nullable=True)
#     employment_type: Mapped[str] = mapped_column(String(30), default="Full-time", nullable=False)
#     openings: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
#     salary_min: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     salary_max: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(20), default="open", nullable=False, index=True)
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     # ← CHANGED: added lazy="selectin" so async code doesn't lazy-load this
#     applications = relationship(
#         "Application",
#         back_populates="job",
#         cascade="all, delete-orphan",
#         lazy="selectin",
#     )


# class Candidate(Base):
#     __tablename__ = "candidates"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     email: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
#     phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
#     resume_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     portfolio_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     current_ctc: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     expected_ctc: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     notice_period_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
#     source: Mapped[str | None] = mapped_column(String(50), nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     applications = relationship("Application", back_populates="candidate")


# class Application(Base):
#     __tablename__ = "applications"
#     __table_args__ = (
#         Index("ix_app_job_stage", "job_id", "stage"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     job_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("job_openings.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     candidate_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("candidates.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     stage: Mapped[str] = mapped_column(String(30), default="applied", nullable=False, index=True)
#     recruiter_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     rejected_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status_token: Mapped[str] = mapped_column(
#         String(40), unique=True, index=True, nullable=False, default=lambda: _slug(24)
#     )
#     applied_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     job = relationship("JobOpening", back_populates="applications", lazy="selectin")
#     candidate = relationship("Candidate", back_populates="applications", lazy="selectin")
#     recruiter = relationship("User", foreign_keys=[recruiter_id], lazy="selectin")
#     interviews = relationship(
#         "Interview", back_populates="application",
#         cascade="all, delete-orphan", order_by="Interview.round_no",
#         lazy="selectin",
#     )
#     offers = relationship(
#         "Offer", back_populates="application",
#         cascade="all, delete-orphan", order_by="Offer.created_at.desc()",
#         lazy="selectin",
#     )
#     onboarding = relationship(
#         "Onboarding", back_populates="application",
#         uselist=False, cascade="all, delete-orphan",
#     )


# class Interview(Base):
#     __tablename__ = "interviews"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     application_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     round_no: Mapped[int] = mapped_column(Integer, nullable=False)
#     round_name: Mapped[str] = mapped_column(String(60), nullable=False)
#     interviewer_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     scheduled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
#     duration_minutes: Mapped[int] = mapped_column(Integer, default=45, nullable=False)
#     mode: Mapped[str] = mapped_column(String(20), default="video", nullable=False)
#     meeting_link: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)
#     score: Mapped[int | None] = mapped_column(Integer, nullable=True)
#     feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(20), default="scheduled", nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     application = relationship("Application", back_populates="interviews")
#     interviewer = relationship("User", lazy="selectin")


# class Offer(Base):
#     __tablename__ = "offers"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     application_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     ctc: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
#     joining_bonus: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     designation: Mapped[str | None] = mapped_column(String(150), nullable=True)
#     reporting_to_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
#     valid_until: Mapped[date | None] = mapped_column(Date, nullable=True)
#     offer_letter_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
#     sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     responded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     application = relationship("Application", back_populates="offers")


# class Onboarding(Base):
#     __tablename__ = "onboarding"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     application_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
#         unique=True, nullable=False,
#     )
#     user_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     checklist_json: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
#     started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     application = relationship("Application", back_populates="onboarding")





# # app/models/hiring.py
# import secrets
# from datetime import date, datetime
# from decimal import Decimal
# from enum import Enum as PyEnum

# from sqlalchemy import (
#     Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func,
# )
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from app.db.base import Base


# class JobStatus(str, PyEnum):
#     draft = "draft"
#     open = "open"
#     paused = "paused"
#     closed = "closed"


# class ApplicationStage(str, PyEnum):
#     applied = "applied"
#     screening = "screening"
#     interview = "interview"
#     offer = "offer"
#     hired = "hired"
#     rejected = "rejected"


# class InterviewStatus(str, PyEnum):
#     scheduled = "scheduled"
#     completed = "completed"
#     no_show = "no_show"
#     cancelled = "cancelled"


# class OfferStatus(str, PyEnum):
#     draft = "draft"
#     sent = "sent"
#     accepted = "accepted"
#     declined = "declined"
#     expired = "expired"


# class OnboardingStatus(str, PyEnum):
#     pending = "pending"
#     in_progress = "in_progress"
#     completed = "completed"


# def _slug(n: int = 10) -> str:
#     return secrets.token_urlsafe(n)[:n]


# class JobOpening(Base):
#     __tablename__ = "job_openings"
#     __table_args__ = (
#         Index("ix_job_status", "status"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     slug: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False, default=_slug)
#     title: Mapped[str] = mapped_column(String(200), nullable=False)
#     department: Mapped[str | None] = mapped_column(String(100), nullable=True)
#     location: Mapped[str | None] = mapped_column(String(150), nullable=True)
#     employment_type: Mapped[str] = mapped_column(String(30), default="Full-time", nullable=False)
#     openings: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
#     salary_min: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     salary_max: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     description: Mapped[str | None] = mapped_column(Text, nullable=True)
#     requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(20), default="open", nullable=False, index=True)
#     created_by_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     # ── REQUIRED by _job_read() / autopost_job() ─────────────────
#     auto_posted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     auto_post_results_json: Mapped[str | None] = mapped_column(Text, nullable=True)

#     applications = relationship(
#         "Application",
#         back_populates="job",
#         cascade="all, delete-orphan",
#         lazy="selectin",
#     )


# class Candidate(Base):
#     __tablename__ = "candidates"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(150), nullable=False)
#     email: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
#     phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
#     resume_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     portfolio_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     current_ctc: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     expected_ctc: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     notice_period_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
#     source: Mapped[str | None] = mapped_column(String(50), nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     applications = relationship("Application", back_populates="candidate")


# class Application(Base):
#     __tablename__ = "applications"
#     __table_args__ = (
#         Index("ix_app_job_stage", "job_id", "stage"),
#         {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
#     )

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     job_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("job_openings.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     candidate_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("candidates.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     stage: Mapped[str] = mapped_column(String(30), default="applied", nullable=False, index=True)
#     recruiter_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     rejected_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status_token: Mapped[str] = mapped_column(
#         String(40), unique=True, index=True, nullable=False, default=lambda: _slug(24)
#     )
#     applied_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
#     )

#     # ── REQUIRED by _app_read() / hiring_service.py ──────────────
#     auto_email_sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     auto_call_status:    Mapped[str | None]      = mapped_column(String(20), nullable=True)
#     auto_call_sid:       Mapped[str | None]      = mapped_column(String(100), nullable=True)
#     auto_call_error:     Mapped[str | None]      = mapped_column(Text, nullable=True)

#     job = relationship("JobOpening", back_populates="applications", lazy="selectin")
#     candidate = relationship("Candidate", back_populates="applications", lazy="selectin")
#     recruiter = relationship("User", foreign_keys=[recruiter_id], lazy="selectin")
#     interviews = relationship(
#         "Interview", back_populates="application",
#         cascade="all, delete-orphan", order_by="Interview.round_no",
#         lazy="selectin",
#     )
#     offers = relationship(
#         "Offer", back_populates="application",
#         cascade="all, delete-orphan", order_by="Offer.created_at.desc()",
#         lazy="selectin",
#     )
#     onboarding = relationship(
#         "Onboarding", back_populates="application",
#         uselist=False, cascade="all, delete-orphan",
#     )


# class Interview(Base):
#     __tablename__ = "interviews"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     application_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     round_no: Mapped[int] = mapped_column(Integer, nullable=False)
#     round_name: Mapped[str] = mapped_column(String(60), nullable=False)
#     interviewer_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     scheduled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
#     duration_minutes: Mapped[int] = mapped_column(Integer, default=45, nullable=False)
#     mode: Mapped[str] = mapped_column(String(20), default="video", nullable=False)
#     meeting_link: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)
#     score: Mapped[int | None] = mapped_column(Integer, nullable=True)
#     feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(20), default="scheduled", nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     application = relationship("Application", back_populates="interviews")
#     interviewer = relationship("User", lazy="selectin")


# class Offer(Base):
#     __tablename__ = "offers"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     application_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
#         nullable=False, index=True,
#     )
#     ctc: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
#     joining_bonus: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
#     designation: Mapped[str | None] = mapped_column(String(150), nullable=True)
#     reporting_to_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
#     valid_until: Mapped[date | None] = mapped_column(Date, nullable=True)
#     offer_letter_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
#     status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
#     sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     responded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     notes: Mapped[str | None] = mapped_column(Text, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     application = relationship("Application", back_populates="offers")


# class Onboarding(Base):
#     __tablename__ = "onboarding"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     application_id: Mapped[int] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
#         unique=True, nullable=False,
#     )
#     user_id: Mapped[int | None] = mapped_column(
#         BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
#     )
#     checklist_json: Mapped[str | None] = mapped_column(Text, nullable=True)
#     status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
#     started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

#     application = relationship("Application", back_populates="onboarding")



# app/models/hiring.py
import secrets
from datetime import date, datetime
from decimal import Decimal
from enum import Enum as PyEnum

from sqlalchemy import (
    Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.company import CompanyScopedMixin  # ✅ Import mixin


class JobStatus(str, PyEnum):
    draft = "draft"
    open = "open"
    paused = "paused"
    closed = "closed"


class ApplicationStage(str, PyEnum):
    applied = "applied"
    screening = "screening"
    interview = "interview"
    offer = "offer"
    hired = "hired"
    rejected = "rejected"


class InterviewStatus(str, PyEnum):
    scheduled = "scheduled"
    completed = "completed"
    no_show = "no_show"
    cancelled = "cancelled"


class OfferStatus(str, PyEnum):
    draft = "draft"
    sent = "sent"
    accepted = "accepted"
    declined = "declined"
    expired = "expired"


class OnboardingStatus(str, PyEnum):
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"


def _slug(n: int = 10) -> str:
    return secrets.token_urlsafe(n)[:n]


class JobOpening(Base, CompanyScopedMixin):  # ✅
    __tablename__ = "job_openings"
    __table_args__ = (
        Index("ix_job_status", "status"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(
        String(32), unique=True, index=True, nullable=False, default=_slug
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    location: Mapped[str | None] = mapped_column(String(150), nullable=True)
    employment_type: Mapped[str] = mapped_column(String(30), default="Full-time", nullable=False)
    openings: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    salary_min: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    salary_max: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="open", nullable=False, index=True)
    created_by_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    auto_posted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    auto_post_results_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    applications = relationship(
        "Application",
        back_populates="job",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class Candidate(Base, CompanyScopedMixin):  # ✅
    __tablename__ = "candidates"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    resume_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    portfolio_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    current_ctc: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    expected_ctc: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    notice_period_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    applications = relationship("Application", back_populates="candidate")


class Application(Base, CompanyScopedMixin):  # ✅
    __tablename__ = "applications"
    __table_args__ = (
        Index("ix_app_job_stage", "job_id", "stage"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    job_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("job_openings.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    candidate_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    stage: Mapped[str] = mapped_column(String(30), default="applied", nullable=False, index=True)
    recruiter_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    rejected_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status_token: Mapped[str] = mapped_column(
        String(40), unique=True, index=True, nullable=False, default=lambda: _slug(24)
    )
    applied_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    auto_email_sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    auto_call_status:    Mapped[str | None]      = mapped_column(String(20), nullable=True)
    auto_call_sid:       Mapped[str | None]      = mapped_column(String(100), nullable=True)
    auto_call_error:     Mapped[str | None]      = mapped_column(Text, nullable=True)

    job = relationship("JobOpening", back_populates="applications", lazy="selectin")
    candidate = relationship("Candidate", back_populates="applications", lazy="selectin")
    recruiter = relationship("User", foreign_keys=[recruiter_id], lazy="selectin")
    interviews = relationship(
        "Interview", back_populates="application",
        cascade="all, delete-orphan", order_by="Interview.round_no",
        lazy="selectin",
    )
    offers = relationship(
        "Offer", back_populates="application",
        cascade="all, delete-orphan", order_by="Offer.created_at.desc()",
        lazy="selectin",
    )
    onboarding = relationship(
        "Onboarding", back_populates="application",
        uselist=False, cascade="all, delete-orphan",
    )


class Interview(Base, CompanyScopedMixin):  # ✅
    __tablename__ = "interviews"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    round_no: Mapped[int] = mapped_column(Integer, nullable=False)
    round_name: Mapped[str] = mapped_column(String(60), nullable=False)
    interviewer_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    scheduled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=45, nullable=False)
    mode: Mapped[str] = mapped_column(String(20), default="video", nullable=False)
    meeting_link: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="scheduled", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    application = relationship("Application", back_populates="interviews")
    interviewer = relationship("User", lazy="selectin")


class Offer(Base, CompanyScopedMixin):  # ✅
    __tablename__ = "offers"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    ctc: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    joining_bonus: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    designation: Mapped[str | None] = mapped_column(String(150), nullable=True)
    reporting_to_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_until: Mapped[date | None] = mapped_column(Date, nullable=True)
    offer_letter_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    responded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    application = relationship("Application", back_populates="offers")


class Onboarding(Base, CompanyScopedMixin):  # ✅
    __tablename__ = "onboarding"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("applications.id", ondelete="CASCADE"),
        unique=True, nullable=False,
    )
    user_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    checklist_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    application = relationship("Application", back_populates="onboarding")