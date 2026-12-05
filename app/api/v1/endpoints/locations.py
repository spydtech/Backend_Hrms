from datetime import datetime, timedelta
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from sqlalchemy import delete, select

from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.core.config import settings
from app.models.attendance import Attendance
from app.models.employee_location import (
    EmployeeLocationConsent,
    EmployeeLocationOutbox,
    EmployeeLocationSample,
)
from app.models.user import User, UserRole
from app.schemas.employee_location import LocationConsentUpdate, LocationSampleCreate

router = APIRouter(prefix="/locations", tags=["employee locations"])
HR_ROLES = (
    UserRole.super_admin,
    UserRole.company_admin,
    UserRole.hr,
    UserRole.hr_admin,
    UserRole.admin,
)


@router.get("/consent")
async def get_location_consent(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    consent = await session.get(EmployeeLocationConsent, current_user.id)
    enabled = bool(consent and consent.company_id == company.id and consent.enabled)
    return {"enabled": enabled, "consented_at": consent.consented_at if enabled else None}


@router.put("/consent")
async def update_location_consent(
    payload: LocationConsentUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    consent = await session.get(EmployeeLocationConsent, current_user.id)
    previous_company_id = consent.company_id if consent else None
    now = datetime.utcnow()
    if consent:
        consent.company_id = company.id
        consent.enabled = payload.enabled
        consent.consented_at = now if payload.enabled else None
    else:
        consent = EmployeeLocationConsent(
            user_id=current_user.id,
            company_id=company.id,
            enabled=payload.enabled,
            consented_at=now if payload.enabled else None,
        )
        session.add(consent)

    if not payload.enabled or previous_company_id not in (None, company.id):
        await session.execute(
            delete(EmployeeLocationSample).where(
                EmployeeLocationSample.user_id == current_user.id,
            )
        )
        await session.execute(
            delete(EmployeeLocationOutbox).where(
                EmployeeLocationOutbox.user_id == current_user.id,
            )
        )

    await session.commit()
    return {"enabled": consent.enabled, "consented_at": consent.consented_at}


@router.post("/samples", status_code=202)
async def submit_location_sample(
    payload: LocationSampleCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    consent = await session.get(EmployeeLocationConsent, current_user.id)
    if not consent or consent.company_id != company.id or not consent.enabled:
        raise HTTPException(status_code=403, detail="Location sharing consent is required")

    attendance_result = await session.execute(
        select(Attendance)
        .where(
            Attendance.user_id == current_user.id,
            Attendance.company_id == company.id,
            Attendance.punch_in.is_not(None),
            Attendance.punch_out.is_(None),
        )
        .order_by(Attendance.punch_in.desc())
        .limit(1)
    )
    attendance = attendance_result.scalar_one_or_none()
    if not attendance:
        raise HTTPException(
            status_code=409,
            detail="Location can only be shared while a server-recorded attendance shift is active",
        )

    now = datetime.utcnow()
    sample = await session.get(EmployeeLocationSample, current_user.id)
    if sample:
        sample.company_id = company.id
        sample.attendance_id = attendance.id
        sample.latitude = payload.latitude
        sample.longitude = payload.longitude
        sample.accuracy_m = payload.accuracy_m
        sample.captured_at = now
    else:
        sample = EmployeeLocationSample(
            user_id=current_user.id,
            company_id=company.id,
            attendance_id=attendance.id,
            latitude=payload.latitude,
            longitude=payload.longitude,
            accuracy_m=payload.accuracy_m,
            captured_at=now,
        )
        session.add(sample)

    kafka_configured = bool(settings.KAFKA_BOOTSTRAP_SERVERS)
    if kafka_configured:
        event_id = str(uuid4())
        session.add(
            EmployeeLocationOutbox(
                event_id=event_id,
                company_id=company.id,
                user_id=current_user.id,
                attendance_id=attendance.id,
                payload={
                    "event": "employee.location.updated",
                    "event_id": event_id,
                    "company_id": company.id,
                    "user_id": current_user.id,
                    "attendance_id": attendance.id,
                    "latitude": payload.latitude,
                    "longitude": payload.longitude,
                    "accuracy_m": payload.accuracy_m,
                    "captured_at": now.isoformat(),
                },
            )
        )

    await session.commit()
    return {
        "captured_at": now,
        "event_status": "queued" if kafka_configured else "kafka_not_configured",
    }


@router.get("/current")
async def list_current_employee_locations(
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if current_user.role not in HR_ROLES:
        raise HTTPException(status_code=403, detail="Only HR can view employee locations")

    cutoff = datetime.utcnow() - timedelta(minutes=75)
    result = await session.execute(
        select(EmployeeLocationSample, User.name, User.employee_id)
        .join(User, User.id == EmployeeLocationSample.user_id)
        .join(
            Attendance,
            Attendance.id == EmployeeLocationSample.attendance_id,
        )
        .join(
            EmployeeLocationConsent,
            EmployeeLocationConsent.user_id == EmployeeLocationSample.user_id,
        )
        .where(
            EmployeeLocationSample.company_id == company.id,
            EmployeeLocationSample.captured_at >= cutoff,
            Attendance.punch_out.is_(None),
            EmployeeLocationConsent.company_id == company.id,
            EmployeeLocationConsent.enabled.is_(True),
            User.company_id == company.id,
            User.is_active.is_(True),
        )
        .order_by(EmployeeLocationSample.captured_at.desc())
    )
    return [
        {
            "user_id": sample.user_id,
            "employee_id": employee_id,
            "name": name,
            "latitude": sample.latitude,
            "longitude": sample.longitude,
            "accuracy_m": sample.accuracy_m,
            "captured_at": sample.captured_at,
        }
        for sample, name, employee_id in result.all()
    ]


@router.get("/kafka-status")
async def get_location_kafka_status(
    current_user: CurrentUser,
):
    if current_user.role not in HR_ROLES:
        raise HTTPException(status_code=403, detail="Only HR can view location event status")
    from app.services.location_event_service import location_event_publisher

    return {
        "configured": bool(settings.KAFKA_BOOTSTRAP_SERVERS),
        "topic": settings.KAFKA_LOCATION_TOPIC,
        "publisher_started": location_event_publisher.started,
    }
