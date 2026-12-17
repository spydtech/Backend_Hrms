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
# from app.models.company_info import CompanyInformation
# from app.models.notification import Notification, NotificationType  # ← NEW
# from app.models.ticket import Ticket, TicketMessage  # ← NEW
# from app.models.hiring import (
#     Application, Candidate, Interview, JobOpening, Offer, Onboarding,
# )
# from app.models.automation_settings import AutomationSettings

# # add to __all__:
# "JobOpening", "Candidate", "Application", "Interview", "Offer", "Onboarding",

# __all__ = [
#     "Base", "User", "UserRole",
#     "Team", "team_members",
#     "Client", "Project", "ProjectActivity",
#     "Education", "Document", "Attendance",
#     "LeaveType", "LeaveApplication",
#     "Holiday", "Event", "event_employees",
#     "BankAccount",
#     "Allowance", "Deduction", "PayrollActivity", "PayrollBatch",
#     "PayrollBatchMember", "PayrollForm", "PayrollRun", "PayrollSettings",
#     "PaySlipSetting", "Payslip", "Settlement",
#     "Compensation", "CompensationKind", "CompensationLine", "PaymentMethod",
#     "DeclarationStatus", "ITDeclaration", "ITReturnRequest",
#     "ChatMessage", "ChatPresence",
#     "Post", "PostLike", "PostComment",
#     "CompanyInformation",
#     "Notification", "NotificationType","Ticket",        # ← NEW
#     "TicketMessage", # ← NEW # ← NEW
#     "JobOpening", "Candidate", "Application", "Interview", "Offer", "Onboarding","AutomationSettings",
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
# # from app.models.leave import LeaveType, LeaveApplication   # ✅ fine
# from app.models.company import Company, CompanyScopedMixin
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
# from app.models.company_info import CompanyInformation
# from app.models.notification import Notification, NotificationType
# from app.models.ticket import Ticket, TicketMessage
# from app.models.hiring import (
#     Application, Candidate, Interview, JobOpening, Offer, Onboarding,
# )
# from app.models.automation_settings import AutomationSettings

# # ─── NEW IMPORTS ────────────────────────────────────────────────────────
# from app.models.company import Company, CompanyScopedMixin
# from app.models.billing import (
#     SubscriptionPlan, CompanySubscription, Invoice, Payment,
#     BillingInterval, SubscriptionStatus, InvoiceStatus, PaymentStatus
# )
# from app.models.audit import ActivityLog
# # ────────────────────────────────────────────────────────────────────────

# __all__ = [
#     "Base", "User", "UserRole",
#     "Team", "team_members",
#     "Client", "Project", "ProjectActivity",
#     "Education", "Document", "Attendance",
#     "LeaveType", "LeaveApplication",
#     "Holiday", "Event", "event_employees",
#     "BankAccount",
#     "Allowance", "Deduction", "PayrollActivity", "PayrollBatch",
#     "PayrollBatchMember", "PayrollForm", "PayrollRun", "PayrollSettings",
#     "PaySlipSetting", "Payslip", "Settlement",
#     "Compensation", "CompensationKind", "CompensationLine", "PaymentMethod",
#     "DeclarationStatus", "ITDeclaration", "ITReturnRequest",
#     "ChatMessage", "ChatPresence",
#     "Post", "PostLike", "PostComment",
#     "CompanyInformation",
#     "Notification", "NotificationType",
#     "Ticket", "TicketMessage",
#     "JobOpening", "Candidate", "Application", "Interview", "Offer", "Onboarding", "AutomationSettings",
    
#     # ─── NEW EXPORTS ────────────────────────────────────────────────────
#     "Company", "CompanyScopedMixin",
#     "SubscriptionPlan", "CompanySubscription", "Invoice", "Payment",
#     "BillingInterval", "SubscriptionStatus", "InvoiceStatus", "PaymentStatus",
#     "ActivityLog",
#     # ────────────────────────────────────────────────────────────────────
# ]



# # app/models/__init__.py
# from app.db.base import Base
# from app.models.user import User, UserRole
# from app.models.client import Client
# from app.models.project import Project
# from app.models.project_activity import ProjectActivity
# from app.models.education import Education
# from app.models.document import Document
# from app.models.attendance import Attendance
# from app.models.leave import LeaveType, LeaveApplication
# from app.models.company import Company, CompanyScopedMixin
# from app.models.holiday import Holiday
# from app.models.event import Event, event_employees
# from app.models.bank_account import BankAccount  # noqa: F401

