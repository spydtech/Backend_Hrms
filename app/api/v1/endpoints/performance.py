from datetime import datetime

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import aliased

from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.models.performance_review import PerformanceReview
from app.models.user import User, UserRole
from app.schemas.performance_review import PerformanceReviewCreate, PerformanceReviewUpdate

router = APIRouter(prefix="/performance", tags=["performance"])
HR_ROLES = (
    UserRole.super_admin,
    UserRole.company_admin,
    UserRole.hr,
    UserRole.hr_admin,
    UserRole.admin,
)


def _serialize(review, employee_name, employee_id, reviewer_name):
    return {
        "id": review.id,
        "employee_user_id": review.employee_user_id,
        "employee_id": employee_id,
        "employee_name": employee_name,
        "reviewer_user_id": review.reviewer_user_id,
        "reviewer_name": reviewer_name,
        "period_start": review.period_start,
        "period_end": review.period_end,
        "rating": float(review.rating),
        "strengths": review.strengths,
        "improvements": review.improvements,
        "goals": review.goals,
        "status": review.status,
        "published_at": review.published_at,
        "created_at": review.created_at,
        "updated_at": review.updated_at,
    }


def _review_query():
    employee = aliased(User)
    reviewer = aliased(User)
    return (
        select(PerformanceReview, employee.name, employee.employee_id, reviewer.name)
        .join(employee, employee.id == PerformanceReview.employee_user_id)
        .join(reviewer, reviewer.id == PerformanceReview.reviewer_user_id)
    )


@router.get("/reviews")
async def list_performance_reviews(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
    employee_user_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=100, ge=1, le=200),
):
    statement = _review_query().where(PerformanceReview.company_id == company.id)
    if current_user.role in HR_ROLES:
        if employee_user_id is not None:
            statement = statement.where(
                PerformanceReview.employee_user_id == employee_user_id
            )
    else:
        statement = statement.where(
            PerformanceReview.employee_user_id == current_user.id,
            PerformanceReview.status == "published",
        )

    rows = (
        await session.execute(
            statement.order_by(PerformanceReview.period_end.desc()).limit(limit)
        )
    ).all()
    return [_serialize(*row) for row in rows]


@router.post("/reviews", status_code=201)
async def create_performance_review(
    payload: PerformanceReviewCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if current_user.role not in HR_ROLES:
        raise HTTPException(status_code=403, detail="Only HR can create performance reviews")

    employee = await session.get(User, payload.employee_user_id)
    if not employee or employee.company_id != company.id or not employee.is_active:
        raise HTTPException(status_code=404, detail="Active employee not found in your company")

    duplicate = await session.execute(
        select(PerformanceReview.id).where(
            PerformanceReview.company_id == company.id,
            PerformanceReview.employee_user_id == employee.id,
            PerformanceReview.period_start == payload.period_start,
            PerformanceReview.period_end == payload.period_end,
        )
    )
    if duplicate.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=409,
            detail="A review already exists for this employee and period",
        )

    review = PerformanceReview(
        company_id=company.id,
        employee_user_id=employee.id,
        reviewer_user_id=current_user.id,
        period_start=payload.period_start,
        period_end=payload.period_end,
        rating=payload.rating,
        strengths=payload.strengths.strip(),
        improvements=payload.improvements.strip(),
        goals=payload.goals.strip(),
        status=payload.status,
        published_at=datetime.utcnow() if payload.status == "published" else None,
    )
    session.add(review)
    await session.commit()
    await session.refresh(review)
    return _serialize(review, employee.name, employee.employee_id, current_user.name)


@router.patch("/reviews/{review_id}")
async def update_performance_review(
    review_id: int,
    payload: PerformanceReviewUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if current_user.role not in HR_ROLES:
        raise HTTPException(status_code=403, detail="Only HR can update performance reviews")

    result = await session.execute(
        _review_query().where(
            PerformanceReview.id == review_id,
            PerformanceReview.company_id == company.id,
        )
    )
    row = result.one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Performance review not found")

    review, employee_name, employee_id, reviewer_name = row
    changes = payload.model_dump(exclude_unset=True)
    if any(value is None for value in changes.values()):
        raise HTTPException(status_code=422, detail="Review fields cannot be null")

    next_start = changes.get("period_start", review.period_start)
    next_end = changes.get("period_end", review.period_end)
    if next_end < next_start:
        raise HTTPException(status_code=422, detail="period_end must be on or after period_start")

    for field in ("period_start", "period_end", "rating", "strengths", "improvements", "goals"):
        if field in changes:
            value = changes[field]
            setattr(review, field, value.strip() if field in {"strengths", "improvements", "goals"} else value)

    if "status" in changes:
        review.status = changes["status"]
        review.published_at = datetime.utcnow() if review.status == "published" else None

    await session.commit()
    await session.refresh(review)
    return _serialize(review, employee_name, employee_id, reviewer_name)
