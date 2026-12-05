# from __future__ import annotations

# from decimal import Decimal, ROUND_HALF_UP

# from app.models.payroll import PayrollRun, PayrollSettings, Payslip

# TWO = Decimal("0.01")
# PF_WAGE_CEILING = Decimal("15000")
# ESI_GROSS_CEILING = Decimal("21000")


# def _d(value) -> Decimal:
#     if value is None:
#         return Decimal("0.00")
#     return Decimal(str(value)).quantize(TWO, rounding=ROUND_HALF_UP)


# def _apply_rounding(amount: Decimal, rounding_type: str) -> Decimal:
#     if not amount:
#         return amount
#     if rounding_type == "Round Up":
#         return amount.to_integral_value(rounding="ROUND_CEILING")
#     if rounding_type == "Round Down":
#         return amount.to_integral_value(rounding="ROUND_FLOOR")
#     if rounding_type == "Actual Round":
#         return amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
#     return amount


# def compute_income_tax_monthly(annual_gross: Decimal) -> Decimal:
#     ag = annual_gross - Decimal("50000")
#     if ag <= 300000:
#         annual_tax = Decimal("0")
#     elif ag <= 600000:
#         annual_tax = (ag - 300000) * Decimal("0.05")
#     elif ag <= 900000:
#         annual_tax = Decimal("15000") + (ag - 600000) * Decimal("0.10")
#     elif ag <= 1200000:
#         annual_tax = Decimal("45000") + (ag - 900000) * Decimal("0.15")
#     elif ag <= 1500000:
#         annual_tax = Decimal("90000") + (ag - 1200000) * Decimal("0.20")
#     else:
#         annual_tax = Decimal("150000") + (ag - 1500000) * Decimal("0.30")
#     if ag <= 700000:
#         annual_tax = Decimal("0")
#     return _d(annual_tax / Decimal("12"))


# def compute_payslip_for_member(member, run: PayrollRun, settings: PayrollSettings) -> Payslip:
#     basic = _d(member.monthly_basic)
#     hra = _d(member.monthly_hra)
#     allowances = _d(member.monthly_allowances)
#     gross = _d(basic + hra + allowances)

#     pf_base = min(basic, PF_WAGE_CEILING)
#     pf_employee = _d(pf_base * Decimal("0.12"))
#     pf_employer = _d(pf_base * Decimal("0.12"))

#     if gross <= ESI_GROSS_CEILING:
#         esi_employee = _d(gross * Decimal("0.0075"))
#         esi_employer = _d(gross * Decimal("0.0325"))
#     else:
#         esi_employee = Decimal("0.00")
#         esi_employer = Decimal("0.00")

#     professional_tax = Decimal("200.00")
#     annual_gross = gross * Decimal("12")
#     income_tax = compute_income_tax_monthly(annual_gross)
#     surcharge = Decimal("0.00")
#     cess = _d(income_tax * Decimal("0.04"))

#     lop_days = Decimal("0.00")
#     lop_amount = Decimal("0.00")

#     total_deductions = _d(
#         pf_employee + esi_employee + professional_tax + income_tax + surcharge + cess + lop_amount
#     )
#     net_amount = _d(gross - total_deductions)
#     net_amount = _apply_rounding(net_amount, settings.rounding_type)

#     return Payslip(
#         payroll_run_id=run.id,
#         user_id=member.user_id,
#         basic=basic, hra=hra, allowances=allowances,
#         gross=gross, actual_gross=gross,
#         pf_employee=pf_employee, pf_employer=pf_employer,
#         esi_employee=esi_employee, esi_employer=esi_employer,
#         professional_tax=professional_tax,
#         income_tax=income_tax, surcharge=surcharge, cess=cess,
#         lop_days=lop_days, lop_amount=lop_amount,
#         total_deductions=total_deductions, net_amount=net_amount,
#     )


# def compute_run_totals(run: PayrollRun) -> None:
#     slips = run.payslips or []
#     run.total_employees = len(slips)
#     run.total_gross = _d(sum((s.gross for s in slips), Decimal("0")))
#     run.total_deductions = _d(sum((s.total_deductions for s in slips), Decimal("0")))
#     run.total_net = _d(sum((s.net_amount for s in slips), Decimal("0")))
#     run.total_tds = _d(sum((s.income_tax + s.surcharge + s.cess for s in slips), Decimal("0")))
#     run.total_pf = _d(sum((s.pf_employee + s.pf_employer for s in slips), Decimal("0")))
#     run.total_esi = _d(sum((s.esi_employee + s.esi_employer for s in slips), Decimal("0")))