# from app.models.payroll import (
#     Allowance, Deduction, PayrollActivity, PayrollBatch,
#     PayrollBatchMember, PayrollForm, PayrollRun, PayrollSettings,
#     PaySlipSetting, Payslip, Settlement,
# )
# from app.models.compensation import (
#     Compensation, CompensationKind, CompensationLine, PaymentMethod,
# )
# from app.models.it_declaration import (
#     DeclarationStatus, ITDeclaration, ITReturnRequest,
# )
# from app.models.chat import (
#     CallLog, ChatGroup, ChatGroupMember, ChatMessage, ChatPresence,
# )
# from app.models.post import Post, PostLike, PostComment
# from app.models.company_info import CompanyInformation
# from app.models.notification import Notification, NotificationType
# from app.models.ticket import Ticket, TicketMessage
# from app.models.hiring import (
#     Application, Candidate, Interview, JobOpening, Offer, Onboarding,
# )
# from app.models.automation_settings import AutomationSettings
# from app.models.billing import (
#     SubscriptionPlan, Invoice, Payment,
#     BillingInterval, SubscriptionStatus, InvoiceStatus, PaymentStatus,
# )
# from app.models.audit import ActivityLog

# # ✅ NEW — makes create_all build the roles / role_permissions / hr_requests tables
# from app.models.role import Role, RolePermission, RoleKind
# from app.models.hr_request import HrRequest, HrRequestStatus
# from app.models.payment import RazorpayPayment
# from app.models.department import Department
# from app.models.designation import Designation
# from app.models.branch import Branch
# from app.models.team import Team, team_members
# from app.models.employee_org import EmployeeOrg
# from app.models.settings import EmployeeType, IDCardSetting, WorkShift, HolidayPolicy
# from app.models.timesheet import (
#     TimesheetNotificationSettings,
#     TimesheetDepartmentRule,
#     TimesheetProjectRule,
#     TimesheetHourType,
#     TimesheetActivity,
# )
# from app.models.todo import Todo
# from app.models.asset import Asset



# __all__ = [
#     "Base", "User", "UserRole",
#     "Client", "Project", "ProjectActivity",
#     "Education", "Document", "Attendance",
#     "LeaveType", "LeaveApplication",
#     "Holiday", "Event", "event_employees",
#     "BankAccount",
#     "Allowance", "Deduction", "PayrollActivity", "PayrollBatch",
#     "PayrollBatchMember", "PayrollForm", "PayrollRun", "PayrollSettings",
#     "PaySlipSetting", "Payslip", "Settlement",
#     "Compensation", "CompensationKind", "CompensationLine", "PaymentMethod",
#     "DeclarationStatus", "ITDeclaration", "ITReturnRequest",
#     "ChatGroup", "ChatGroupMember", "CallLog",
#     "Post", "PostLike", "PostComment",
#     "CompanyInformation",
#     "Notification", "NotificationType",
#     "Ticket", "TicketMessage",
#     "JobOpening", "Candidate", "Application", "Interview", "Offer", "Onboarding",
#     "AutomationSettings",
#     "CompanyScopedMixin",
#     "SubscriptionPlan", " Subscription", "Invoice", "Payment",
#     "BillingInterval", "SubscriptionStatus", "InvoiceStatus", "PaymentStatus",
#     "ActivityLog",
#     # ✅ NEW
#     "Role", "RolePermission", "RoleKind",
#     "HrRequest", "HrRequestStatus", "RazorpayPayment",
#     "Department", "Designation", "Branch", "Team", "team_members", "EmployeeOrg",
#     "EmployeeType", "IDCardSetting", "WorkShift", "HolidayPolicy"
#         # Timesheet settings
#     "TimesheetNotificationSettings",
#     "TimesheetDepartmentRule",
#     "TimesheetProjectRule",
#     "TimesheetHourType",
#     "TimesheetActivity",
#     # ✅ NEW — To-Do
#     "Todo",
#     "Asset",
# ]



# app/models/__init__.py
from app.db.base import Base
from app.models.user import User, UserRole
from app.models.client import Client
from app.models.project import Project
from app.models.project_activity import ProjectActivity
from app.models.education import Education
from app.models.document import Document
from app.models.attendance import Attendance
from app.models.leave import LeaveType, LeaveApplication
from app.models.company import Company, CompanyScopedMixin
from app.models.holiday import Holiday
from app.models.event import Event, event_employees
from app.models.bank_account import BankAccount  # noqa: F401

