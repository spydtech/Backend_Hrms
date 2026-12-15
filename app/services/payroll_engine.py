# app/services/payroll_engine.py
from __future__ import annotations

import calendar
import json
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import Attendance
from app.models.holiday import Holiday
from app.models.leave import LeaveApplication, LeaveStatus
from app.models.payroll import (
    EmployeeSalary, LoanAdvance, PayrollAdjustment, PayrollBatchMember,
    PayrollSettings, Payslip, SalaryComponent,
)

D = Decimal
ZERO = D("0")


def q2(x: Decimal | int | float | str) -> Decimal:
    return D(str(x)).quantize(D("0.01"), rounding=ROUND_HALF_UP)


def apply_rounding(value: Decimal, rounding_type: str) -> Decimal:
    if rounding_type == "Round Up":
        return D(str(int(value) + (0 if value == int(value) else 1)))
    if rounding_type == "Round Down":
        return D(str(int(value)))
    if rounding_type == "Actual Round":
        return q2(value)
    return q2(value)  # No Round → still 2dp for currency


# New-regime slab (FY 2023-24 onward)
NEW_REGIME_SLABS = [
    (D("300000"), D("0")),
    (D("600000"), D("0.05")),
    (D("900000"), D("0.10")),
    (D("1200000"), D("0.15")),
    (D("1500000"), D("0.20")),
    (None, D("0.30")),
]

OLD_REGIME_SLABS = [
    (D("250000"), D("0")),
    (D("500000"), D("0.05")),
    (D("1000000"), D("0.20")),
    (None, D("0.30")),
]


def _slab_tax(income: Decimal, slabs) -> Decimal:
    tax = ZERO
    prev = ZERO
    for upper, rate in slabs:
        cap = upper if upper is not None else income
        if income > prev:
            amt = min(income, cap) - prev
            tax += amt * rate
        prev = cap
        if upper is not None and income <= upper:
            break
    return tax


@dataclass
class PayContext:
    user_id: int
    working_days: int
    paid_days: Decimal
    lop_days: Decimal


@dataclass(frozen=True)
class PFPolicy:
    pf_applicable: bool
    eps_applicable: bool
    employee_rate: Decimal
    employer_rate: Decimal
    eps_rate: Decimal
    pf_wage_ceiling: Decimal
    eps_wage_ceiling: Decimal
    pf_on_actual_basic: bool

    def __post_init__(self):
        rates = (self.employee_rate, self.employer_rate, self.eps_rate)
        ceilings = (self.pf_wage_ceiling, self.eps_wage_ceiling)
        if any(not rate.is_finite() or not ZERO <= rate <= 100 for rate in rates):
            raise ValueError("PF and EPS rates must be between 0 and 100")
        if any(not ceiling.is_finite() or ceiling < 0 for ceiling in ceilings):
            raise ValueError("PF and EPS wage ceilings must be nonnegative")
        if self.eps_rate > self.employer_rate or (self.eps_applicable and not self.pf_applicable):
            raise ValueError("Invalid PF/EPS allocation or membership")

    def calculate(self, basic: Decimal) -> tuple[Decimal, Decimal, Decimal, Decimal, Decimal]:
        if basic < 0:
            raise ValueError("PF basic wages cannot be negative")
        if not self.pf_applicable:
            return ZERO, ZERO, ZERO, ZERO, ZERO
        pf_wages = q2(basic if self.pf_on_actual_basic else min(basic, self.pf_wage_ceiling))
        eps_wages = min(pf_wages, self.eps_wage_ceiling) if self.eps_applicable else ZERO
        employee = q2(pf_wages * self.employee_rate / D(100))
        employer = q2(pf_wages * self.employer_rate / D(100))
        eps = q2(eps_wages * self.eps_rate / D(100))
        if eps > employer:
            raise ValueError("EPS allocation exceeds the employer contribution")
        return pf_wages, eps_wages, employee, employer - eps, eps


