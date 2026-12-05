"""Leave balance with carry-forward + accrual + weekend/holiday exclusion."""
from __future__ import annotations

from datetime import date
from decimal import Decimal

from app.models.leave import LeaveApplication, LeaveStatus, LeaveType, LeaveTypeName


def count_leave_days(
    from_d: date,
    to_d: date,
    *,
    include_weekends: bool = False,
    include_holidays: bool = False,
    holidays: set[date] | None = None,
) -> float:
    """Count days between dates with configurable weekend/holiday exclusion."""
    holidays = holidays or set()
    total = 0
    d = from_d
    while d <= to_d:
        if not include_weekends and d.weekday() >= 5:
            d += date.resolution
            continue
        if not include_holidays and d in holidays:
            d += date.resolution
            continue
        total += 1
        d += date.resolution
    return float(total)


def compute_balance(
    user,
    apps: list[LeaveApplication],
    types: list[LeaveType],
    *,
    year_start: date | None = None,
) -> dict:
    """
    Returns a dict shaped like LeaveBalanceRead.
    Uses LeaveType config for allocations, carry-forward, and accrual.
    """
    year_start = year_start or date(date.today().year, 1, 1)

    types_by_name = {t.name: t for t in types if t.is_active}

    used: dict[LeaveTypeName, float] = {}
    pending: dict[LeaveTypeName, float] = {}
    rejected: dict[LeaveTypeName, float] = {}

    for a in apps:
        if a.from_date < year_start:
            continue  # out of current FY
        days = float(a.total_days or 0)
        if a.status == LeaveStatus.approved:
            used[a.leave_type] = used.get(a.leave_type, 0) + days
        elif a.status == LeaveStatus.pending:
            pending[a.leave_type] = pending.get(a.leave_type, 0) + days
        elif a.status == LeaveStatus.rejected:
            rejected[a.leave_type] = rejected.get(a.leave_type, 0) + days

    def _alloc(name: LeaveTypeName) -> float:
        t = types_by_name.get(name)
        return float(t.leaves_per_year) if t else 0.0

    def _carry(name: LeaveTypeName) -> float:
        # Carry-forward from previous year — requires prior-year query.
        # Hook point: pass `prev_used` dict if you compute it upstream.
        return 0.0

    def _accrued(name: LeaveTypeName) -> float:
        t = types_by_name.get(name)
        if not t or not t.accrual_enabled:
            return 0.0
        # Monthly accrual: (months elapsed this year / 12) * annual
        months = (date.today().month - 1) + (date.today().day / 30.0)
        return float(t.leaves_per_year) * min(1.0, months / 12.0)

    def _available(name: LeaveTypeName) -> float:
        t = types_by_name.get(name)
        annual = _alloc(name)
        carry = _carry(name)
        accrued = _accrued(name) if (t and t.accrual_enabled) else annual
        u = used.get(name, 0.0)
        p = pending.get(name, 0.0)
        if t and not t.negative_leaves_allowed:
            return max(0.0, accrued + carry - u - p)
        return accrued + carry - u - p

    casual = _available(LeaveTypeName.casual)
    sick = _available(LeaveTypeName.sick)
    earned = _available(LeaveTypeName.earned)

    return {
        "employeeId": user.employee_id,
        "employeeName": user.name,
        "casual": casual,
        "sick": sick,
        "earned": earned,
        "compOff": 0,
        "casualAllocated": _alloc(LeaveTypeName.casual),
        "casualUsed": used.get(LeaveTypeName.casual, 0.0),
        "casualPending": pending.get(LeaveTypeName.casual, 0.0),
        "casualRejected": rejected.get(LeaveTypeName.casual, 0.0),
        "sickAllocated": _alloc(LeaveTypeName.sick),
        "sickUsed": used.get(LeaveTypeName.sick, 0.0),
        "sickPending": pending.get(LeaveTypeName.sick, 0.0),
        "sickRejected": rejected.get(LeaveTypeName.sick, 0.0),
        "earnedAllocated": _alloc(LeaveTypeName.earned),
        "earnedUsed": used.get(LeaveTypeName.earned, 0.0),
        "earnedPending": pending.get(LeaveTypeName.earned, 0.0),
        "earnedRejected": rejected.get(LeaveTypeName.earned, 0.0),
        "totalAllocated": _alloc(LeaveTypeName.casual) + _alloc(LeaveTypeName.sick) + _alloc(LeaveTypeName.earned),
        "totalUsed": sum(used.values()),
        "totalPending": sum(pending.values()),
        "totalRejected": sum(rejected.values()),
    }