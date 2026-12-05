# # app/core/permissions.py
# """
# Single source of truth for permission keys.
# Frontend mirrors this in src/admin/options/roles/permissionsCatalog.js
# """

# PAYROLL = [
#     "payroll.create", "payroll.summary", "payroll.settings",
#     "payroll.ytd_report", "payroll.tds_report", "payroll.pf_report",
#     "payroll.esi_report", "payroll.bank_report", "payroll.pt_report",
#     "payroll.forms", "payroll.submit_process", "payroll.advances_loans",
#     "payroll.it_declarations_report", "payroll.statutory_compliance",
#     "payroll.payslips", "payroll.settlements", "payroll.cash_report",
#     "payroll.cash_requirements", "payroll.allowances_report",
#     "payroll.deductions_report", "payroll.employee_detailed_report",
# ]

# ATTENDANCE = ["attendance.report", "attendance.import"]
# ETDS       = ["etds.report", "etds.import"]

# EMPLOYEES = [
#     "employees.list", "employees.create", "employees.import",
#     "employees.view_compensation", "employees.compensation",
#     "employees.it_declarations", "employees.census_report",
#     "employees.compensation_report", "employees.onboarding",
#     "employees.broadcast_notification", "employees.company_policies",
# ]

# HR_REQUESTS = ["hr.create_request", "hr.my_requests", "hr.company_requests"]

# ADMINISTRATION = [
#     "admin.company_info", "admin.roles", "admin.company_settings",
#     "admin.billing", "admin.users", "admin.login_history",
# ]

# ALL_PERMISSIONS = (
#     PAYROLL + ATTENDANCE + ETDS + EMPLOYEES + HR_REQUESTS + ADMINISTRATION
# )

# PERMISSION_GROUPS = {
#     "Payroll":        PAYROLL,
#     "Attendance":     ATTENDANCE,
#     "eTDS":           ETDS,
#     "Employees":      EMPLOYEES,
#     "HR Requests":    HR_REQUESTS,
#     "Administration": ADMINISTRATION,
# }

# # ─── Role presets ────────────────────────────────────────────────
# # Admin, Super Admin & HR Admin have full access.
# SUPER_ADMIN_PERMS = set(ALL_PERMISSIONS)
# ADMIN_PERMS       = set(ALL_PERMISSIONS)
# HR_ADMIN_PERMS    = set(ALL_PERMISSIONS)
# HR_MANAGER_PERMS  = set(ALL_PERMISSIONS)

# PAYROLL_MANAGER_PERMS = set(
#     PAYROLL
#     + ATTENDANCE
#     + [
#         "employees.list", "employees.view_compensation",
#         "employees.compensation", "employees.it_declarations",
#         "employees.compensation_report",
#         "hr.create_request", "hr.my_requests",
#     ]
# )

# EMPLOYEE_PERMS = {"hr.create_request", "hr.my_requests"}

# ROLE_PRESETS = {
#     "Employee":        EMPLOYEE_PERMS,
#     "HR Manager":      HR_MANAGER_PERMS,
#     "HR Admin":        HR_ADMIN_PERMS,
#     "Payroll Manager": PAYROLL_MANAGER_PERMS,
#     "Admin":           ADMIN_PERMS,
#     "Super Admin":     SUPER_ADMIN_PERMS,
# }

# # Roles that always bypass permission checks in the backend.
# FULL_ACCESS_ROLES = {"admin", "super_admin", "hr_admin", "hr"}



# """
# Single source of truth for permission keys.

# Frontend mirrors this in:
# src/admin/options/roles/permissionsCatalog.js
# """

# # ─── PAYROLL ───────────────────────────────────────────────

# PAYROLL = [
#     "payroll.create",
#     "payroll.summary",
#     "payroll.settings",
#     "payroll.ytd_report",
#     "payroll.tds_report",
#     "payroll.pf_report",
#     "payroll.esi_report",
#     "payroll.bank_report",
#     "payroll.pt_report",
#     "payroll.forms",
#     "payroll.submit_process",
#     "payroll.advances_loans",
#     "payroll.it_declarations_report",
#     "payroll.statutory_compliance",
#     "payroll.payslips",
#     "payroll.settlements",
#     "payroll.cash_report",
#     "payroll.cash_requirements",
#     "payroll.allowances_report",
#     "payroll.deductions_report",
#     "payroll.employee_detailed_report",
# ]

