# from datetime import datetime

# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession
# from app.models.attendance import Attendance
# from app.models.user import UserRole
# from app.schemas.attendance import (
#     AttendanceCreate,
#     AttendanceRead,
#     attendance_to_response,
# )

# router = APIRouter(prefix="/attendance", tags=["attendance"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _parse_dt(s: str | None):
#     if not s:
#         return None
#     s = s.strip()
#     try:
#         dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
#         return dt.replace(tzinfo=None)
#     except ValueError:
#         pass
#     for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
#         try:
#             return datetime.strptime(s, fmt)
#         except ValueError:
#             continue
#     return None


# @router.get("", response_model=list[AttendanceRead])
# async def list_attendance(session: DbSession, current_user: CurrentUser):
#     """HR sees all; employee sees only their own."""
#     stmt = select(Attendance).order_by(Attendance.punch_in.desc())
#     if current_user.role not in HR_ROLES:
#         stmt = stmt.where(Attendance.employee_id == current_user.employee_id)
#     result = await session.execute(stmt)
#     return [attendance_to_response(a) for a in result.scalars().all()]


# @router.post("", response_model=AttendanceRead, status_code=status.HTTP_201_CREATED)
# async def create_attendance(
#     payload: AttendanceCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     record = Attendance(
#         user_id=current_user.id,
#         employee_id=payload.employeeId or current_user.employee_id,
#         employee_name=payload.employeeName or current_user.name,
#         punch_in=_parse_dt(payload.punchIn),
#         punch_out=_parse_dt(payload.punchOut),
#         production_hours=payload.productionHours,
#         production_minutes=payload.productionMinutes,
#         production_seconds=payload.productionSeconds,
#         break_hours=payload.breakHours,
#         break_minutes=payload.breakMinutes,
#         break_seconds=payload.breakSeconds,
#         working_hours=payload.workingHours,
#         working_minutes=payload.workingMinutes,
#         working_seconds=payload.workingSeconds,
#         overtime=payload.overtime,
#     )
#     session.add(record)
#     await session.commit()
#     await session.refresh(record)
#     return attendance_to_response(record)






# from datetime import datetime

# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅ Import CurrentCompany
# from app.models.attendance import Attendance
# from app.models.user import UserRole
# from app.schemas.attendance import (
#     AttendanceCreate,
#     AttendanceRead,
#     attendance_to_response,
# )

# router = APIRouter(prefix="/attendance", tags=["attendance"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _parse_dt(s: str | None):
#     if not s:
#         return None
#     s = s.strip()
#     try:
#         dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
#         return dt.replace(tzinfo=None)
#     except ValueError:
#         pass
#     for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
#         try:
#             return datetime.strptime(s, fmt)
#         except ValueError:
#             continue
#     return None


# @router.get("", response_model=list[AttendanceRead])
# async def list_attendance(
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅ Forces company context
# ):
#     """HR sees all records for their company; employee sees only their own."""
#     # ✅ ALWAYS filter by company_id first
#     stmt = (
#         select(Attendance)
#         .where(Attendance.company_id == company.id)
#         .order_by(Attendance.punch_in.desc())
#     )

#     # Employees only see their own attendance
#     if current_user.role not in HR_ROLES:
#         stmt = stmt.where(Attendance.employee_id == current_user.employee_id)

#     result = await session.execute(stmt)
#     return [attendance_to_response(a) for a in result.scalars().all()]


# @router.post("", response_model=AttendanceRead, status_code=status.HTTP_201_CREATED)
# async def create_attendance(
#     payload: AttendanceCreate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅ Forces company context
# ):
#     record = Attendance(
#         user_id=current_user.id,
#         company_id=company.id,  # ✅ Auto-assign to the active company
#         employee_id=payload.employeeId or current_user.employee_id,
#         employee_name=payload.employeeName or current_user.name,
#         punch_in=_parse_dt(payload.punchIn),
#         punch_out=_parse_dt(payload.punchOut),
#         production_hours=payload.productionHours,
#         production_minutes=payload.productionMinutes,
#         production_seconds=payload.productionSeconds,
#         break_hours=payload.breakHours,
#         break_minutes=payload.breakMinutes,
#         break_seconds=payload.breakSeconds,
#         working_hours=payload.workingHours,
#         working_minutes=payload.workingMinutes,
#         working_seconds=payload.workingSeconds,
#         overtime=payload.overtime,
#     )
#     session.add(record)
#     await session.commit()
#     await session.refresh(record)
#     return attendance_to_response(record)









# # app/api/v1/attendance.py
# import base64
# import binascii
# import uuid
# from datetime import datetime
# from pathlib import Path

