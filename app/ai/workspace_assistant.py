import re
from datetime import date

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import company_has_active_service
from app.models.attendance import Attendance
from app.models.department import Department
from app.models.employee_org import EmployeeOrg
from app.models.holiday import Holiday
from app.models.leave import LeaveApplication, LeaveType
from app.models.payroll import PayrollRun, Payslip
from app.models.support import SupportTicket
from app.models.todo import Todo
from app.models.user import User, UserRole
from app.services.leave_service import compute_balance


_ALIASES = {
    "leave": {
        "my leave status", "my leave requests", "show my leave requests",
        "show my leave status", "what is the status of my leave",
    },
    "attendance": {
        "my attendance", "show my attendance", "my recent attendance",
        "show my recent attendance",
    },
    "leave_balance": {
        "my leave balance", "show my leave balance", "what is my leave balance",
    },
    "tasks": {"my tasks", "my pending tasks", "show my pending tasks"},
    "holidays": {
        "upcoming holidays", "show upcoming holidays", "next holidays",
        "what are the upcoming holidays",
    },
    "payslips": {
        "my payslips", "show my payslips", "my payslip status",
        "show my payslip status",
    },
    "apply_leave": {
        "how do i apply for leave", "how to apply for leave",
        "how can i apply for leave",
    },
    "request_module": {
        "how do i request a module", "how to request a module",
        "how can i request a module",
    },
    "support_tickets": {
        "support tickets", "show support tickets", "support ticket status",
        "show support ticket status", "my support tickets",
    },
    "create_support_ticket": {
        "create support ticket", "how do i create a support ticket",
    },
    "help": {"help", "what can you do", "what can you help with"},
}

_HELP = (
    "I can show your leave balance, recent leave requests, attendance, pending "
    "tasks, payslip statuses, and upcoming company holidays. I can also explain how to apply for leave or "
    "request an HRMS module. Try a quick action or one of those questions. "
    "For company documents, switch to Policy search. I cannot make changes or "
    "show another employee's records."
)


def _intent(question: str) -> str | None:
    normalized = re.sub(r"[^\w\s]", "", question.casefold())
    normalized = " ".join(normalized.split())
    if ("leave" in normalized or "leaves" in normalized) and any(
        phrase in normalized
        for phrase in ("balance", "remaining", "left", "how many", "available")
    ):
        return "leave_balance"
    if any(term in normalized for term in ("attrition", "turnover")) and "department" in normalized:
        return "department_attrition"
    return next(
        (intent for intent, aliases in _ALIASES.items() if normalized in aliases),
        None,
    )


async def _department_workforce_snapshot(
    session: AsyncSession, company_id: int
) -> str:
    rows = (await session.execute(
        select(
            Department.name,
            func.count(EmployeeOrg.user_id),
            func.sum(
                case(
                    (User.is_active.is_(True) & EmployeeOrg.is_active.is_(True), 1),
                    else_=0,
                )
            ),
        )
        .select_from(EmployeeOrg)
        .join(User, User.id == EmployeeOrg.user_id)
        .join(Department, Department.id == EmployeeOrg.department_id)
        .where(
            EmployeeOrg.company_id == company_id,
            User.role != UserRole.super_admin,
        )
        .group_by(Department.name)
        .order_by(Department.name)
    )).all()
    if not rows:
        return (
            "There are no employee-to-department assignments to report. "
            "Assign employees to departments first."
        )
    lines = []
    for department, total, active in rows:
        total, active = int(total or 0), int(active or 0)
        lines.append(
            f"- {department}: {active} active, {max(0, total - active)} inactive "
            f"of {total} mapped employees"
        )
    return (
        "Current workforce status by department:\n"
        + "\n".join(lines)
        + "\nThis is an inactive-employee snapshot, not an attrition rate: "
        "separation dates are not recorded in the system."
    )


async def _has_service(
    session: AsyncSession, user: User, company_id: int, code: str
) -> bool:
    return user.role == UserRole.super_admin or await company_has_active_service(
        session, company_id, code
    )


