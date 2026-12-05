# from datetime import datetime
# from decimal import Decimal

# from fastapi import APIRouter
# from sqlalchemy import select
# from sqlalchemy.orm import selectinload

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.compensation import (
#     Compensation,
#     CompensationKind,
#     CompensationLine,
#     PaymentMethod,
# )
# from app.models.user import User, UserRole
# from app.schemas.compensation import (
#     CompensationRead,
#     CompensationUpdate,
#     LineItem,
# )

# router = APIRouter(prefix="/compensation", tags=["compensation"])
# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# DEFAULT_ALLOWANCES: list[tuple[str, Decimal]] = [
#     ("Basic", Decimal("13500.00")),
#     ("Conveyance Allowance", Decimal("1600.00")),
#     ("Medical Allowance", Decimal("1250.00")),
#     ("Special Allowance", Decimal("4073.00")),
# ]

# DEFAULT_EARNINGS: list[dict] = [
#     {"label": "Gross", "amount": 13500.0, "unit": "Month"},
#     {"label": "Basic", "amount": 1600.0, "unit": "Month"},
#     {"label": "Variable Pay", "amount": 0.0, "unit": "Year"},
#     {"label": "Gratuity", "amount": 0.0, "unit": "Year"},
#     {"label": "CTC", "amount": 768875.0, "unit": "Year"},
#     {"label": "Appraisal Date", "amount": "June 24, 2024"},
#     {"label": "Effective Pay Period", "amount": "June 2024"},
#     {"label": "Payment Method", "amount": "Cash"},
# ]

# DEFAULT_DEDUCTIONS: list[tuple[str, Decimal]] = [
#     ("Provident Fund", Decimal("1800.00")),
#     ("Professional Tax", Decimal("200.00")),
# ]


# def _serialize(comp: Compensation, user: User | None) -> dict:
#     buckets = {"allowance": [], "deduction": [], "yearly_allowance": []}
#     for line in comp.lines or []:
#         buckets[line.kind.value].append(
#             {"label": line.label, "amount": float(line.amount)}
#         )
#     return {
#         "user_id": comp.user_id,
#         "employee_name": user.name if user else None,
#         "employee_code": user.employee_id if user else None,
#         "payment_method": comp.payment_method.value,
#         "earnings": comp.earnings or DEFAULT_EARNINGS,
#         "allowances": buckets["allowance"],
#         "deductions": buckets["deduction"],
#         "yearly_allowances": buckets["yearly_allowance"],
#         "bank_details": comp.bank_details,
#         "modified_on": comp.modified_on,
#         "modified_by": (
#             f"User #{comp.modified_by_id}" if comp.modified_by_id else None
#         ),
#     }


# async def _get_or_create(session, user_id: int) -> Compensation:
#     result = await session.execute(
#         select(Compensation)
#         .options(selectinload(Compensation.lines))
#         .where(Compensation.user_id == user_id)
#     )
#     comp = result.scalar_one_or_none()
#     if comp:
#         return comp

#     comp = Compensation(
#         user_id=user_id,
#         payment_method=PaymentMethod.cash,
#         earnings=DEFAULT_EARNINGS,
#     )
#     session.add(comp)
#     await session.flush()

#     for order, (label, amount) in enumerate(DEFAULT_ALLOWANCES):
#         session.add(
#             CompensationLine(
#                 compensation_id=comp.id,
#                 kind=CompensationKind.allowance,
#                 label=label,
#                 amount=amount,
#                 display_order=order,
#             )
#         )
#     for order, (label, amount) in enumerate(DEFAULT_DEDUCTIONS):
#         session.add(
#             CompensationLine(
#                 compensation_id=comp.id,
#                 kind=CompensationKind.deduction,
#                 label=label,
#                 amount=amount,
#                 display_order=order,
#             )
#         )

#     await session.commit()
#     await session.refresh(comp, ["lines"])
#     return comp


# async def _replace_lines(
#     session,
#     comp: Compensation,
#     kind: CompensationKind,
#     items: list[LineItem],
# ) -> None:
#     for existing in [l for l in (comp.lines or []) if l.kind == kind]:
#         await session.delete(existing)
#     await session.flush()
#     for order, item in enumerate(items):
#         session.add(
#             CompensationLine(
#                 compensation_id=comp.id,
#                 kind=kind,
#                 label=item.label.strip(),
#                 amount=Decimal(str(item.amount)),
#                 display_order=order,
#             )
#         )


# @router.get("/{user_id}", response_model=CompensationRead)
# async def get_compensation(
#     user_id: int, session: DbSession, current_user: CurrentUser
# ):
#     if not _is_hr(current_user) and user_id != current_user.id:
#         raise ForbiddenError("You can only view your own compensation")
#     user = await session.get(User, user_id)
#     if not user:
#         raise NotFoundError("Employee not found")
#     comp = await _get_or_create(session, user_id)
#     return _serialize(comp, user)


# @router.put("/{user_id}", response_model=CompensationRead)
# async def update_compensation(
#     user_id: int,
#     payload: CompensationUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can modify compensation")
#     user = await session.get(User, user_id)
#     if not user:
#         raise NotFoundError("Employee not found")
#     comp = await _get_or_create(session, user_id)

#     if payload.payment_method is not None:
#         comp.payment_method = PaymentMethod(payload.payment_method)

#     # Bank details are mandatory when the payment method is Bank Deposit.
#     final_method = comp.payment_method
#     final_bank = (
#         payload.bank_details.model_dump()
#         if payload.bank_details is not None
#         else comp.bank_details
#     )
#     if final_method == PaymentMethod.bank_deposit and not final_bank:
#         raise ForbiddenError(
#             "Bank details are required when payment method is Bank Deposit"
#         )

#     if payload.bank_details is not None:
#         comp.bank_details = payload.bank_details.model_dump()
#     if payload.earnings is not None:
#         comp.earnings = payload.earnings
#     if payload.allowances is not None:
#         await _replace_lines(
#             session, comp, CompensationKind.allowance, payload.allowances
#         )
#     if payload.deductions is not None:
#         await _replace_lines(
#             session, comp, CompensationKind.deduction, payload.deductions
#         )
#     if payload.yearly_allowances is not None:
#         await _replace_lines(
#             session,
#             comp,
#             CompensationKind.yearly_allowance,
#             payload.yearly_allowances,
#         )

#     comp.modified_by_id = current_user.id
#     comp.modified_on = datetime.utcnow()

#     await session.commit()
#     await session.refresh(comp, ["lines"])
#     return _serialize(comp, user)






from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅ Import
from app.exceptions import ForbiddenError, NotFoundError
from app.models.compensation import (
    Compensation,
    CompensationKind,
    CompensationLine,
    PaymentMethod,
)
from app.models.user import User, UserRole
from app.schemas.compensation import (
    CompensationRead,
    CompensationUpdate,
    LineItem,
)

router = APIRouter(prefix="/compensation", tags=["compensation"])
HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


def _is_hr(u) -> bool:
    return u.role in HR_ROLES


DEFAULT_ALLOWANCES: list[tuple[str, Decimal]] = [
    ("Basic", Decimal("13500.00")),
    ("Conveyance Allowance", Decimal("1600.00")),
    ("Medical Allowance", Decimal("1250.00")),
    ("Special Allowance", Decimal("4073.00")),
]

DEFAULT_EARNINGS: list[dict] = [
    {"label": "Gross", "amount": 13500.0, "unit": "Month"},
    {"label": "Basic", "amount": 1600.0, "unit": "Month"},
    {"label": "Variable Pay", "amount": 0.0, "unit": "Year"},
    {"label": "Gratuity", "amount": 0.0, "unit": "Year"},
    {"label": "CTC", "amount": 768875.0, "unit": "Year"},
    {"label": "Appraisal Date", "amount": "June 24, 2024"},
    {"label": "Effective Pay Period", "amount": "June 2024"},
    {"label": "Payment Method", "amount": "Cash"},
]

DEFAULT_DEDUCTIONS: list[tuple[str, Decimal]] = [
    ("Provident Fund", Decimal("1800.00")),
    ("Professional Tax", Decimal("200.00")),
]


def _serialize(comp: Compensation, user: User | None) -> dict:
    buckets = {"allowance": [], "deduction": [], "yearly_allowance": []}
    for line in comp.lines or []:
        buckets[line.kind.value].append(
            {"label": line.label, "amount": float(line.amount)}
        )
    return {
        "company_id": comp.company_id,  # ✅
        "user_id": comp.user_id,
        "employee_name": user.name if user else None,
        "employee_code": user.employee_id if user else None,
        "payment_method": comp.payment_method.value,
        "earnings": comp.earnings or DEFAULT_EARNINGS,
        "allowances": buckets["allowance"],
        "deductions": buckets["deduction"],
        "yearly_allowances": buckets["yearly_allowance"],
        "bank_details": comp.bank_details,
        "modified_on": comp.modified_on,
        "modified_by": (
            f"User #{comp.modified_by_id}" if comp.modified_by_id else None
        ),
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


async def _get_or_create(
    session, user_id: int, company_id: int
) -> Compensation:
    result = await session.execute(
        select(Compensation)
        .options(selectinload(Compensation.lines))
        .where(
            Compensation.user_id == user_id,
            Compensation.company_id == company_id,  # ✅
        )
    )
    comp = result.scalar_one_or_none()
    if comp:
        return comp

    comp = Compensation(
        user_id=user_id,
        company_id=company_id,  # ✅
        payment_method=PaymentMethod.cash,
        earnings=DEFAULT_EARNINGS,
    )
    session.add(comp)
    await session.flush()

    for order, (label, amount) in enumerate(DEFAULT_ALLOWANCES):
        session.add(
            CompensationLine(
                compensation_id=comp.id,
                company_id=company_id,  # ✅
                kind=CompensationKind.allowance,
                label=label,
                amount=amount,
                display_order=order,
            )
        )
    for order, (label, amount) in enumerate(DEFAULT_DEDUCTIONS):
        session.add(
            CompensationLine(
                compensation_id=comp.id,
                company_id=company_id,  # ✅
                kind=CompensationKind.deduction,
                label=label,
                amount=amount,
                display_order=order,
            )
        )

    await session.commit()
    await session.refresh(comp, ["lines"])
    return comp


async def _replace_lines(
    session,
    comp: Compensation,
    kind: CompensationKind,
    items: list[LineItem],
) -> None:
    for existing in [l for l in (comp.lines or []) if l.kind == kind]:
        await session.delete(existing)
    await session.flush()
    for order, item in enumerate(items):
        session.add(
            CompensationLine(
                compensation_id=comp.id,
                company_id=comp.company_id,  # ✅
                kind=kind,
                label=item.label.strip(),
                amount=Decimal(str(item.amount)),
                display_order=order,
            )
        )


@router.get("/{user_id}", response_model=CompensationRead)
async def get_compensation(
    user_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    if not _is_hr(current_user) and user_id != current_user.id:
        raise ForbiddenError("You can only view your own compensation")

    # ✅ Every user (even HR) must target someone in their active company
    user = await _resolve_user(session, user_id, company.id)
    comp = await _get_or_create(session, user_id, company.id)
    return _serialize(comp, user)


@router.put("/{user_id}", response_model=CompensationRead)
async def update_compensation(
    user_id: int,
    payload: CompensationUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can modify compensation")

    # ✅ HR can only edit compensation for users in their company
    user = await _resolve_user(session, user_id, company.id)
    comp = await _get_or_create(session, user_id, company.id)

    if payload.payment_method is not None:
        comp.payment_method = PaymentMethod(payload.payment_method)

    # Bank details are mandatory when the payment method is Bank Deposit.
    final_method = comp.payment_method
    final_bank = (
        payload.bank_details.model_dump()
        if payload.bank_details is not None
        else comp.bank_details
    )
    if final_method == PaymentMethod.bank_deposit and not final_bank:
        raise ForbiddenError(
            "Bank details are required when payment method is Bank Deposit"
        )

    if payload.bank_details is not None:
        comp.bank_details = payload.bank_details.model_dump()
    if payload.earnings is not None:
        comp.earnings = payload.earnings
    if payload.allowances is not None:
        await _replace_lines(
            session, comp, CompensationKind.allowance, payload.allowances
        )
    if payload.deductions is not None:
        await _replace_lines(
            session, comp, CompensationKind.deduction, payload.deductions
        )
    if payload.yearly_allowances is not None:
        await _replace_lines(
            session,
            comp,
            CompensationKind.yearly_allowance,
            payload.yearly_allowances,
        )

    comp.modified_by_id = current_user.id
    comp.modified_on = datetime.utcnow()

    await session.commit()
    await session.refresh(comp, ["lines"])
    return _serialize(comp, user)