class PayrollEngine:
    def __init__(self, session: AsyncSession, company_id: int, settings: PayrollSettings):
        self.session = session
        self.company_id = company_id
        self.s = settings

    # ── statutory pieces ─────────────────────────────
    def pf(self, basic: Decimal) -> tuple[Decimal, Decimal]:
        if not self.s.pf_enabled or basic <= 0:
            return ZERO, ZERO
        base = basic if self.s.pf_on_actual_basic else min(basic, D(self.s.pf_wage_ceiling))
        emp = q2(base * D(self.s.pf_employee_rate) / D(100))
        er = q2(base * D(self.s.pf_employer_rate) / D(100))
        return emp, er

    def esi(self, gross: Decimal) -> tuple[Decimal, Decimal]:
        if not self.s.esi_enabled or gross <= 0 or gross > D(self.s.esi_wage_ceiling):
            return ZERO, ZERO
        emp = q2(gross * D(self.s.esi_employee_rate) / D(100))
        er = q2(gross * D(self.s.esi_employer_rate) / D(100))
        return emp, er

    def professional_tax(self, gross: Decimal) -> Decimal:
        if not self.s.pt_enabled or not self.s.pt_slabs_json:
            return ZERO
        try:
            slabs = json.loads(self.s.pt_slabs_json)
        except Exception:
            return ZERO
        for slab in slabs:
            lo = D(str(slab.get("from", 0)))
            hi = D(str(slab.get("to", 10 ** 12)))
            if lo <= gross <= hi:
                return q2(slab.get("amount", 0))
        return ZERO

    def monthly_tds(self, annual_taxable: Decimal) -> Decimal:
        if not self.s.tds_enabled or annual_taxable <= 0:
            return ZERO
        slabs = NEW_REGIME_SLABS if self.s.tds_regime == "New" else OLD_REGIME_SLABS
        tax = _slab_tax(annual_taxable, slabs)
        cess = tax * D("0.04")
        annual = tax + cess
        return q2(annual / D(12))

    # ── employee lookup ───────────────────────────────
    async def _employee_salary(self, user_id: int, on: date) -> Optional[EmployeeSalary]:
        res = await self.session.execute(
            select(EmployeeSalary)
            .where(
                EmployeeSalary.company_id == self.company_id,
                EmployeeSalary.user_id == user_id,
                EmployeeSalary.effective_from <= on,
            )
            .order_by(EmployeeSalary.effective_from.desc())
            .limit(1)
        )
        return res.scalar_one_or_none()

    async def _components(self) -> list[SalaryComponent]:
        res = await self.session.execute(
            select(SalaryComponent).where(
                SalaryComponent.company_id == self.company_id,
                SalaryComponent.is_active.is_(True),
            ).order_by(SalaryComponent.display_order)
        )
        return list(res.scalars().all())

    # ── LOP ──────────────────────────────────────────
    async def lop(self, member: PayrollBatchMember, run_start: date, run_end: date) -> tuple[int, Decimal, Decimal]:
        """Calculate paid days from completed punches, approved leave, and holidays."""
        scheduled_days = []
        d = run_start
        while d <= run_end:
            if d.weekday() < 5:
                scheduled_days.append(d)
            d += timedelta(days=1)

        if not scheduled_days:
            return 0, ZERO, ZERO

        holiday_result = await self.session.execute(
            select(Holiday.date).where(
                Holiday.company_id == self.company_id,
                Holiday.is_active.is_(True),
                Holiday.date >= run_start,
                Holiday.date <= run_end,
            )
        )
        holidays = set(holiday_result.scalars().all())
        working_dates = [day for day in scheduled_days if day not in holidays]
        if not working_dates:
            return 0, ZERO, ZERO

        attendance_result = await self.session.execute(
            select(Attendance.punch_in, Attendance.punch_out).where(
                Attendance.company_id == self.company_id,
                Attendance.user_id == member.user_id,
                Attendance.punch_in >= datetime.combine(run_start, datetime.min.time()),
                Attendance.punch_in < datetime.combine(run_end + timedelta(days=1), datetime.min.time()),
            )
        )
        attendance_rows = attendance_result.all()
        if not attendance_rows:
            return len(working_dates), D(len(working_dates)), ZERO

        today = date.today()
        attended_dates = {
            punch_in.date()
            for punch_in, punch_out in attendance_rows
            if punch_in and (punch_out is not None or punch_in.date() >= today)
        }

        leave_result = await self.session.execute(
            select(
                LeaveApplication.from_date,
                LeaveApplication.to_date,
                LeaveApplication.half_day,
            ).where(
                LeaveApplication.company_id == self.company_id,
                LeaveApplication.user_id == member.user_id,
                LeaveApplication.status == LeaveStatus.approved,
                LeaveApplication.from_date <= run_end,
                LeaveApplication.to_date >= run_start,
            )
        )
        approved_leave_days: dict[date, Decimal] = {}
        working_date_set = set(working_dates)
        for leave_start, leave_end, half_day in leave_result.all():
            leave_day = leave_start
            while leave_day <= leave_end:
                if leave_day in working_date_set:
                    leave_value = (
                        D("0.5")
                        if half_day and half_day.strip().lower() not in ("", "full day")
                        and leave_start == leave_end
                        else D("1")
                    )
                    approved_leave_days[leave_day] = max(
                        approved_leave_days.get(leave_day, ZERO),
                        leave_value,
                    )
                leave_day += timedelta(days=1)

        paid_days = ZERO
        for workday in working_dates:
            if workday > today:
                paid_days += D("1")
            elif workday in attended_dates:
                paid_days += D("1")
            else:
                paid_days += approved_leave_days.get(workday, ZERO)

        working_days = len(working_dates)
        paid_days = min(D(working_days), paid_days)
        return working_days, paid_days, D(working_days) - paid_days

    # ── build one payslip ────────────────────────────
    async def build_payslip(
        self,
        *,
        member: PayrollBatchMember,
        run_start: date,
        run_end: date,
        adjustments: Iterable[PayrollAdjustment] = (),
        loans: Iterable[LoanAdvance] = (),
        pf_policy: Optional[PFPolicy] = None,
    ) -> Payslip:

        user_id = member.user_id
        working_days, paid_days, lop_days = await self.lop(member, run_start, run_end)
        if pf_policy and self.s.lop_enabled and lop_days > 0:
            raise ValueError("Effective PF rules do not yet support loss-of-pay calculations")

        # Salary breakdown — batch member overrides, else EmployeeSalary
        basic = D(member.monthly_basic or 0)
        hra = D(member.monthly_hra or 0)
        allowances = D(member.monthly_allowances or 0)

        if basic == 0 and hra == 0 and allowances == 0:
            salary = await self._employee_salary(user_id, run_end)
            if salary:
                basic = D(salary.basic or 0)
                hra = D(salary.hra or 0)
                allowances = D(salary.monthly_gross or 0) - basic - hra

        actual_gross = basic + hra + allowances

        # LOP
        lop_amount = ZERO
        if self.s.lop_enabled and lop_days > 0 and working_days:
            per_day = actual_gross / D(working_days)
            lop_amount = q2(per_day * D(lop_days))

        gross = q2(actual_gross - lop_amount)

        # Adjustments
        bonus = arrears = other_ded = ZERO
        for a in adjustments:
            if a.user_id != user_id:
                continue
            amt = D(a.amount or 0)
            if a.kind == "bonus":
                bonus += amt
            elif a.kind == "arrear":
                arrears += amt
            elif a.kind == "reimbursement":
                bonus += amt
            elif a.kind == "deduction":
                other_ded += amt

        gross = q2(gross + bonus + arrears)

        # Statutory
        if pf_policy:
            if bonus or arrears:
                raise ValueError("Effective PF rules do not yet support bonuses or arrears")
            _, _, pf_e, epf_r, eps_r = pf_policy.calculate(basic)
            pf_r = epf_r + eps_r
        else:
            pf_e, pf_r = self.pf(basic)
        esi_e, esi_r = self.esi(gross)
        pt = self.professional_tax(gross)
        tds = self.monthly_tds(max(gross * 12 - pf_e * 12, ZERO))

        # Loan EMI
        loan_emi = ZERO
        for loan in loans:
            if loan.user_id == user_id and loan.status == "active":
                loan_emi += D(loan.emi or 0)

        deductions_total = q2(pf_e + esi_e + pt + tds + loan_emi + other_ded)
        net = q2(gross - deductions_total)

        # Rounding
        net = apply_rounding(net, self.s.rounding_type)
        gross = apply_rounding(gross, self.s.rounding_type)

        earnings = [
            {"code": "BASIC", "name": "Basic", "amount": float(basic)},
            {"code": "HRA", "name": "HRA", "amount": float(hra)},
            {"code": "ALLOW", "name": "Allowances", "amount": float(allowances)},
        ]
        if bonus:
            earnings.append({"code": "BONUS", "name": "Bonus", "amount": float(bonus)})
        if arrears:
            earnings.append({"code": "ARREAR", "name": "Arrears", "amount": float(arrears)})
        if lop_amount:
            earnings.append({"code": "LOP", "name": "LOP", "amount": -float(lop_amount)})

        deductions = [
            {"code": "PF", "name": "Provident Fund", "amount": float(pf_e)},
            {"code": "ESI", "name": "ESI", "amount": float(esi_e)},
            {"code": "PT", "name": "Professional Tax", "amount": float(pt)},
            {"code": "TDS", "name": "Income Tax (TDS)", "amount": float(tds)},
        ]
        if loan_emi:
            deductions.append({"code": "LOAN", "name": "Loan EMI", "amount": float(loan_emi)})
        if other_ded:
            deductions.append({"code": "OTHER", "name": "Other Deductions", "amount": float(other_ded)})

        return Payslip(
            company_id=self.company_id,
            user_id=user_id,
            basic=q2(basic), hra=q2(hra), allowances=q2(allowances),
            bonus=q2(bonus), arrears=q2(arrears),
            actual_gross=q2(actual_gross), gross=gross,
            pf_employee=pf_e, pf_employer=pf_r,
            esi_employee=esi_e, esi_employer=esi_r,
            professional_tax=pt, income_tax=tds,
            loan_repayment=q2(loan_emi), other_deductions=q2(other_ded),
            lop_days=D(lop_days), lop_amount=lop_amount,
            paid_days=D(paid_days), total_working_days=D(working_days),
            total_deductions=deductions_total, net_amount=net,
            earnings_json=json.dumps(earnings),
            deductions_json=json.dumps(deductions),
            status="Draft",
        )


def compute_run_totals(run) -> None:
    ps = run.payslips or []
    run.total_employees = len(ps)
    run.total_gross = q2(sum((p.gross for p in ps), ZERO))
    run.total_deductions = q2(sum((p.total_deductions for p in ps), ZERO))
    run.total_net = q2(sum((p.net_amount for p in ps), ZERO))
    run.total_tds = q2(sum((p.income_tax + p.surcharge + p.cess for p in ps), ZERO))
    run.total_pf = q2(sum((p.pf_employee for p in ps), ZERO))
    run.total_esi = q2(sum((p.esi_employee for p in ps), ZERO))
    run.total_pt = q2(sum((p.professional_tax for p in ps), ZERO))