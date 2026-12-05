"""Pure attendance computation — reusable by payroll (LOP) and endpoints."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from decimal import Decimal

# Default shift if no WorkShift configured
DEFAULT_SHIFT_START = time(9, 0)
DEFAULT_SHIFT_END = time(18, 0)
DEFAULT_BREAK_MINUTES = 60
DEFAULT_GRACE_MINUTES = 15


def _combine(day: date, t: time) -> datetime:
    return datetime.combine(day, t)


def _shift_times(shift) -> tuple[time, time]:
    if shift and shift.full_day_in and shift.full_day_out:
        try:
            sh, sm = map(int, shift.full_day_in.split(":")[:2])
            eh, em = map(int, shift.full_day_out.split(":")[:2])
            return time(sh, sm), time(eh, em)
        except (ValueError, AttributeError):
            pass
    return DEFAULT_SHIFT_START, DEFAULT_SHIFT_END


def compute_attendance_metrics(
    punch_in: datetime | None,
    punch_out: datetime | None,
    shift=None,
    break_seconds: int = 0,
    grace_minutes: int = DEFAULT_GRACE_MINUTES,
) -> dict:
    """
    Returns:
      production_h/m/s, break_h/m/s, working_h/m/s, overtime_hours,
      is_late, late_by_minutes, early_exit_minutes, shift_name
    """
    out = {
        "production_hours": 0, "production_minutes": 0, "production_seconds": 0,
        "break_hours": 0, "break_minutes": 0, "break_seconds": 0,
        "working_hours": 0, "working_minutes": 0, "working_seconds": 0,
        "overtime": 0,
        "is_late": False, "late_by_minutes": 0, "early_exit_minutes": 0,
        "shift_name": shift.shift_name if shift else "Default Shift",
    }

    if not punch_in:
        return out

    shift_start, shift_end = _shift_times(shift)

    # ---- Late arrival (works even without punch-out) ----
    expected_in = _combine(punch_in.date(), shift_start)
    if shift_end < shift_start:  # night shift → shift end is next day
        expected_out = _combine(punch_in.date() + timedelta(days=1), shift_end)
    else:
        expected_out = _combine(punch_in.date(), shift_end)

    if punch_in > expected_in:
        late = int((punch_in - expected_in).total_seconds() // 60)
        if late > grace_minutes:
            out["is_late"] = True
            out["late_by_minutes"] = late

    if not punch_out:
        return out

    if punch_out < punch_in:
        return out  # invalid, caller should reject

    # ---- Production ----
    prod_secs = int((punch_out - punch_in).total_seconds())
    out["production_hours"] = prod_secs // 3600
    out["production_minutes"] = (prod_secs % 3600) // 60
    out["production_seconds"] = prod_secs % 60

    # ---- Break ----
    out["break_hours"] = break_seconds // 3600
    out["break_minutes"] = (break_seconds % 3600) // 60
    out["break_seconds"] = break_seconds % 60

    # ---- Working ----
    work_secs = max(0, prod_secs - break_seconds)
    out["working_hours"] = work_secs // 3600
    out["working_minutes"] = (work_secs % 3600) // 60
    out["working_seconds"] = work_secs % 60

    # ---- Overtime: anything beyond shift end (in seconds, then whole hours) ----
    if punch_out > expected_out:
        ot_secs = int((punch_out - expected_out).total_seconds())
        # Subtract any break taken after shift end? Keep simple: only count OT hours.
        out["overtime"] = ot_secs // 3600

    # ---- Early exit ----
    if punch_out < expected_out:
        out["early_exit_minutes"] = int((expected_out - punch_out).total_seconds() // 60)

    return out


def has_overlap(
    existing: list,  # list[Attendance]
    punch_in: datetime | None,
    punch_out: datetime | None,
    same_day_only: bool = True,
) -> bool:
    """Reject overlapping punches for the same user."""
    if not punch_in:
        return False
    for a in existing:
        if not a.punch_in:
            continue
        if same_day_only and a.punch_in.date() != punch_in.date():
            continue
        a_out = a.punch_out or datetime.max
        if punch_out and punch_out <= a.punch_in:
            continue
        if a_out <= punch_in:
            continue
        return True
    return False