# from __future__ import annotations

# from decimal import Decimal, ROUND_HALF_UP

# from app.models.payroll import PayrollRun, PayrollSettings, Payslip

# TWO = Decimal("0.01")
# PF_WAGE_CEILING = Decimal("15000")
# ESI_GROSS_CEILING = Decimal("21000")


# def _d(value) -> Decimal:
#     if value is None:
#         return Decimal("0.00")
#     return Decimal(str(value)).quantize(TWO, rounding=ROUND_HALF_UP)


# def _apply_rounding(amount: Decimal, rounding_type: str) -> Decimal:
#     if not amount:
#         return amount
#     if rounding_type == "Round Up":
#         return amount.to_integral_value(rounding="ROUND_CEILING")
#     if rounding_type == "Round Down":
#         return amount.to_integral_value(rounding="ROUND_FLOOR")
#     if rounding_type == "Actual Round":
#         return amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
#     return amount


# def compute_income_tax_monthly(annual_gross: Decimal) -> Decimal:
#     ag = annual_gross - Decimal("50000")
#     if ag <= 300000:
#         annual_tax = Decimal("0")
#     elif ag <= 600000:
#         annual_tax = (ag - 300000) * Decimal("0.05")
#     elif ag <= 900000:
#         annual_tax = Decimal("15000") + (ag - 600000) * Decimal("0.10")
#     elif ag <= 1200000:
#         annual_tax = Decimal("45000") + (ag - 900000) * Decimal("0.15")
#     elif ag <= 1500000:
#         annual_tax = Decimal("90000") + (ag - 1200000) * Decimal("0.20")
#     else:
#         annual_tax = Decimal("150000") + (ag - 1500000) * Decimal("0.30")
#     if ag <= 700000:
#         annual_tax = Decimal("0")
#     return _d(annual_tax / Decimal("12"))


# def compute_payslip_for_member(member, run: PayrollRun, settings: PayrollSettings) -> Payslip:
#     basic = _d(member.monthly_basic)
#     hra = _d(member.monthly_hra)
#     allowances = _d(member.monthly_allowances)
#     gross = _d(basic + hra + allowances)

#     pf_base = min(basic, PF_WAGE_CEILING)
#     pf_employee = _d(pf_base * Decimal("0.12"))
#     pf_employer = _d(pf_base * Decimal("0.12"))

#     if gross <= ESI_GROSS_CEILING:
#         esi_employee = _d(gross * Decimal("0.0075"))
#         esi_employer = _d(gross * Decimal("0.0325"))
#     else:
#         esi_employee = Decimal("0.00")
#         esi_employer = Decimal("0.00")

#     professional_tax = Decimal("200.00")
#     annual_gross = gross * Decimal("12")
#     income_tax = compute_income_tax_monthly(annual_gross)
#     surcharge = Decimal("0.00")
#     cess = _d(income_tax * Decimal("0.04"))

#     lop_days = Decimal("0.00")
#     lop_amount = Decimal("0.00")

#     total_deductions = _d(
#         pf_employee + esi_employee + professional_tax + income_tax + surcharge + cess + lop_amount
#     )
#     net_amount = _d(gross - total_deductions)
#     net_amount = _apply_rounding(net_amount, settings.rounding_type)

#     return Payslip(
#         payroll_run_id=run.id,
#         user_id=member.user_id,
#         company_id=member.company_id,  # ✅ Inherit company from the batch member
#         basic=basic, hra=hra, allowances=allowances,
#         gross=gross, actual_gross=gross,
#         pf_employee=pf_employee, pf_employer=pf_employer,
#         esi_employee=esi_employee, esi_employer=esi_employer,
#         professional_tax=professional_tax,
#         income_tax=income_tax, surcharge=surcharge, cess=cess,
#         lop_days=lop_days, lop_amount=lop_amount,
#         total_deductions=total_deductions, net_amount=net_amount,
#     )