from app.models.payroll import (
    Allowance, Deduction, PayrollActivity, PayrollBatch,
    PayrollBatchMember, PayrollForm, PayrollRun, PayrollSettings,
    PaySlipSetting, Payslip, Settlement,
)
from app.models.compensation import (
    Compensation, CompensationKind, CompensationLine, PaymentMethod,
)
from app.models.it_declaration import (
    DeclarationStatus, ITDeclaration, ITReturnRequest,
)
from app.models.chat import (
    CallLog, ChatGroup, ChatGroupMember, ChatMessage, ChatPresence,
)
from app.models.post import Post, PostLike, PostComment
from app.models.company_info import CompanyInformation
from app.models.notification import Notification, NotificationType
from app.models.ticket import Ticket, TicketMessage
from app.models.hiring import (
    Application, Candidate, Interview, JobOpening, Offer, Onboarding,
)
from app.models.automation_settings import AutomationSettings
from app.models.billing import (
    SubscriptionPlan, Invoice, Payment,
    BillingInterval, SubscriptionStatus, InvoiceStatus, PaymentStatus,
)
from app.models.audit import ActivityLog

# ✅ NEW — makes create_all build the roles / role_permissions / hr_requests tables
from app.models.role import Role, RolePermission, RoleKind
from app.models.hr_request import HrRequest, HrRequestStatus
from app.models.payment import RazorpayPayment
from app.models.department import Department
from app.models.designation import Designation
from app.models.branch import Branch
from app.models.team import Team, team_members
from app.models.employee_org import EmployeeOrg
from app.models.settings import EmployeeType, IDCardSetting, WorkShift, HolidayPolicy
from app.models.timesheet import (
    TimesheetNotificationSettings,
    TimesheetDepartmentRule,
    TimesheetProjectRule,
    TimesheetHourType,
    TimesheetActivity,
)
from app.models.todo import Todo
from app.models.asset import Asset
from app.models.user_theme_preference import UserThemePreference
from app.models.employee_location import (
    EmployeeLocationConsent,
    EmployeeLocationOutbox,
    EmployeeLocationSample,
)
from app.models.performance_review import PerformanceReview
from app.models.platform_offer import CompanyOfferResponse, PlatformOffer
from app.models.platform_social import PlatformSocialPost, PlatformSocialSettings
from app.models.website_enquiry import WebsiteEnquiry
from app.models.preboarding import PreboardingInvite, PreboardingDocument
from app.models.people_growth import EmployeeFeedback, EmployeeObjective, EmployeeSkill, InternalTalentRole
from app.models.company_module_access import CompanyModuleAccess
from app.models.ai_document import AIDocument


__all__ = [
    "Base", "User", "UserRole",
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
    "ChatGroup", "ChatGroupMember", "CallLog", "ChatMessage", "ChatPresence",
    "Post", "PostLike", "PostComment",
    "CompanyInformation",
    "Notification", "NotificationType",
    "Ticket", "TicketMessage",
    "JobOpening", "Candidate", "Application", "Interview", "Offer", "Onboarding",
    "AutomationSettings",
    "AIDocument",
    "CompanyScopedMixin",
    "SubscriptionPlan", "Subscription", "Invoice", "Payment",
    "BillingInterval", "SubscriptionStatus", "InvoiceStatus", "PaymentStatus",
    "ActivityLog",
    # ✅ NEW
    "Role", "RolePermission", "RoleKind",
    "HrRequest", "HrRequestStatus", "RazorpayPayment",
    "Department", "Designation", "Branch", "Team", "team_members", "EmployeeOrg",
    "EmployeeType", "IDCardSetting", "WorkShift", "HolidayPolicy",
    # Timesheet settings
    "TimesheetNotificationSettings",
    "TimesheetDepartmentRule",
    "TimesheetProjectRule",
    "TimesheetHourType",
    "TimesheetActivity",
    # ✅ NEW — To-Do + Asset
    "Todo",
    "Asset",
    "UserThemePreference",
    "EmployeeLocationConsent",
    "EmployeeLocationOutbox",
    "EmployeeLocationSample",
    "PerformanceReview",
    "PlatformOffer",
    "CompanyOfferResponse",
    "PlatformSocialPost",
    "PlatformSocialSettings",
    "EmployeeSkill",
    "EmployeeObjective",
    "EmployeeFeedback",
    "InternalTalentRole",
]