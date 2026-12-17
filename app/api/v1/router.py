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
from fastapi import APIRouter, Depends
from app.api.deps import require_service

from app.api.v1.endpoints import (
    accounts,
    activities, attendance, auth, automation, bank_account, chat, chat_ws,
    clients, company_info, compensation, documents, education, employees,
    events, health, hiring, hiring_public, holidays, it_declaration, billing,
    leaves, locations, notifications, payroll, performance, people_growth, platform, posts, projects, theme_preferences,
    roles,           # ✅ NEW
    hr,              # ✅ NEW
    ai_assistant,
    teams, tickets, users, payments, org, company_settings,timesheet,todos, assets, support, appreciation, website_enquiries, preboarding
)


api_router = APIRouter()
api_router.include_router(accounts.router)
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(employees.router)
api_router.include_router(clients.router, dependencies=[Depends(require_service("projects"))])
api_router.include_router(projects.router, dependencies=[Depends(require_service("projects"))])
api_router.include_router(activities.router)
api_router.include_router(education.router)
api_router.include_router(documents.router)
api_router.include_router(attendance.router, dependencies=[Depends(require_service("attendance"))])
api_router.include_router(leaves.router)
api_router.include_router(holidays.router)
api_router.include_router(teams.router, dependencies=[Depends(require_service("projects"))])
api_router.include_router(payroll.router)
api_router.include_router(events.router, dependencies=[Depends(require_service("social"))])
api_router.include_router(bank_account.router)
api_router.include_router(compensation.router)
api_router.include_router(it_declaration.router)
api_router.include_router(chat.router, dependencies=[Depends(require_service("social"))])
api_router.include_router(chat_ws.router)
api_router.include_router(posts.router, dependencies=[Depends(require_service("social"))])
api_router.include_router(company_info.router)
api_router.include_router(notifications.router)
api_router.include_router(tickets.router)
api_router.include_router(theme_preferences.router)
api_router.include_router(locations.router, dependencies=[Depends(require_service("attendance"))])
api_router.include_router(performance.router)
api_router.include_router(people_growth.router)
api_router.include_router(hiring.router, dependencies=[Depends(require_service("hiring"))])
api_router.include_router(hiring_public.router)
api_router.include_router(automation.router)
api_router.include_router(platform.router)
api_router.include_router(billing.router)
api_router.include_router(ai_assistant.router)

# ✅ NEW
api_router.include_router(roles.router)   # /api/v1/roles
api_router.include_router(hr.router)      # /api/v1/hr
api_router.include_router(payments.router)
api_router.include_router(org.router) 
api_router.include_router(company_settings.router)
api_router.include_router(timesheet.router) 
api_router.include_router(todos.router) 
api_router.include_router(assets.router)
api_router.include_router(support.router)
api_router.include_router(appreciation.router)
api_router.include_router(website_enquiries.router)
api_router.include_router(preboarding.router)
