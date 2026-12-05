# from fastapi import APIRouter, status
# from sqlalchemy import select
# from app.models.notification import NotificationType
# from app.services.notification_service import notify_many

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ForbiddenError, NotFoundError
# from app.models.event import Event, event_employees
# from app.models.user import User, UserRole
# from app.schemas.event import EventCreate, EventRead, EventUpdate

# router = APIRouter(prefix="/events", tags=["events"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(user) -> bool:
#     return user.role in HR_ROLES


# async def _resolve_employees(session, ids: list[int]) -> list[User]:
#     if not ids:
#         return []
#     result = await session.execute(select(User).where(User.id.in_(ids)))
#     return list(result.scalars().all())


# @router.get("", response_model=list[EventRead])
# async def list_events(session: DbSession, current_user: CurrentUser):
#     """
#     HR sees every event.
#     Employees see only the events they are assigned to.
#     """
#     if _is_hr(current_user):
#         stmt = select(Event).order_by(Event.event_date.desc())
#     else:
#         stmt = (
#             select(Event)
#             .join(event_employees, event_employees.c.event_id == Event.id)
#             .where(event_employees.c.user_id == current_user.id)
#             .order_by(Event.event_date.desc())
#         )

#     result = await session.execute(stmt)
#     return list(result.scalars().unique().all())


# @router.post("", response_model=EventRead, status_code=status.HTTP_201_CREATED)
# async def create_event(
#     payload: EventCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create events")

#     employees = await _resolve_employees(session, payload.employee_ids)

#     # event = Event(
#     #     name=payload.name,
#     #     event_date=payload.event_date,
#     #     description=payload.description,
#     # )
#     # event.assigned_employees = employees

#     # session.add(event)
#     # await session.commit()
#     # await session.refresh(event)
#     # return event
#     event = Event(
#         name=payload.name,
#         event_date=payload.event_date,
#         description=payload.description,
#     )
#     event.assigned_employees = employees

#     session.add(event)
#     await session.flush()

#     if employees:
#         await notify_many(
#             session,
#             user_ids=[u.id for u in employees],
#             type_=NotificationType.new_event,
#             title=f"New Event: {event.name}",
#             body=(
#                 f"Scheduled for {event.event_date}"
#                 + (f" — {event.description[:100]}" if event.description else "")
#             ),
#             link="/employee/events",
#             related_id=event.id,
#             actor_id=current_user.id,
#         )

#     await session.commit()
#     await session.refresh(event)
#     return event

# @router.put("/{event_id}", response_model=EventRead)
# async def update_event(
#     event_id: int,
#     payload: EventUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update events")

#     event = await session.get(Event, event_id)
#     if not event:
#         raise NotFoundError("Event not found")

#     data = payload.model_dump(exclude_unset=True, by_alias=False)

#     if "name" in data:
#         event.name = data["name"]
#     if "event_date" in data:
#         event.event_date = data["event_date"]
#     if "description" in data:
#         event.description = data["description"]

#     if "employee_ids" in data and data["employee_ids"] is not None:
#         event.assigned_employees = await _resolve_employees(
#             session, data["employee_ids"]
#         )

#     await session.commit()
#     await session.refresh(event)
#     return event


# @router.delete("/{event_id}")
# async def delete_event(
#     event_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete events")

#     event = await session.get(Event, event_id)
#     if not event:
#         raise NotFoundError("Event not found")

#     await session.delete(event)
#     await session.commit()
#     return {"success": True, "message": "Event deleted"}




from fastapi import APIRouter, status
from sqlalchemy import select

from app.models.notification import NotificationType
from app.services.notification_service import notify_many

from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅ Import CurrentCompany
from app.exceptions import ForbiddenError, NotFoundError
from app.models.event import Event, event_employees
from app.models.user import User, UserRole
from app.schemas.event import EventCreate, EventRead, EventUpdate

router = APIRouter(prefix="/events", tags=["events"])

HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


def _is_hr(user) -> bool:
    return user.role in HR_ROLES


async def _resolve_employees(session, ids: list[int], company_id: int) -> list[User]:
    """Resolve employee IDs but only if they belong to the given company."""
    if not ids:
        return []
    # ✅ Filter by company_id to prevent cross-tenant assignment
    result = await session.execute(
        select(User).where(
            User.id.in_(ids),
            User.company_id == company_id,
        )
    )
    return list(result.scalars().all())


@router.get("", response_model=list[EventRead])
async def list_events(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅ Forces company context
):
    """
    HR sees every event in their company.
    Employees see only the events they are assigned to (within their company).
    """
    if _is_hr(current_user):
        # ✅ ALWAYS filter by company_id
        stmt = (
            select(Event)
            .where(Event.company_id == company.id)
            .order_by(Event.event_date.desc())
        )
    else:
        stmt = (
            select(Event)
            .where(Event.company_id == company.id)  # ✅ Always filter by company
            .join(event_employees, event_employees.c.event_id == Event.id)
            .where(event_employees.c.user_id == current_user.id)
            .order_by(Event.event_date.desc())
        )

    result = await session.execute(stmt)
    return list(result.scalars().unique().all())


@router.post("", response_model=EventRead, status_code=status.HTTP_201_CREATED)
async def create_event(
    payload: EventCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅ Forces company context
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can create events")

    # ✅ Only allow employees from the SAME company to be assigned
    employees = await _resolve_employees(session, payload.employee_ids, company.id)

    event = Event(
        name=payload.name,
        event_date=payload.event_date,
        description=payload.description,
        company_id=company.id,  # ✅ Auto-assign to active company
    )
    event.assigned_employees = employees

    session.add(event)
    await session.flush()

    if employees:
        await notify_many(
            session,
            user_ids=[u.id for u in employees],
            type_=NotificationType.new_event,
            title=f"New Event: {event.name}",
            body=(
                f"Scheduled for {event.event_date}"
                + (f" — {event.description[:100]}" if event.description else "")
            ),
            link="/employee/events",
            related_id=event.id,
            actor_id=current_user.id,
        )

    await session.commit()
    await session.refresh(event)
    return event


@router.put("/{event_id}", response_model=EventRead)
async def update_event(
    event_id: int,
    payload: EventUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅ Forces company context
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can update events")

    # ✅ Fetch event ONLY if it belongs to this company
    result = await session.execute(
        select(Event).where(Event.id == event_id, Event.company_id == company.id)
    )
    event = result.scalar_one_or_none()
    if not event:
        raise NotFoundError("Event not found in your company")

    data = payload.model_dump(exclude_unset=True, by_alias=False)

    if "name" in data:
        event.name = data["name"]
    if "event_date" in data:
        event.event_date = data["event_date"]
    if "description" in data:
        event.description = data["description"]

    if "employee_ids" in data and data["employee_ids"] is not None:
        # ✅ Only resolve employees from the same company
        event.assigned_employees = await _resolve_employees(
            session, data["employee_ids"], company.id
        )

    await session.commit()
    await session.refresh(event)
    return event


@router.delete("/{event_id}")
async def delete_event(
    event_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,  # ✅ Forces company context
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can delete events")

    # ✅ Fetch event ONLY if it belongs to this company
    result = await session.execute(
        select(Event).where(Event.id == event_id, Event.company_id == company.id)
    )
    event = result.scalar_one_or_none()
    if not event:
        raise NotFoundError("Event not found in your company")

    await session.delete(event)
    await session.commit()
    return {"success": True, "message": "Event deleted"}