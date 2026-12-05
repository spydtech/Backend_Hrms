# from app.api.v1.endpoints import (
#     activities,
#     attendance,
#     auth,
#     clients,
#     documents,
#     education,
#     employees,
#     health,
#     holidays,
#     leaves,
#     projects,
#     teams,
#     users,
# )

# __all__ = [
#     "activities",
#     "attendance",
#     "auth",
#     "clients",
#     "documents",
#     "education",
#     "employees",
#     "health",
#     "holidays",
#     "leaves",
#     "projects",
#     "teams",
#     "users",
# ]


# from app.api.v1.endpoints import (
#     activities,
#     attendance,
#     auth,
#     clients,
#     documents,
#     education,
#     employees,
#     health,
#     holidays,
#     leaves,
#     payroll,
#     projects,
#     teams,
#     users,
# )

# __all__ = [
#     "activities", "attendance", "auth", "clients", "documents", "education",
#     "employees", "health", "holidays", "leaves", "payroll", "projects",
#     "teams", "users",
# ]



# # app/api/v1/endpoints/__init__.py
# from app.api.v1.endpoints import (
#     activities,
#     attendance,
#     auth,
#     bank_account,
#     chat,
#     chat_ws,              # ← NEW
#     clients,
#     company_info,      # ← NEW
#     compensation,
#     documents,
#     education,
#     employees,
#     events,
#     health,
#     holidays,
#     it_declaration,
#     leaves,
#     posts,
#     payroll,
#     projects,
#     teams,
#     users,
# )

# __all__ = [
#     "activities",
#     "attendance",
#     "auth",
#     "bank_account",
#     "chat",
#     "chat_ws",            # ← NEW
#     "clients",
#     "company_info",    # ← NEW
#     "compensation",
#     "documents",
#     "education",
#     "employees",
#     "events",
#     "health",
#     "holidays",
#     "it_declaration",
#     "leaves",
#     "posts",
#     "payroll",
#     "projects",
#     "teams",
#     "users",
# ]

# app/api/v1/endpoints/__init__.py
from app.api.v1.endpoints import (
    activities, attendance, auth, automation, bank_account, chat, chat_ws,
    clients, company_info, compensation, documents, education, employees,
    events, health, hiring, hiring_public, holidays, it_declaration,
    leaves, notifications, payroll, platform, posts, projects, theme_preferences,
    billing,
    roles,          # ✅ NEW
    hr, locations, performance,  # ✅ NEW
    teams, tickets, users, payments, org,timesheet, ai_assistant
)

__all__ = [
    "activities", "attendance", "auth", "automation", "bank_account",
    "chat", "chat_ws", "clients", "company_info", "compensation",
    "documents", "education", "employees", "events", "health",
    "hiring", "hiring_public", "holidays", "it_declaration", "leaves",
    "notifications", "payroll", "platform", "posts", "projects",
    "theme_preferences",
    "billing",
    "ai_assistant",
    "locations",
    "performance",
    "roles",        # ✅ NEW
    "hr",           # ✅ NEW
    "teams", "tickets", "users", "payments", "org", "timesheet", 
]