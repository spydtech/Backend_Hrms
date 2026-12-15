from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.api.v1.endpoints import leaves
from app.exceptions import ConflictError
from app.models.leave import LeaveStatus, LeaveTypeName
from app.schemas.leave import LeaveApplicationCreate, LeaveBalanceRead
from app.services.leave_service import compute_balance, count_leave_days


def leave_type(**changes):
    values = dict(name=LeaveTypeName.casual, display_name="Casual", is_active=True,
                  leaves_per_year=12, accrual_enabled=True, accrual_frequency="monthly",
                  negative_leaves_allowed=False, weekends_between_leave=False,
                  holidays_between_leave=False, backdated_allowed=True, backdated_up_to_days=365,
                  future_dated_allowed=True, continuous_leaves_allowed=10, max_leaves_per_month=0)
    values.update(changes)
    return SimpleNamespace(**values)


def application(start, status, days=1, end=None):
    return SimpleNamespace(from_date=start, to_date=end or start, total_days=days,
                           status=status, leave_type=LeaveTypeName.casual)


USER = SimpleNamespace(id=1, company_id=7, employee_id="E1", name="Employee")


def test_year_scope_pending_and_rejected():
    apps = [
        application(date(2025, 6, 1), LeaveStatus.approved, 10),
        application(date(2026, 1, 5), LeaveStatus.approved, 1),
        application(date(2026, 2, 5), LeaveStatus.pending, 0.5),
        application(date(2026, 2, 6), LeaveStatus.rejected, 2),
        application(date(2027, 1, 5), LeaveStatus.approved, 8),
    ]
    result = compute_balance(USER, apps, [leave_type()], as_of=date(2026, 3, 1))
    assert (result["casualAccrued"], result["casual"], result["casualUsed"],
            result["casualPending"], result["casualRejected"]) == (3, 1.5, 1, 0.5, 2)
    assert LeaveBalanceRead(**result).casualAccrued == 3


@pytest.mark.parametrize(("frequency", "month", "expected"), [
    ("monthly", 2, 2), ("quarterly", 4, 6),
    ("half-yearly", 2, 6), ("yearly", 2, 12),
])
def test_accrual_frequencies(frequency, month, expected):
    result = compute_balance(USER, [], [leave_type(accrual_frequency=frequency)],
                             as_of=date(2026, month, 1))
    assert result["casual"] == expected


def test_spanning_years_not_silently_misallocated():
    app = application(date(2025, 12, 31), LeaveStatus.approved, 2, date(2026, 1, 1))
    with pytest.raises(ConflictError):
        compute_balance(USER, [app], [leave_type()], as_of=date(2026, 2, 1))


def test_unrelated_type_cross_year_does_not_block_this_balance():
    app = application(date(2025, 12, 31), LeaveStatus.approved, 2, date(2026, 1, 1))
    app.leave_type = LeaveTypeName.sick
    result = compute_balance(USER, [app], [leave_type()], as_of=date(2026, 2, 1))
    assert result["casual"] == 2


def test_holidays_and_weekends_excluded():
    assert count_leave_days(date(2026, 1, 2), date(2026, 1, 6),
                            holidays={date(2026, 1, 5)}) == 2


class Result:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value

    def scalars(self):
        return self

    def first(self):
        return self.value[0] if self.value else None

    def all(self):
        return self.value


@pytest.mark.asyncio
async def test_apply_uses_same_accrued_balance_not_all_time_annual_quota():
    today = date.today()
    start = date(today.year, 1, 1)
    kind = leave_type(weekends_between_leave=True)
    already_used = application(start, LeaveStatus.approved, today.month)
    session = AsyncMock()
    session.execute.side_effect = [
        Result(None), Result(kind), Result([]), Result([]), Result([]), Result([already_used])
    ]
    session.add = MagicMock()
    payload = LeaveApplicationCreate(leave_type="casual", from_date=today, to_date=today)
    with pytest.raises(ConflictError, match="Insufficient"):
        await leaves.apply_leave(payload, session, USER, SimpleNamespace(id=7))
    session.add.assert_not_called()


@pytest.mark.asyncio
async def test_apply_rejects_cross_year_before_database_access():
    session = AsyncMock()
    payload = LeaveApplicationCreate(leave_type="casual", from_date=date(2026, 12, 31),
                                     to_date=date(2027, 1, 1))
    with pytest.raises(ConflictError, match="separate"):
        await leaves.apply_leave(payload, session, USER, SimpleNamespace(id=7))
    session.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_apply_uses_company_holidays():
    today = date.today()
    session = AsyncMock()
    session.execute.side_effect = [
        Result(None), Result(leave_type(weekends_between_leave=True)), Result([today])
    ]
    payload = LeaveApplicationCreate(leave_type="casual", from_date=today, to_date=today)
    with pytest.raises(ConflictError, match="no payable leave days"):
        await leaves.apply_leave(payload, session, USER, SimpleNamespace(id=7))