# from fastapi import APIRouter, HTTPException, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession, CurrentCompany
# from app.models.attendance import Attendance
# from app.models.user import UserRole
# from app.schemas.attendance import (
#     AttendanceCreate,
#     AttendanceRead,
#     attendance_to_response,
# )

# router = APIRouter(prefix="/attendance", tags=["attendance"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)

# UPLOAD_DIR = Path("uploads") / "attendance"
# UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# def _parse_dt(s: str | None):
#     if not s:
#         return None
#     s = s.strip()
#     try:
#         dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
#         return dt.replace(tzinfo=None)
#     except ValueError:
#         pass
#     for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
#         try:
#             return datetime.strptime(s, fmt)
#         except ValueError:
#             continue
#     return None


# def _save_data_url_image(data_url: str, prefix: str) -> str:
#     """
#     Accepts "data:image/jpeg;base64,..." and writes decoded bytes to
#     uploads/attendance/<prefix>-<uuid>.jpg. Returns public relative URL.
#     """
#     if not data_url or not data_url.startswith("data:image/"):
#         raise HTTPException(status_code=400, detail="Invalid image data URL")

#     try:
#         header, b64 = data_url.split(",", 1)
#         mime = header.split(";")[0].split(":")[1]          # image/jpeg
#         ext = mime.split("/")[1].replace("jpeg", "jpg")    # jpeg -> jpg
#         raw = base64.b64decode(b64)
#     except (ValueError, binascii.Error):
#         raise HTTPException(status_code=400, detail="Malformed image data")

#     if len(raw) > 5 * 1024 * 1024:
#         raise HTTPException(status_code=413, detail="Image too large (max 5 MB)")

#     filename = f"{prefix}-{uuid.uuid4().hex}.{ext}"
#     (UPLOAD_DIR / filename).write_bytes(raw)

#     return f"/uploads/attendance/{filename}"


