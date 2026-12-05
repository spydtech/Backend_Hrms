# from decimal import Decimal

# from fastapi import APIRouter, Query, status
# from sqlalchemy import distinct, func, select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.it_declaration import (
#     DeclarationStatus,
#     ITDeclaration,
#     ITReturnRequest,
# )
# from app.models.user import User, UserRole
# from app.schemas.it_declaration import (
#     ITDeclarationCreate,
#     ITDeclarationRead,
#     ITDeclarationStats,
#     ITReturnRequestCreate,
#     ITReturnRequestRead,
# )

# router = APIRouter(prefix="/it-declarations", tags=["it-declarations"])
# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)

# # Server-side source of truth — mirrors the frontend `declarationOptions`.
# # Client can't spoof a higher max_limit by sending it in the body.
# DECLARATION_META: dict[str, dict] = {
#     "HRA Exemption": {"section": "10(13A)", "maxLimit": Decimal("60000")},
#     "80C Investments": {"section": "80C", "maxLimit": Decimal("150000")},
#     "Medical Insurance": {"section": "80D", "maxLimit": Decimal("25000")},
# }


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# def _serialize(d: ITDeclaration, user: User | None) -> dict:
#     return {
#         "id": d.id,
#         "user_id": d.user_id,
#         "employee_name": user.name if user else None,
#         "employee_code": user.employee_id if user else None,
#         "financial_year": d.financial_year,
#         "declaration_name": d.declaration_name,
#         "section": d.section,
#         "max_limit": d.max_limit,
#         "amount": d.amount,
#         "verified": d.verified,
#         "status": d.status.value,
#         "created_at": d.created_at,
#     }


# # ---------- Stats (the four KPI cards) ----------
# @router.get("/stats", response_model=ITDeclarationStats)
# async def get_stats(
#     session: DbSession,
#     current_user: CurrentUser,
#     user_id: int | None = None,
# ):
#     base = []
#     if not _is_hr(current_user):
#         base.append(ITDeclaration.user_id == current_user.id)
#     elif user_id:
#         base.append(ITDeclaration.user_id == user_id)

#     total = await session.scalar(
#         select(func.count()).select_from(ITDeclaration).where(*base)
#     )
#     unverified = await session.scalar(
#         select(func.count())
#         .select_from(ITDeclaration)
#         .where(*base, ITDeclaration.verified == False)  # noqa: E712
#     )
#     pending = await session.scalar(
#         select(func.count())
#         .select_from(ITDeclaration)
#         .where(*base, ITDeclaration.status == DeclarationStatus.pending)
#     )
#     employee_count = await session.scalar(
#         select(func.count(distinct(ITDeclaration.user_id)))
#         .select_from(ITDeclaration)
#         .where(*base)
#     )

#     return {
#         "employee_count": employee_count or 0,
#         "total_count": total or 0,
#         "unverified_count": unverified or 0,
#         "pending_count": pending or 0,
#     }


# # ---------- List (detailed + section-wise both use this) ----------
# @router.get("", response_model=list[ITDeclarationRead])
# async def list_declarations(
#     session: DbSession,
#     current_user: CurrentUser,
#     user_id: int | None = None,
#     filter: str = Query(
#         "all", pattern="^(all|unverified|pending|accept|reject)$"
#     ),
# ):
#     stmt = (
#         select(ITDeclaration, User)
#         .join(User, User.id == ITDeclaration.user_id)
#         .order_by(ITDeclaration.created_at.desc())
#     )
#     if not _is_hr(current_user):
#         stmt = stmt.where(ITDeclaration.user_id == current_user.id)
#     elif user_id:
#         stmt = stmt.where(ITDeclaration.user_id == user_id)

#     if filter == "unverified":
#         stmt = stmt.where(ITDeclaration.verified == False)  # noqa: E712
#     elif filter in {"pending", "accept", "reject"}:
#         stmt = stmt.where(ITDeclaration.status == DeclarationStatus(filter))

#     rows = (await session.execute(stmt)).all()
#     return [_serialize(d, u) for d, u in rows]