# # ─── ATTENDANCE ────────────────────────────────────────────

# ATTENDANCE = [
#     "attendance.report",
#     "attendance.import",
# ]

# # ─── eTDS ──────────────────────────────────────────────────

# ETDS = [
#     "etds.report",
#     "etds.import",
# ]

# # ─── EMPLOYEES ─────────────────────────────────────────────

# EMPLOYEES = [
#     "employees.list",
#     "employees.create",
#     "employees.import",
#     "employees.view_compensation",
#     "employees.compensation",
#     "employees.it_declarations",
#     "employees.census_report",
#     "employees.compensation_report",
#     "employees.onboarding",
#     "employees.broadcast_notification",
#     "employees.company_policies",
# ]

# # ─── HR REQUESTS ───────────────────────────────────────────

# HR_REQUESTS = [
#     "hr.create_request",
#     "hr.my_requests",
#     "hr.company_requests",
# ]

# # ─── ADMINISTRATION ────────────────────────────────────────

# ADMINISTRATION = [
#     "admin.company_info",
#     "admin.roles",
#     "admin.company_settings",
#     "admin.billing",
#     "admin.users",
#     "admin.login_history",
# ]

# # ─── ALL PERMISSIONS ───────────────────────────────────────

# ALL_PERMISSIONS = list(dict.fromkeys(
#     PAYROLL
#     + ATTENDANCE
#     + ETDS
#     + EMPLOYEES
#     + HR_REQUESTS
#     + ADMINISTRATION
# ))

# # ─── PERMISSION GROUPS ─────────────────────────────────────

# PERMISSION_GROUPS = {
#     "Payroll": PAYROLL,
#     "Attendance": ATTENDANCE,
#     "eTDS": ETDS,
#     "Employees": EMPLOYEES,
#     "HR Requests": HR_REQUESTS,
#     "Administration": ADMINISTRATION,
# }

# # ─── ROLE PRESETS ──────────────────────────────────────────

# SUPER_ADMIN_PERMS = set(ALL_PERMISSIONS)
# ADMIN_PERMS = set(ALL_PERMISSIONS)
# HR_ADMIN_PERMS = set(ALL_PERMISSIONS)
# HR_MANAGER_PERMS = set(ALL_PERMISSIONS)

# PAYROLL_MANAGER_PERMS = set(
#     PAYROLL
#     + ATTENDANCE
#     + [
#         "employees.list",
#         "employees.view_compensation",
#         "employees.compensation",
#         "employees.it_declarations",
#         "employees.compensation_report",
#         "hr.create_request",
#         "hr.my_requests",
#     ]
# )

# EMPLOYEE_PERMS = {
#     "hr.create_request",
#     "hr.my_requests",
# }

# ROLE_PRESETS = {
#     "Employee": EMPLOYEE_PERMS,
#     "HR Manager": HR_MANAGER_PERMS,
#     "HR Admin": HR_ADMIN_PERMS,
#     "Payroll Manager": PAYROLL_MANAGER_PERMS,
#     "Admin": ADMIN_PERMS,
#     "Super Admin": SUPER_ADMIN_PERMS,
# }

# # ─── FULL ACCESS ROLES ─────────────────────────────────────

# FULL_ACCESS_ROLES = {
#     "admin",
#     "super_admin",
#     "hr_admin",
#     "hr",
#     "hr_manager",
# }


# def normalize_role(role) -> str:
#     """
#     Normalize enum/string role values.
#     """
#     if hasattr(role, "value"):
#         role = role.value

#     return str(role or "").strip().lower().replace(" ", "_")


# def has_full_access(role) -> bool:
#     return normalize_role(role) in FULL_ACCESS_ROLES


# def get_role_permissions(role_name: str) -> set[str]:
#     """
#     Return preset permissions for a role.
#     """
#     for name, permissions in ROLE_PRESETS.items():
#         if name.lower() == str(role_name).strip().lower():
#             return set(permissions)

#     return set()

# app/core/permissions.py
"""Single source of truth for permission keys, role presets, and UI groups."""

