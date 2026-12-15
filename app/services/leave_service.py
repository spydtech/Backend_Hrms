"""Calendar-year leave balances and policy-aware day counting."""
from __future__ import annotations

from datetime import date
from decimal import Decimal

from app.exceptions import ConflictError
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
    as_of: date | None = None,
) -> dict:
    """
    Returns a dict shaped like LeaveBalanceRead.
    Uses calendar-year allocations and credits at the start of each accrual period.
    """
    as_of = as_of or date.today()
    year_start = date(as_of.year, 1, 1)
    year_end = date(as_of.year, 12, 31)

    types_by_name = {t.name: t for t in types if t.is_active}

    used: dict[LeaveTypeName, float] = {}
    pending: dict[LeaveTypeName, float] = {}
    rejected: dict[LeaveTypeName, float] = {}

    for a in apps:
        if a.leave_type not in types_by_name:
            continue
        if a.to_date < year_start or a.from_date > year_end:
            continue
        if a.status == LeaveStatus.cancelled:
            continue
        if a.from_date < year_start or a.to_date > year_end:
            raise ConflictError(
                "A leave request spans calendar years; its balance cannot be calculated safely. Contact HR."
            )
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

    def _accrued(name: LeaveTypeName) -> float:
        t = types_by_name.get(name)
        if not t:
            return 0.0
        if not t.accrual_enabled:
            return _alloc(name)
        periods = {"monthly": 1, "quarterly": 3, "half-yearly": 6, "yearly": 12}
        frequency = (t.accrual_frequency or "monthly").strip().lower()
        if frequency not in periods:
            raise ConflictError(f"Unsupported accrual frequency for {t.display_name}: {frequency}")
        period_months = periods[frequency]
        credited_months = min(12, ((as_of.month - 1) // period_months + 1) * period_months)
        amount = Decimal(str(t.leaves_per_year)) * Decimal(credited_months) / Decimal(12)
        return float(amount.quantize(Decimal("0.01")))

    def _available(name: LeaveTypeName) -> float:
        t = types_by_name.get(name)
        accrued = _accrued(name)
        u = used.get(name, 0.0)
        p = pending.get(name, 0.0)
        if t and not t.negative_leaves_allowed:
            return round(max(0.0, accrued - u - p), 2)
        return round(accrued - u - p, 2)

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
        "casualAccrued": _accrued(LeaveTypeName.casual),
        "casualUsed": used.get(LeaveTypeName.casual, 0.0),
        "casualPending": pending.get(LeaveTypeName.casual, 0.0),
        "casualRejected": rejected.get(LeaveTypeName.casual, 0.0),
        "sickAllocated": _alloc(LeaveTypeName.sick),
        "sickAccrued": _accrued(LeaveTypeName.sick),
        "sickUsed": used.get(LeaveTypeName.sick, 0.0),
        "sickPending": pending.get(LeaveTypeName.sick, 0.0),
        "sickRejected": rejected.get(LeaveTypeName.sick, 0.0),
        "earnedAllocated": _alloc(LeaveTypeName.earned),
        "earnedAccrued": _accrued(LeaveTypeName.earned),
        "earnedUsed": used.get(LeaveTypeName.earned, 0.0),
        "earnedPending": pending.get(LeaveTypeName.earned, 0.0),
        "earnedRejected": rejected.get(LeaveTypeName.earned, 0.0),
        "totalAllocated": _alloc(LeaveTypeName.casual) + _alloc(LeaveTypeName.sick) + _alloc(LeaveTypeName.earned),
        "totalUsed": sum(used.values()),
        "totalPending": sum(pending.values()),
        "totalRejected": sum(rejected.values()),
    }