# @router.get("", response_model=list[AttendanceRead])
# async def list_attendance(
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     stmt = (
#         select(Attendance)
#         .where(Attendance.company_id == company.id)
#         .order_by(Attendance.punch_in.desc())
#     )

#     if current_user.role not in HR_ROLES:
#         stmt = stmt.where(Attendance.employee_id == current_user.employee_id)

#     result = await session.execute(stmt)
#     return [attendance_to_response(a) for a in result.scalars().all()]


# @router.post("", response_model=AttendanceRead, status_code=status.HTTP_201_CREATED)
# async def create_attendance(
#     payload: AttendanceCreate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     punch_in_photo_url = None
#     punch_out_photo_url = None

#     if payload.punchInPhoto:
#         punch_in_photo_url = _save_data_url_image(payload.punchInPhoto, "in")
#     if payload.punchOutPhoto:
#         punch_out_photo_url = _save_data_url_image(payload.punchOutPhoto, "out")

#     record = Attendance(
#         user_id=current_user.id,
#         company_id=company.id,
#         employee_id=payload.employeeId or current_user.employee_id,
#         employee_name=payload.employeeName or current_user.name,
#         punch_in=_parse_dt(payload.punchIn),
#         punch_out=_parse_dt(payload.punchOut),
#         punch_in_photo=punch_in_photo_url,
#         punch_out_photo=punch_out_photo_url,
#         production_hours=payload.productionHours,
#         production_minutes=payload.productionMinutes,
#         production_seconds=payload.productionSeconds,
#         break_hours=payload.breakHours,
#         break_minutes=payload.breakMinutes,
#         break_seconds=payload.breakSeconds,
#         working_hours=payload.workingHours,
#         working_minutes=payload.workingMinutes,
#         working_seconds=payload.workingSeconds,
#         overtime=payload.overtime,
#     )
#     session.add(record)
#     await session.commit()
#     await session.refresh(record)
#     return attendance_to_response(record)




# # app/api/v1/endpoints/attendance.py
# import base64
# import binascii
# import uuid
# from datetime import datetime
# from pathlib import Path

# from fastapi import APIRouter, HTTPException, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession, CurrentCompany
# from app.models.attendance import Attendance
# from app.models.employee_org import EmployeeOrg
# from app.models.settings import WorkShift
# from app.models.user import UserRole, User
# from app.schemas.attendance import (
#     AttendanceCreate,
#     AttendanceRead,
#     attendance_to_response,
# )

# router = APIRouter(prefix="/attendance", tags=["attendance"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)

# UPLOAD_DIR = Path("uploads") / "attendance"
# UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# def _parse_dt(s: str | None):
#     if not s:
#         return None
#     s = s.strip()
#     try:
#         dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
#         return dt.replace(tzinfo=None)
#     except ValueError:
#         pass
#     for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
#         try:
#             return datetime.strptime(s, fmt)
#         except ValueError:
#             continue
#     return None


# def _save_data_url_image(data_url: str, prefix: str) -> str:
#     if not data_url or not data_url.startswith("data:image/"):
#         raise HTTPException(status_code=400, detail="Invalid image data URL")
#     try:
#         header, b64 = data_url.split(",", 1)
#         mime = header.split(";")[0].split(":")[1]
#         ext = mime.split("/")[1].replace("jpeg", "jpg")
#         raw = base64.b64decode(b64)
#     except (ValueError, binascii.Error):
#         raise HTTPException(status_code=400, detail="Malformed image data")

#     if len(raw) > 5 * 1024 * 1024:
#         raise HTTPException(status_code=413, detail="Image too large (max 5 MB)")

#     filename = f"{prefix}-{uuid.uuid4().hex}.{ext}"
#     (UPLOAD_DIR / filename).write_bytes(raw)
#     return f"/uploads/attendance/{filename}"


# @router.get("", response_model=list[AttendanceRead])
# async def list_attendance(
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     stmt = (
#         select(Attendance)
#         .where(Attendance.company_id == company.id)
#         .order_by(Attendance.punch_in.desc())
#     )
    
#     # ✅ Strict filtering: Employees only see their own records. HR/Admins see all.
#     if current_user.role not in HR_ROLES:
#         stmt = stmt.where(Attendance.user_id == current_user.id)

#     result = await session.execute(stmt)
#     return [attendance_to_response(a) for a in result.scalars().all()]


# @router.post("", response_model=AttendanceRead, status_code=status.HTTP_201_CREATED)
# async def create_attendance(
#     payload: AttendanceCreate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     punch_in_photo_url = None
#     punch_out_photo_url = None

#     if payload.punchInPhoto:
#         punch_in_photo_url = _save_data_url_image(payload.punchInPhoto, "in")
#     if payload.punchOutPhoto:
#         punch_out_photo_url = _save_data_url_image(payload.punchOutPhoto, "out")

#     punch_in_dt = _parse_dt(payload.punchIn)
#     punch_out_dt = _parse_dt(payload.punchOut)

#     # ✅ 1. Fetch the target user (Employee punching for themselves, or HR punching for an employee)
#     target_user_id = current_user.id
#     employee_id = current_user.employee_id
#     employee_name = current_user.name

#     if payload.employeeId and current_user.role in HR_ROLES:
#         user_res = await session.execute(select(User).where(User.employee_id == payload.employeeId))
#         found_user = user_res.scalar_one_or_none()
#         if found_user:
#             target_user_id = found_user.id
#             employee_id = found_user.employee_id
#             employee_name = found_user.name

#     # ✅ 2. Fetch User's Shift Settings
#     shift = None
#     org_res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == target_user_id))
#     org = org_res.scalar_one_or_none()

#     if org and org.shift_id:
#         shift_res = await session.execute(select(WorkShift).where(WorkShift.id == org.shift_id))
#         shift = shift_res.scalar_one_or_none()

#     # ✅ 3. Automate Time Calculations (Backend is the source of truth)
#     is_late = False
#     late_minutes = 0
#     early_exit_minutes = 0
#     shift_name = shift.shift_name if shift else "Default Shift"
    
#     production_hours = 0
#     production_minutes = 0
#     production_seconds = 0
    
#     working_hours = 0
#     working_minutes = 0
#     working_seconds = 0
    
#     overtime = 0

#     if punch_in_dt and punch_out_dt:
#         # Calculate total production seconds
#         prod_secs = max(0, int((punch_out_dt - punch_in_dt).total_seconds()))
        
#         # Calculate break time in seconds (from frontend)
#         break_secs = (payload.breakHours * 3600) + (payload.breakMinutes * 60) + payload.breakSeconds
        
#         # Calculate actual working time
#         work_secs = max(0, prod_secs - break_secs)
        
#         # Convert to H/M/S
#         production_hours = prod_secs // 3600
#         production_minutes = (prod_secs % 3600) // 60
#         production_seconds = prod_secs % 60
        
#         working_hours = work_secs // 3600
#         working_minutes = (work_secs % 3600) // 60
#         working_seconds = work_secs % 60
        
#         # Auto-calculate Overtime (assuming standard 9 hour day)
#         overtime = max(0, (work_secs // 3600) - 9)

#         # Late Arrival & Early Exit Logic
#         if shift:
#             if shift.full_day_in:
#                 try:
#                     shift_start_h, shift_start_m = map(int, shift.full_day_in.split(":")[:2])
#                     expected_in = punch_in_dt.replace(hour=shift_start_h, minute=shift_start_m, second=0, microsecond=0)
#                     if punch_in_dt > expected_in:
#                         late_minutes = int((punch_in_dt - expected_in).total_seconds() / 60)
#                         is_late = late_minutes > 15 # 15 min grace period
#                 except ValueError:
#                     pass
            
#             if shift.full_day_out:
#                 try:
#                     shift_end_h, shift_end_m = map(int, shift.full_day_out.split(":")[:2])
#                     expected_out = punch_out_dt.replace(hour=shift_end_h, minute=shift_end_m, second=0, microsecond=0)
#                     if punch_out_dt < expected_out:
#                         early_exit_minutes = int((expected_out - punch_out_dt).total_seconds() / 60)
#                 except ValueError:
#                     pass

#     # ✅ 4. Create Record
#     record = Attendance(
#         user_id=target_user_id,
#         company_id=company.id,
#         employee_id=employee_id,
#         employee_name=employee_name,
#         punch_in=punch_in_dt,
#         punch_out=punch_out_dt,
#         punch_in_photo=punch_in_photo_url,
#         punch_out_photo=punch_out_photo_url,
#         production_hours=production_hours,
#         production_minutes=production_minutes,
#         production_seconds=production_seconds,
#         break_hours=payload.breakHours,
#         break_minutes=payload.breakMinutes,
#         break_seconds=payload.breakSeconds,
#         working_hours=working_hours,
#         working_minutes=working_minutes,
#         working_seconds=working_seconds,
#         overtime=overtime,
#         is_late=is_late,
#         late_by_minutes=late_minutes,
#         early_exit_minutes=early_exit_minutes,
#         shift_name=shift_name,
#     )
#     session.add(record)
#     await session.commit()
#     await session.refresh(record)
#     return attendance_to_response(record)








# app/api/v1/endpoints/attendance.py
import base64
import base64
import binascii
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import delete, select

from app.api.deps import CurrentUser, DbSession, CurrentCompany
from app.models.attendance import Attendance
from app.models.employee_location import EmployeeLocationOutbox, EmployeeLocationSample
from app.models.employee_org import EmployeeOrg
from app.models.settings import WorkShift
from app.models.user import UserRole, User
from app.schemas.attendance import AttendanceCreate, AttendanceRead, attendance_to_response
from app.services.attendance_service import compute_attendance_metrics, has_overlap

router = APIRouter(prefix="/attendance", tags=["attendance"])
HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)

UPLOAD_DIR = Path("uploads") / "attendance"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _parse_dt(s: str | None):
    if not s:
        return None
    s = s.strip()
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def _save_data_url_image(data_url: str, prefix: str) -> str:
    if not data_url or not data_url.startswith("data:image/"):
        raise HTTPException(status_code=400, detail="Invalid image data URL")
    try:
        header, b64 = data_url.split(",", 1)
        mime = header.split(";")[0].split(":")[1]
        ext = mime.split("/")[1].replace("jpeg", "jpg")
        raw = base64.b64decode(b64)
    except (ValueError, binascii.Error):
        raise HTTPException(status_code=400, detail="Malformed image data")
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image too large (max 5 MB)")
    filename = f"{prefix}-{uuid.uuid4().hex}.{ext}"
    (UPLOAD_DIR / filename).write_bytes(raw)
    return f"/uploads/attendance/{filename}"


@router.get("", response_model=list[AttendanceRead])
async def list_attendance(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    stmt = (
        select(Attendance)
        .where(Attendance.company_id == company.id)
        .order_by(Attendance.punch_in.desc())
    )
    if current_user.role not in HR_ROLES:
        stmt = stmt.where(Attendance.user_id == current_user.id)
    result = await session.execute(stmt)
    return [attendance_to_response(a) for a in result.scalars().all()]


@router.post("", response_model=AttendanceRead, status_code=status.HTTP_201_CREATED)
async def create_attendance(payload: AttendanceCreate, session: DbSession,
                            current_user: CurrentUser, company: CurrentCompany):
    punch_in_dt = _parse_dt(payload.punchIn)
    punch_out_dt = _parse_dt(payload.punchOut)
    if punch_in_dt and punch_out_dt and punch_out_dt < punch_in_dt:
        raise HTTPException(status_code=400, detail="punchOut cannot be before punchIn")

    # Save photos only after validation
    punch_in_photo_url = _save_data_url_image(payload.punchInPhoto, "in") if payload.punchInPhoto else None
    punch_out_photo_url = _save_data_url_image(payload.punchOutPhoto, "out") if payload.punchOutPhoto else None

    # ---- Resolve target user (company-scoped) ----
    target_user_id = current_user.id
    employee_id = current_user.employee_id
    employee_name = current_user.name
    if payload.employeeId and current_user.role in HR_ROLES:
        user_res = await session.execute(
            select(User).where(
                User.employee_id == payload.employeeId,
                User.company_id == company.id,
            )
        )
        found = user_res.scalar_one_or_none()
        if not found:
            raise HTTPException(status_code=404, detail="Employee not found in your company")
        target_user_id = found.id
        employee_id = found.employee_id
        employee_name = found.name

    # ---- Overlap check ----
    existing_res = await session.execute(
        select(Attendance).where(
            Attendance.user_id == target_user_id,
            Attendance.company_id == company.id,
        )
    )
    if has_overlap(list(existing_res.scalars().all()), punch_in_dt, punch_out_dt):
        raise HTTPException(status_code=409, detail="Overlapping attendance record exists for this day")

    # ---- Shift ----
    shift = None
    org_res = await session.execute(
        select(EmployeeOrg).where(
            EmployeeOrg.user_id == target_user_id,
            EmployeeOrg.company_id == company.id,
        )
    )
    org = org_res.scalar_one_or_none()
    if org and org.shift_id:
        shift = await session.get(WorkShift, org.shift_id)

    break_seconds = payload.breakHours * 3600 + payload.breakMinutes * 60 + payload.breakSeconds
    metrics = compute_attendance_metrics(punch_in_dt, punch_out_dt, shift, break_seconds)

    record = Attendance(
        user_id=target_user_id,
        company_id=company.id,
        employee_id=employee_id,
        employee_name=employee_name,
        punch_in=punch_in_dt,
        punch_out=punch_out_dt,
        punch_in_photo=punch_in_photo_url,
        punch_out_photo=punch_out_photo_url,
        **{k: metrics[k] for k in (
            "production_hours", "production_minutes", "production_seconds",
            "break_hours", "break_minutes", "break_seconds",
            "working_hours", "working_minutes", "working_seconds",
            "overtime", "is_late", "late_by_minutes", "early_exit_minutes", "shift_name",
        )},
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)
    return attendance_to_response(record)


@router.patch("/{attendance_id}", response_model=AttendanceRead)
async def complete_attendance(
    attendance_id: int,
    payload: AttendanceCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    result = await session.execute(
        select(Attendance).where(
            Attendance.id == attendance_id,
            Attendance.user_id == current_user.id,
            Attendance.company_id == company.id,
        )
    )
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    if record.punch_out:
        raise HTTPException(status_code=409, detail="Attendance is already punched out")

    punch_out_dt = _parse_dt(payload.punchOut)
    if not punch_out_dt:
        raise HTTPException(status_code=400, detail="A valid punchOut time is required")
    if record.punch_in and punch_out_dt < record.punch_in:
        raise HTTPException(status_code=400, detail="punchOut cannot be before punchIn")

    punch_out_photo_url = (
        _save_data_url_image(payload.punchOutPhoto, "out")
        if payload.punchOutPhoto else None
    )
    break_seconds = payload.breakHours * 3600 + payload.breakMinutes * 60 + payload.breakSeconds

    shift = None
    org_res = await session.execute(
        select(EmployeeOrg).where(
            EmployeeOrg.user_id == current_user.id,
            EmployeeOrg.company_id == company.id,
        )
    )
    org = org_res.scalar_one_or_none()
    if org and org.shift_id:
        shift = await session.get(WorkShift, org.shift_id)

    metrics = compute_attendance_metrics(record.punch_in, punch_out_dt, shift, break_seconds)
    record.punch_out = punch_out_dt
    record.punch_out_photo = punch_out_photo_url
    for key in (
        "production_hours", "production_minutes", "production_seconds",
        "break_hours", "break_minutes", "break_seconds",
        "working_hours", "working_minutes", "working_seconds",
        "overtime", "is_late", "late_by_minutes", "early_exit_minutes", "shift_name",
    ):
        setattr(record, key, metrics[key])

    await session.execute(
        delete(EmployeeLocationSample).where(
            EmployeeLocationSample.user_id == current_user.id,
            EmployeeLocationSample.company_id == company.id,
            EmployeeLocationSample.attendance_id == record.id,
        )
    )
    await session.execute(
        delete(EmployeeLocationOutbox).where(
            EmployeeLocationOutbox.user_id == current_user.id,
            EmployeeLocationOutbox.company_id == company.id,
            EmployeeLocationOutbox.attendance_id == record.id,
        )
    )
    await session.commit()
    await session.refresh(record)
    return attendance_to_response(record)