# def compute_run_totals(run: PayrollRun) -> None:
#     slips = run.payslips or []
#     run.total_employees = len(slips)
#     run.total_gross = _d(sum((s.gross for s in slips), Decimal("0")))
#     run.total_deductions = _d(sum((s.total_deductions for s in slips), Decimal("0")))
#     run.total_net = _d(sum((s.net_amount for s in slips), Decimal("0")))
#     run.total_tds = _d(sum((s.income_tax + s.surcharge + s.cess for s in slips), Decimal("0")))
#     run.total_pf = _d(sum((s.pf_employee + s.pf_employer for s in slips), Decimal("0")))
#     run.total_esi = _d(sum((s.esi_employee + s.esi_employer for s in slips), Decimal("0")))







"""Payroll computation — corrected tax engine + LOP from attendance/leave."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import Attendance
from app.models.leave import LeaveApplication, LeaveStatus
from app.models.payroll import PayrollRun, PayrollSettings, Payslip, PayrollBatchMember

TWO = Decimal("0.01")
PF_WAGE_CEILING = Decimal("15000")
ESI_GROSS_CEILING = Decimal("21000")

# ---- New tax regime (default, FY 2024-25) ----
# Standard deduction 75,000. Rebate u/s 87A if taxable <= 7,00,000 → tax = 0.
STANDARD_DEDUCTION_NEW = Decimal("75000")
REBATE_87A_LIMIT = Decimal("700000")

# ---- Old regime (opt-in) — standard deduction 50,000, rebate if taxable <= 5,00,000 ----
STANDARD_DEDUCTION_OLD = Decimal("50000")
REBATE_87A_OLD = Decimal("500000")


def _d(value) -> Decimal:
    if value is None:
        return Decimal("0.00")
    return Decimal(str(value)).quantize(TWO, rounding=ROUND_HALF_UP)


def _apply_rounding(amount: Decimal, rounding_type: str | None) -> Decimal:
    if not amount:
        return amount
    if rounding_type == "Round Up":
        return amount.to_integral_value(rounding=ROUND_CEILING)
    if rounding_type == "Round Down":
        return amount.to_integral_value(rounding=ROUND_FLOOR)
    if rounding_type == "Actual Round":
        return amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return amount


def compute_income_tax_monthly(annual_gross: Decimal, regime: str = "new") -> Decimal:
    """Annual gross → monthly TDS. `regime` = 'new' (default) or 'old'."""
    ag = annual_gross
    if regime == "old":
        taxable = max(Decimal("0"), ag - STANDARD_DEDUCTION_OLD)
        if taxable <= 300000:
            tax = Decimal("0")
        elif taxable <= 500000:
            tax = (taxable - 300000) * Decimal("0.05")
        elif taxable <= 1000000:
            tax = Decimal("12500") + (taxable - 500000) * Decimal("0.20")
        else:
            tax = Decimal("112500") + (taxable - 1000000) * Decimal("0.30")
        if taxable <= REBATE_87A_OLD:
            tax = Decimal("0")
    else:
        taxable = max(Decimal("0"), ag - STANDARD_DEDUCTION_NEW)
        if taxable <= 300000:
            tax = Decimal("0")
        elif taxable <= 600000:
            tax = (taxable - 300000) * Decimal("0.05")
        elif taxable <= 900000:
            tax = Decimal("15000") + (taxable - 600000) * Decimal("0.10")
        elif taxable <= 1200000:
            tax = Decimal("45000") + (taxable - 900000) * Decimal("0.15")
        elif taxable <= 1500000:
            tax = Decimal("90000") + (taxable - 1200000) * Decimal("0.20")
        else:
            tax = Decimal("150000") + (taxable - 1500000) * Decimal("0.30")
        if taxable <= REBATE_87A_LIMIT:
            tax = Decimal("0")

    return _d(tax / Decimal("12"))


async def compute_lop_for_member(
    session: AsyncSession,
    member: PayrollBatchMember,
    run: PayrollRun,
) -> tuple[Decimal, Decimal]:
    """
    Returns (lop_days, lop_amount).
    LOP = days in [pay_period_start, pay_period_end] where the employee
    has neither an attendance punch nor an approved leave.
    Only weekdays (Mon–Fri) are counted as potential working days.
    """
    start = run.pay_period_start
    end = run.pay_period_end
    if not start or not end or end < start:
        return Decimal("0.00"), Decimal("0.00")

    # Approved leaves overlapping the period
    leave_res = await session.execute(
        select(LeaveApplication).where(
            LeaveApplication.user_id == member.user_id,
            LeaveApplication.company_id == member.company_id,
            LeaveApplication.status == LeaveStatus.approved,
            LeaveApplication.from_date <= end,
            LeaveApplication.to_date >= start,
        )
    )
    leave_days: set[date] = set()
    for a in leave_res.scalars().all():
        d = max(a.from_date, start)
        while d <= min(a.to_date, end):
            leave_days.add(d)
            d += timedelta(days=1)

    # Attendance days in period
    att_res = await session.execute(
        select(func.date(Attendance.punch_in))
        .where(
            Attendance.user_id == member.user_id,
            Attendance.company_id == member.company_id,
            Attendance.punch_in >= start,
            Attendance.punch_in < end + timedelta(days=1),
        )
        .distinct()
    )
    present_days: set[date] = {row[0] for row in att_res.all() if row[0]}

    # Walk potential working days
    lop = Decimal("0")
    d = start
    while d <= end:
        if d.weekday() < 5:  # Mon–Fri
            if d not in present_days and d not in leave_days:
                lop += Decimal("1")
        d += timedelta(days=1)

    if lop == 0:
        return Decimal("0.00"), Decimal("0.00")

    # Per-day rate = gross / total weekdays in period
    total_weekdays = sum(
        1 for i in range((end - start).days + 1)
        if (start + timedelta(days=i)).weekday() < 5
    ) or 1
    gross = _d(member.monthly_basic) + _d(member.monthly_hra) + _d(member.monthly_allowances)
    per_day = gross / Decimal(total_weekdays)
    lop_amount = _d(per_day * lop)
    return lop.quantize(Decimal("0.01")), lop_amount


def compute_payslip_for_member(
    member: PayrollBatchMember,
    run: PayrollRun,
    settings: PayrollSettings,
    *,
    lop_days: Decimal = Decimal("0"),
    lop_amount: Decimal = Decimal("0"),
) -> Payslip:
    basic = _d(member.monthly_basic)
    hra = _d(member.monthly_hra)
    allowances = _d(member.monthly_allowances)
    gross_full = _d(basic + hra + allowances)
    gross = _d(gross_full - lop_amount)

    pf_base = min(basic, PF_WAGE_CEILING)
    pf_employee = _d(pf_base * Decimal("0.12"))
    pf_employer = _d(pf_base * Decimal("0.12"))

    if gross <= ESI_GROSS_CEILING:
        esi_employee = _d(gross * Decimal("0.0075"))
        esi_employer = _d(gross * Decimal("0.0325"))
    else:
        esi_employee = Decimal("0.00")
        esi_employer = Decimal("0.00")

    # Professional tax — 200/month default; override via settings if added later
    professional_tax = Decimal("200.00")

    annual_gross = gross * Decimal("12")
    income_tax = compute_income_tax_monthly(annual_gross, regime="new")
    surcharge = Decimal("0.00")
    cess = _d(income_tax * Decimal("0.04"))

    total_deductions = _d(
        pf_employee + esi_employee + professional_tax + income_tax + surcharge + cess
    )
    net_amount = _d(gross - total_deductions)
    net_amount = _apply_rounding(net_amount, settings.rounding_type)

    return Payslip(
        payroll_run_id=run.id,
        user_id=member.user_id,
        company_id=member.company_id,
        basic=basic, hra=hra, allowances=allowances,
        gross=gross, actual_gross=gross_full,
        pf_employee=pf_employee, pf_employer=pf_employer,
        esi_employee=esi_employee, esi_employer=esi_employer,
        professional_tax=professional_tax,
        income_tax=income_tax, surcharge=surcharge, cess=cess,
        lop_days=lop_days, lop_amount=lop_amount,
        total_deductions=total_deductions, net_amount=net_amount,
    )


def compute_run_totals(run: PayrollRun) -> None:
    slips = run.payslips or []
    run.total_employees = len(slips)
    run.total_gross = _d(sum((s.gross for s in slips), Decimal("0")))
    run.total_deductions = _d(sum((s.total_deductions for s in slips), Decimal("0")))
    run.total_net = _d(sum((s.net_amount for s in slips), Decimal("0")))
    run.total_tds = _d(sum((s.income_tax + s.surcharge + s.cess for s in slips), Decimal("0")))
    run.total_pf = _d(sum((s.pf_employee + s.pf_employer for s in slips), Decimal("0")))
    run.total_esi = _d(sum((s.esi_employee + s.esi_employer for s in slips), Decimal("0")))