ALL_PERMISSIONS: list[str] = [
    # employees
    "employees.list", "employees.view", "employees.create", "employees.update",
    "employees.delete", "employees.compensation", "employees.it_declarations",
    "employees.onboarding", "employees.broadcast_notification",
    # attendance
    "attendance.list", "attendance.report", "attendance.manage",
    # hr
    "hr.my_requests", "hr.create_request", "hr.company_requests", "hr.approve_request",
    # payroll
    "payroll.view", "payroll.create", "payroll.summary", "payroll.settings",
    "payroll.payslips", "payroll.settlements", "payroll.forms",
    "payroll.cash_report", "payroll.deductions_report", "payroll.allowances_report",
    # hiring
    "hiring.jobs", "hiring.applications", "hiring.automation",
    # projects
    "projects.list", "projects.create", "projects.update", "projects.delete",
    # admin
    "admin.users", "admin.roles", "admin.company", "admin.settings",
    # platform
    "platform.companies", "platform.plans", "platform.invoices", "platform.payments",
]


# ─────────────────────────────────────────────────────────────
# ✅ PERMISSION_GROUPS
# Grouped permission metadata for the Roles UI (/api/v1/roles/*).
# Each group is a dict with:
#   key         — stable identifier (used in URLs / frontend keys)
#   label       — human-readable label shown in the UI
#   permissions — list of permission keys that belong to this group
#
# The union of every `permissions` list must equal ALL_PERMISSIONS.
# ─────────────────────────────────────────────────────────────
PERMISSION_GROUPS: list[dict] = [
    {
        "key": "employees",
        "label": "Employees",
        "permissions": [
            "employees.list", "employees.view", "employees.create",
            "employees.update", "employees.delete", "employees.compensation",
            "employees.it_declarations", "employees.onboarding",
            "employees.broadcast_notification",
        ],
    },
    {
        "key": "attendance",
        "label": "Attendance",
        "permissions": [
            "attendance.list", "attendance.report", "attendance.manage",
        ],
    },
    {
        "key": "hr",
        "label": "HR Requests & Approvals",
        "permissions": [
            "hr.my_requests", "hr.create_request",
            "hr.company_requests", "hr.approve_request",
        ],
    },
    {
        "key": "payroll",
        "label": "Payroll",
        "permissions": [
            "payroll.view", "payroll.create", "payroll.summary",
            "payroll.settings", "payroll.payslips", "payroll.settlements",
            "payroll.forms", "payroll.cash_report",
            "payroll.deductions_report", "payroll.allowances_report",
        ],
    },
    {
        "key": "hiring",
        "label": "Hiring",
        "permissions": [
            "hiring.jobs", "hiring.applications", "hiring.automation",
        ],
    },
    {
        "key": "projects",
        "label": "Projects",
        "permissions": [
            "projects.list", "projects.create",
            "projects.update", "projects.delete",
        ],
    },
    {
        "key": "admin",
        "label": "Administration",
        "permissions": [
            "admin.users", "admin.roles", "admin.company", "admin.settings",
        ],
    },
    {
        "key": "platform",
        "label": "Platform (Super Admin only)",
        "permissions": [
            "platform.companies", "platform.plans",
            "platform.invoices", "platform.payments",
        ],
    },
]


# ─────────────────────────────────────────────────────────────
# FULL_ACCESS_ROLES
# Roles that bypass granular permission checks in app/api/deps.py.
# ─────────────────────────────────────────────────────────────
FULL_ACCESS_ROLES: set[str] = {
    "super_admin",
    "company_admin",
    "admin",
    "hr_admin"
}


ROLE_PRESETS: dict[str, set[str]] = {
    "super_admin": set(ALL_PERMISSIONS),

    "company_admin": set(ALL_PERMISSIONS) - {"platform.companies", "platform.plans"},

    "admin": set(ALL_PERMISSIONS) - {
        "platform.companies", "platform.plans", "admin.roles",
    },

    "hr_admin": {
        "employees.list", "employees.view", "employees.create", "employees.update",
        "employees.compensation", "employees.it_declarations", "employees.onboarding",
        "employees.broadcast_notification",
        "attendance.list", "attendance.report", "attendance.manage",
        "hr.my_requests", "hr.create_request", "hr.company_requests", "hr.approve_request",
        "payroll.view", "payroll.summary", "payroll.payslips",
        "hiring.jobs", "hiring.applications",
        "projects.list",
    },

    "hr": {
        "employees.list", "employees.view",
        "attendance.list", "attendance.report",
        "hr.my_requests", "hr.create_request", "hr.company_requests",
        "payroll.view", "payroll.payslips",
        "hiring.jobs", "hiring.applications",
        "projects.list",
    },
}