async def answer_workspace_question(
    question: str, session: AsyncSession, user: User, company_id: int
) -> dict:
    intent = _intent(question)
    if intent == "apply_leave":
        answer = (
            "Open Apply Leave in your employee workspace, complete the request, "
            "and submit it for review. Use My leave requests here to check recent statuses."
        )
    elif intent == "department_attrition":
        if user.role not in {
            UserRole.super_admin, UserRole.company_admin, UserRole.admin,
            UserRole.hr_admin, UserRole.hr,
        }:
            answer = "Only HR administrators can view workforce information by department."
        else:
            answer = await _department_workforce_snapshot(session, company_id)
    elif intent == "request_module":
        answer = (
            "Company administrators can open Account Details > Addons and request "
            "a module. A Super Admin reviews the request; this assistant cannot approve it."
        )
    elif intent in {"support_tickets", "create_support_ticket"}:
        if user.role not in {UserRole.admin, UserRole.company_admin, UserRole.hr_admin}:
            answer = "Only company administrators and HR administrators can view support tickets."
        elif intent == "create_support_ticket":
            answer = (
                "To prepare a ticket, type: Create support ticket: subject | description. "
                "Review the draft and confirm before it is submitted. The default category is "
                "service issue and the priority is medium."
            )
        else:
            rows = (await session.execute(
                select(SupportTicket.id, SupportTicket.subject, SupportTicket.status)
                .where(SupportTicket.company_id == company_id)
                .order_by(SupportTicket.id.desc())
                .limit(5)
            )).all()
            answer = (
                "Your company's five most recent support tickets:\n"
                + "\n".join(f"- #{ticket_id} {subject}: {status}" for ticket_id, subject, status in rows)
                + "\nOpen Support in the sidebar to reply or submit a ticket."
                if rows else "No support tickets were found for your company. Open Support to submit one."
            )
    elif intent == "leave":
        rows = (await session.execute(
            select(
                LeaveApplication.leave_type, LeaveApplication.from_date,
                LeaveApplication.to_date, LeaveApplication.status,
            )
            .where(
                LeaveApplication.company_id == company_id,
                LeaveApplication.user_id == user.id,
            )
            .order_by(LeaveApplication.applied_at.desc(), LeaveApplication.id.desc())
            .limit(5)
        )).all()
        answer = (
            "Your five most recent leave requests:\n" + "\n".join(
                f"- {getattr(kind, 'value', kind)}: {start} to {end} — "
                f"{getattr(status, 'value', status)}"
                for kind, start, end, status in rows
            )
            if rows else "No leave requests were found for your account."
        )
    elif intent == "leave_balance":
        types = (await session.execute(
            select(LeaveType).where(LeaveType.company_id == company_id)
        )).scalars().all()
        applications = (await session.execute(
            select(LeaveApplication).where(
                LeaveApplication.company_id == company_id,
                LeaveApplication.user_id == user.id,
            )
        )).scalars().all()
        if not any(item.is_active for item in types):
            answer = "No active leave types are configured for your company."
        else:
            balance = compute_balance(user, list(applications), list(types))
            answer = (
                "Your current leave balances, calculated using your company's leave settings "
                "and pending requests:\n"
                f"- Casual: {balance['casual']:.2f} days\n"
                f"- Sick: {balance['sick']:.2f} days\n"
                f"- Earned: {balance['earned']:.2f} days\n"
                "These are the same estimates shown in the leave module."
            )
    elif intent == "tasks":
        rows = (await session.execute(
            select(Todo.text)
            .where(
                Todo.company_id == company_id,
                Todo.user_id == user.id,
                Todo.done.is_(False),
            )
            .order_by(Todo.sort_order, Todo.created_at.desc(), Todo.id.desc())
            .limit(5)
        )).all()
        answer = (
            "Up to five of your pending tasks:\n"
            + "\n".join(f"- {text}" for (text,) in rows)
            if rows else "No pending tasks were found for your account."
        )
    elif intent == "attendance":
        if not await _has_service(session, user, company_id, "attendance"):
            answer = "Attendance is not enabled for your company. Contact your administrator."
        else:
            rows = (await session.execute(
                select(Attendance.punch_in, Attendance.punch_out)
                .where(
                    Attendance.company_id == company_id,
                    Attendance.user_id == user.id,
                    Attendance.punch_in.is_not(None),
                )
                .order_by(Attendance.punch_in.desc(), Attendance.id.desc())
                .limit(3)
            )).all()
            answer = (
                "Your three most recent attendance records (recorded times):\n"
                + "\n".join(
                    f"- In: {start:%Y-%m-%d %H:%M}; out: "
                    f"{end.strftime('%Y-%m-%d %H:%M') if end else 'not recorded'}"
                    for start, end in rows
                )
                if rows else "No attendance records were found for your account."
            )
    elif intent == "holidays":
        rows = (await session.execute(
            select(Holiday.date, Holiday.holiday_name)
            .where(
                Holiday.company_id == company_id,
                Holiday.is_active.is_(True),
                Holiday.date >= date.today(),
            )
            .order_by(Holiday.date, Holiday.id)
            .limit(5)
        )).all()
        answer = (
            "The next five company holidays (from the server's current date):\n"
            + "\n".join(f"- {day}: {name}" for day, name in rows)
            if rows else "No upcoming active company holidays were found."
        )
    elif intent == "payslips":
        if not await _has_service(session, user, company_id, "payroll"):
            answer = "Payroll is not enabled for your company. Contact your administrator."
        else:
            rows = (await session.execute(
                select(PayrollRun.pay_period_start, PayrollRun.pay_period_end, Payslip.status)
                .join(
                    PayrollRun,
                    (PayrollRun.id == Payslip.payroll_run_id)
                    & (PayrollRun.company_id == company_id),
                )
                .where(
                    Payslip.company_id == company_id,
                    Payslip.user_id == user.id,
                    Payslip.status.in_(["Finalized", "Paid"]),
                )
                .order_by(PayrollRun.pay_period_end.desc(), Payslip.id.desc())
                .limit(5)
            )).all()
            answer = (
                "Your five most recent finalized or paid payslips:\n"
                + "\n".join(
                    f"- {start} to {end}: {status}" for start, end, status in rows
                )
                + "\nOpen Payslips in your workspace for details."
                if rows else "No finalized or paid payslips were found for your account."
            )
    else:
        answer = _HELP
    return {"answer": answer, "sources": []}