# # ---------- Create ----------
# @router.post(
#     "", response_model=ITDeclarationRead, status_code=status.HTTP_201_CREATED
# )
# async def create_declaration(
#     payload: ITDeclarationCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create IT declarations")

#     user = await session.get(User, payload.user_id)
#     if not user:
#         raise NotFoundError("Employee not found")

#     meta = DECLARATION_META.get(payload.declaration_name)
#     if not meta:
#         raise ForbiddenError(
#             f"Unknown declaration type '{payload.declaration_name}'"
#         )
#     if payload.amount > meta["maxLimit"]:
#         raise ForbiddenError(
#             f"Amount cannot exceed the max limit "
#             f"(₹{meta['maxLimit']}) for {payload.declaration_name}"
#         )

#     try:
#         status_enum = DeclarationStatus(payload.status)
#     except ValueError:
#         status_enum = DeclarationStatus.pending

#     decl = ITDeclaration(
#         user_id=user.id,
#         financial_year=payload.financial_year.strip(),
#         declaration_name=payload.declaration_name,
#         section=meta["section"],
#         max_limit=meta["maxLimit"],
#         amount=payload.amount,
#         verified=payload.verified,
#         status=status_enum,
#         created_by_id=current_user.id,
#     )
#     session.add(decl)
#     await session.commit()
#     await session.refresh(decl)
#     return _serialize(decl, user)


# # ---------- Request IT Returns ----------
# @router.post(
#     "/request",
#     response_model=ITReturnRequestRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def request_it_return(
#     payload: ITReturnRequestCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can send IT return requests")

#     user = await session.get(User, payload.user_id)
#     if not user:
#         raise NotFoundError("Employee not found")

#     req = ITReturnRequest(
#         user_id=user.id,
#         financial_year=payload.financial_year,
#         message=payload.message,
#         requested_by_id=current_user.id,
#         status="pending",
#     )
#     session.add(req)
#     await session.commit()
#     await session.refresh(req)
#     return req





from decimal import Decimal

from fastapi import APIRouter, Query, status
from sqlalchemy import distinct, func, select

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅
from app.exceptions import ForbiddenError, NotFoundError
from app.models.it_declaration import (
    DeclarationStatus,
    ITDeclaration,
    ITReturnRequest,
)
from app.models.user import User, UserRole
from app.schemas.it_declaration import (
    ITDeclarationCreate,
    ITDeclarationRead,
    ITDeclarationStats,
    ITReturnRequestCreate,
    ITReturnRequestRead,
)

router = APIRouter(prefix="/it-declarations", tags=["it-declarations"])
HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)

DECLARATION_META: dict[str, dict] = {
    "HRA Exemption": {"section": "10(13A)", "maxLimit": Decimal("60000")},
    "80C Investments": {"section": "80C", "maxLimit": Decimal("150000")},
    "Medical Insurance": {"section": "80D", "maxLimit": Decimal("25000")},
}


def _is_hr(u) -> bool:
    return u.role in HR_ROLES


def _serialize(d: ITDeclaration, user: User | None) -> dict:
    return {
        "id": d.id,
        "company_id": d.company_id,  # ✅
        "user_id": d.user_id,
        "employee_name": user.name if user else None,
        "employee_code": user.employee_id if user else None,
        "financial_year": d.financial_year,
        "declaration_name": d.declaration_name,
        "section": d.section,
        "max_limit": d.max_limit,
        "amount": d.amount,
        "verified": d.verified,
        "status": d.status.value,
        "created_at": d.created_at,
    }


async def _resolve_user(
    session, user_id: int, company_id: int
) -> User:
    """Fetch user scoped to the active company or 404."""
    result = await session.execute(
        select(User).where(
            User.id == user_id,
            User.company_id == company_id,  # ✅
        )
    )
    user = result.scalar_one_or_none()
    if not user:
        raise NotFoundError("Employee not found in your company")
    return user


