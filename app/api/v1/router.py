# from fastapi import APIRouter

# from app.api.v1.endpoints import (
#     activities,
#     auth,
#     attendance,
#     clients,        # new
#     documents,
#     education,
#     employees,
#     health,
#     leaves,
#     holidays,
#     projects,       # new
#     teams,
#     users,
# )

# api_router = APIRouter()
# api_router.include_router(health.router)
# api_router.include_router(auth.router)
# api_router.include_router(users.router)
# api_router.include_router(employees.router)
# api_router.include_router(clients.router)   # new
# api_router.include_router(projects.router)  # new
# api_router.include_router(activities.router)
# api_router.include_router(education.router)
# api_router.include_router(documents.router)
# api_router.include_router(attendance.router)
# api_router.include_router(leaves.router)
# api_router.include_router(holidays.router)
# api_router.include_router(teams.router)

# # app/api/v1/router.py
# from fastapi import APIRouter

# from app.api.v1.endpoints import (
#     activities,
#     attendance,
#     auth,
#     automation,
#     bank_account,
#     chat,
#     chat_ws,
#     clients,
#     company_info,  
#     compensation,
#     documents,
#     education,
#     employees,
#     events,
#     health,
#     hiring,
#     hiring_public,
#     holidays,
#     it_declaration,
#     leaves,
#     notifications,
#     posts,
#     payroll,
#     projects,
#     teams,
#     tickets, 
#     users,
# )

# api_router = APIRouter()
# api_router.include_router(health.router)
# api_router.include_router(auth.router)
# api_router.include_router(users.router)
# api_router.include_router(employees.router)
# api_router.include_router(clients.router)
# api_router.include_router(projects.router)
# api_router.include_router(activities.router)
# api_router.include_router(education.router)
# api_router.include_router(documents.router)
# api_router.include_router(attendance.router)
# api_router.include_router(leaves.router)
# api_router.include_router(holidays.router)
# api_router.include_router(teams.router)
# api_router.include_router(payroll.router)
# api_router.include_router(events.router)
# api_router.include_router(bank_account.router)
# api_router.include_router(compensation.router)
# api_router.include_router(it_declaration.router)
# api_router.include_router(chat.router)
# api_router.include_router(chat_ws.router)   # ← NEW
# api_router.include_router(posts.router)
# api_router.include_router(company_info.router)  # ← NEW
# api_router.include_router(notifications.router)  # ← NEW
# api_router.include_router(tickets.router)  # ← NEW
# api_router.include_router(hiring.router)
# api_router.include_router(hiring_public.router)
# api_router.include_router(automation.router)



# app/api/v1/router.py
from fastapi import APIRouter

from app.api.v1.endpoints import (
    activities, attendance, auth, automation, bank_account, chat, chat_ws,
    clients, company_info, compensation, documents, education, employees,
    events, health, hiring, hiring_public, holidays, it_declaration,
    leaves, notifications, payroll, platform, posts, projects,
    roles,           # ✅ NEW
    hr,              # ✅ NEW
    teams, tickets, users, payments, org, company_settings,timesheet,todos,  
)


api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(employees.router)
api_router.include_router(clients.router)
api_router.include_router(projects.router)
api_router.include_router(activities.router)
api_router.include_router(education.router)
api_router.include_router(documents.router)
api_router.include_router(attendance.router)
api_router.include_router(leaves.router)
api_router.include_router(holidays.router)
api_router.include_router(teams.router)
api_router.include_router(payroll.router)
api_router.include_router(events.router)
api_router.include_router(bank_account.router)
api_router.include_router(compensation.router)
api_router.include_router(it_declaration.router)
api_router.include_router(chat.router)
api_router.include_router(chat_ws.router)
api_router.include_router(posts.router)
api_router.include_router(company_info.router)
api_router.include_router(notifications.router)
api_router.include_router(tickets.router)
api_router.include_router(hiring.router)
api_router.include_router(hiring_public.router)
api_router.include_router(automation.router)
api_router.include_router(platform.router)

# ✅ NEW
api_router.include_router(roles.router)   # /api/v1/roles
api_router.include_router(hr.router)      # /api/v1/hr
api_router.include_router(payments.router)
api_router.include_router(org.router) 
api_router.include_router(company_settings.router)
api_router.include_router(timesheet.router) 
api_router.include_router(todos.router) 
