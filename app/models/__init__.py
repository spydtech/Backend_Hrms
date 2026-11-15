# from app.db.base import Base
# from app.models.user import User, UserRole
# from app.models.team import Team, team_members
# from app.models.client import Client
# from app.models.project import Project
# from app.models.project_activity import ProjectActivity
# from app.models.education import Education
# from app.models.document import Document
# from app.models.attendance import Attendance
# from app.models.leave import LeaveType, LeaveApplication
# from app.models.holiday import Holiday

# __all__ = [
#     "Base",
#     "User",
#     "UserRole",
#     "Team",
#     "team_members",
#     "Client",
#     "Project",
#     "ProjectActivity",
#     "Education",
#     "Document",
#     "Attendance",
#     "LeaveType",
#     "LeaveApplication",
#     "Holiday",
# ]



# from app.db.base import Base
# from app.models.user import User, UserRole
# from app.models.team import Team, team_members
# from app.models.client import Client
# from app.models.project import Project
# from app.models.project_activity import ProjectActivity
# from app.models.education import Education
# from app.models.document import Document
# from app.models.attendance import Attendance
# from app.models.leave import LeaveType, LeaveApplication
# from app.models.holiday import Holiday
# from app.models.event import Event, event_employees
# from app.models.bank_account import BankAccount  # noqa: F401

# from app.models.payroll import (
#     Allowance,
#     Deduction,
#     PayrollActivity,
#     PayrollBatch,
#     PayrollBatchMember,
#     PayrollForm,
#     PayrollRun,
#     PayrollSettings,
#     PaySlipSetting,
#     Payslip,
#     Settlement,
# )

# __all__ = [
#     "Base",
#     "User",
#     "UserRole",
#     "Team",
#     "team_members",
#     "Client",
#     "Project",
#     "ProjectActivity",
#     "Education",
#     "Document",
#     "Attendance",
#     "LeaveType",
#     "LeaveApplication",
#     "Holiday",
#     "Event",
#     "event_employees",
#     "BankAccount",
#     "Allowance",
#     "Deduction",
#     "PayrollActivity",
#     "PayrollBatch",
#     "PayrollBatchMember",
#     "PayrollForm",
#     "PayrollRun",
#     "PayrollSettings",
#     "PaySlipSetting",
#     "Payslip",
#     "Settlement",
# ]


# from app.db.base import Base
# from app.models.user import User, UserRole
# from app.models.team import Team, team_members
# from app.models.client import Client
# from app.models.project import Project
# from app.models.project_activity import ProjectActivity
# from app.models.education import Education
# from app.models.document import Document
# from app.models.attendance import Attendance
# from app.models.leave import LeaveType, LeaveApplication
# from app.models.holiday import Holiday
# from app.models.event import Event, event_employees
# from app.models.bank_account import BankAccount  # noqa: F401

# from app.models.payroll import (
#     Allowance,
#     Deduction,
#     PayrollActivity,
#     PayrollBatch,
#     PayrollBatchMember,
#     PayrollForm,
#     PayrollRun,
#     PayrollSettings,
#     PaySlipSetting,
#     Payslip,
#     Settlement,
# )

# from app.models.compensation import (
#     Compensation,
#     CompensationKind,
#     CompensationLine,
#     PaymentMethod,
# )
# from app.models.it_declaration import (
#     DeclarationStatus,
#     ITDeclaration,
#     ITReturnRequest,
# )
# from app.models.chat import ChatMessage, ChatPresence
# from app.models.post import Post, PostLike, PostComment
# from app.models.company_info import CompanyInformation  # ← NEW

# __all__ = [
#     "Base",
#     "User",
#     "UserRole",
#     "Team",
#     "team_members",
#     "Client",
#     "Project",
#     "ProjectActivity",
#     "Education",
#     "Document",
#     "Attendance",
#     "LeaveType",
#     "LeaveApplication",
#     "Holiday",
#     "Event",
#     "event_employees",
#     "BankAccount",
#     "Allowance",
#     "Deduction",
#     "PayrollActivity",
#     "PayrollBatch",
#     "PayrollBatchMember",
#     "PayrollForm",
#     "PayrollRun",
#     "PayrollSettings",
#     "PaySlipSetting",
#     "Payslip",
#     "Settlement",
#     "Compensation",
#     "CompensationKind",
#     "CompensationLine",
#     "PaymentMethod",
#     "DeclarationStatus",
#     "ITDeclaration",
#     "ITReturnRequest",
#     "ChatMessage",
#     "ChatPresence",
#     "Post",
#     "PostLike",
#     "PostComment",
#     "CompanyInformation",  # ← NEW
# ]



from app.db.base import Base
from app.models.user import User, UserRole
from app.models.team import Team, team_members
from app.models.client import Client
from app.models.project import Project
from app.models.project_activity import ProjectActivity
from app.models.education import Education
from app.models.document import Document
from app.models.attendance import Attendance
from app.models.leave import LeaveType, LeaveApplication
from app.models.holiday import Holiday
from app.models.event import Event, event_employees
from app.models.bank_account import BankAccount  # noqa: F401

from app.models.payroll import (
    Allowance,
    Deduction,
    PayrollActivity,
    PayrollBatch,
    PayrollBatchMember,
    PayrollForm,
    PayrollRun,
    PayrollSettings,
    PaySlipSetting,
    Payslip,
    Settlement,
)
from app.models.compensation import (
    Compensation,
    CompensationKind,
    CompensationLine,
    PaymentMethod,
)
from app.models.it_declaration import (
    DeclarationStatus,
    ITDeclaration,
    ITReturnRequest,
)
from app.models.chat import ChatMessage, ChatPresence
from app.models.post import Post, PostLike, PostComment
from app.models.company_info import CompanyInformation
from app.models.notification import Notification, NotificationType  # ← NEW
from app.models.ticket import Ticket, TicketMessage  # ← NEW
from app.models.hiring import (
    Application, Candidate, Interview, JobOpening, Offer, Onboarding,
)
from app.models.automation_settings import AutomationSettings

# add to __all__:
"JobOpening", "Candidate", "Application", "Interview", "Offer", "Onboarding",

__all__ = [
    "Base", "User", "UserRole",
    "Team", "team_members",
    "Client", "Project", "ProjectActivity",
    "Education", "Document", "Attendance",
    "LeaveType", "LeaveApplication",
    "Holiday", "Event", "event_employees",
    "BankAccount",
    "Allowance", "Deduction", "PayrollActivity", "PayrollBatch",
    "PayrollBatchMember", "PayrollForm", "PayrollRun", "PayrollSettings",
    "PaySlipSetting", "Payslip", "Settlement",
    "Compensation", "CompensationKind", "CompensationLine", "PaymentMethod",
    "DeclarationStatus", "ITDeclaration", "ITReturnRequest",
    "ChatMessage", "ChatPresence",
    "Post", "PostLike", "PostComment",
    "CompanyInformation",
    "Notification", "NotificationType","Ticket",        # ← NEW
    "TicketMessage", # ← NEW # ← NEW
    "JobOpening", "Candidate", "Application", "Interview", "Offer", "Onboarding","AutomationSettings",
]