# ---------- Stats (four KPI cards) ----------
@router.get("/stats", response_model=ITDeclarationStats)
async def get_stats(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
    user_id: int | None = None,
):
    # ✅ Always filter by company first
    base = [ITDeclaration.company_id == company.id]

    if not _is_hr(current_user):
        base.append(ITDeclaration.user_id == current_user.id)
    elif user_id:
        base.append(ITDeclaration.user_id == user_id)

    total = await session.scalar(
        select(func.count()).select_from(ITDeclaration).where(*base)
    )
    unverified = await session.scalar(
        select(func.count())
        .select_from(ITDeclaration)
        .where(*base, ITDeclaration.verified == False)  # noqa: E712
    )
    pending = await session.scalar(
        select(func.count())
        .select_from(ITDeclaration)
        .where(*base, ITDeclaration.status == DeclarationStatus.pending)
    )
    employee_count = await session.scalar(
        select(func.count(distinct(ITDeclaration.user_id)))
        .select_from(ITDeclaration)
        .where(*base)
    )

    return {
        "employee_count": employee_count or 0,
        "total_count": total or 0,
        "unverified_count": unverified or 0,
        "pending_count": pending or 0,
    }


# ---------- List ----------
@router.get("", response_model=list[ITDeclarationRead])
async def list_declarations(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
    user_id: int | None = None,
    filter: str = Query(
        "all", pattern="^(all|unverified|pending|accept|reject)$"
    ),
):
    stmt = (
        select(ITDeclaration, User)
        .join(User, User.id == ITDeclaration.user_id)
        .where(ITDeclaration.company_id == company.id)  # ✅
        .order_by(ITDeclaration.created_at.desc())
    )

    if not _is_hr(current_user):
        stmt = stmt.where(ITDeclaration.user_id == current_user.id)
    elif user_id:
        stmt = stmt.where(ITDeclaration.user_id == user_id)

    if filter == "unverified":
        stmt = stmt.where(ITDeclaration.verified == False)  # noqa: E712
    elif filter in {"pending", "accept", "reject"}:
        stmt = stmt.where(ITDeclaration.status == DeclarationStatus(filter))

    rows = (await session.execute(stmt)).all()
    return [_serialize(d, u) for d, u in rows]


# ---------- Create ----------
@router.post(
    "", response_model=ITDeclarationRead, status_code=status.HTTP_201_CREATED
)
async def create_declaration(
    payload: ITDeclarationCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can create IT declarations")

    # ✅ Target user must be in the same company
    user = await _resolve_user(session, payload.user_id, company.id)

    meta = DECLARATION_META.get(payload.declaration_name)
    if not meta:
        raise ForbiddenError(
            f"Unknown declaration type '{payload.declaration_name}'"
        )
    if payload.amount > meta["maxLimit"]:
        raise ForbiddenError(
            f"Amount cannot exceed the max limit "
            f"(₹{meta['maxLimit']}) for {payload.declaration_name}"
        )

    try:
        status_enum = DeclarationStatus(payload.status)
    except ValueError:
        status_enum = DeclarationStatus.pending

    decl = ITDeclaration(
        user_id=user.id,
        company_id=company.id,  # ✅
        financial_year=payload.financial_year.strip(),
        declaration_name=payload.declaration_name,
        section=meta["section"],
        max_limit=meta["maxLimit"],
        amount=payload.amount,
        verified=payload.verified,
        status=status_enum,
        created_by_id=current_user.id,
    )
    session.add(decl)
    await session.commit()
    await session.refresh(decl)
    return _serialize(decl, user)


# ---------- Request IT Returns ----------
@router.post(
    "/request",
    response_model=ITReturnRequestRead,
    status_code=status.HTTP_201_CREATED,
)
async def request_it_return(
    payload: ITReturnRequestCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can send IT return requests")

    # ✅ Target user must be in the same company
    user = await _resolve_user(session, payload.user_id, company.id)

    req = ITReturnRequest(
        user_id=user.id,
        company_id=company.id,  # ✅
        financial_year=payload.financial_year,
        message=payload.message,
        requested_by_id=current_user.id,
        status="pending",
    )
    session.add(req)
    await session.commit()
    await session.refresh(req)
    return req