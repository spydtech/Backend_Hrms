# import logging

# from sqlalchemy import select

# from app.core.config import settings
# from app.core.security import hash_password
# from app.db.session import SessionLocal
# from app.models.leave import LeaveType, LeaveTypeName
# from app.models.user import UserRole
# from app.repositories.user_repository import UserRepository

# logger = logging.getLogger(__name__)


# DEFAULT_LEAVE_TYPES = [
#     {
#         "name": LeaveTypeName.casual,
#         "display_name": "Casual Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 1.0,
#         "continuous_leaves_allowed": 1,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.sick,
#         "display_name": "Sick Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 1.0,
#         "continuous_leaves_allowed": 1,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.earned,
#         "display_name": "Earned Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 1.0,
#         "continuous_leaves_allowed": 1,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
# ]


# async def seed_super_admin() -> None:
#     async with SessionLocal() as session:
#         repo = UserRepository(session)
#         existing = await repo.get_by_email(settings.SUPER_ADMIN_EMAIL)
#         if existing:
#             logger.info("Super admin already exists: %s", existing.email)
#             return

#         user = await repo.create(
#             name=settings.SUPER_ADMIN_NAME,
#             email=settings.SUPER_ADMIN_EMAIL,
#             hashed_password=hash_password(settings.SUPER_ADMIN_PASSWORD),
#             role=UserRole.super_admin,
#             is_active=True,
#         )
#         user.employee_id = f"SA{user.id:05d}"
#         await session.commit()
#         logger.warning(
#             "✅ Super admin created → email=%s password=%s",
#             settings.SUPER_ADMIN_EMAIL,
#             settings.SUPER_ADMIN_PASSWORD,
#         )


# async def seed_leave_types() -> None:
#     async with SessionLocal() as session:
#         for cfg in DEFAULT_LEAVE_TYPES:
#             existing = await session.execute(
#                 select(LeaveType).where(LeaveType.name == cfg["name"])
#             )
#             if existing.scalar_one_or_none():
#                 logger.info("Leave type already exists: %s", cfg["name"].value)
#                 continue

#             session.add(LeaveType(**cfg))
#             logger.info("Seeded leave type: %s", cfg["name"].value)

#         await session.commit()




# # app/core/seed.py
# import logging

# from sqlalchemy import select

# from app.core.config import settings
# from app.core.security import hash_password
# from app.db.session import SessionLocal
# from app.models.leave import LeaveType, LeaveTypeName
# from app.models.user import UserRole
# from app.repositories.user_repository import UserRepository

# logger = logging.getLogger(__name__)


# DEFAULT_LEAVE_TYPES = [
#     {
#         "name": LeaveTypeName.casual,
#         "display_name": "Casual Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.sick,
#         "display_name": "Sick Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.earned,
#         "display_name": "Earned Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
# ]


# async def seed_super_admin() -> None:
#     async with SessionLocal() as session:
#         repo = UserRepository(session)
#         existing = await repo.get_by_email(settings.SUPER_ADMIN_EMAIL)
#         if existing:
#             logger.info("Super admin already exists: %s", existing.email)
#             return

#         user = await repo.create(
#             name=settings.SUPER_ADMIN_NAME,
#             email=settings.SUPER_ADMIN_EMAIL,
#             hashed_password=hash_password(settings.SUPER_ADMIN_PASSWORD),
#             role=UserRole.super_admin,
#             is_active=True,
#         )
#         user.employee_id = f"SA{user.id:05d}"
#         await session.commit()
#         logger.warning(
#             "✅ Super admin created → email=%s password=%s",
#             settings.SUPER_ADMIN_EMAIL,
#             settings.SUPER_ADMIN_PASSWORD,
#         )


# async def seed_leave_types() -> None:
#     async with SessionLocal() as session:
#         for cfg in DEFAULT_LEAVE_TYPES:
#             existing = await session.execute(
#                 select(LeaveType).where(LeaveType.name == cfg["name"])
#             )
#             record = existing.scalar_one_or_none()

#             if record:
#                 changed = False
#                 for key in ("continuous_leaves_allowed", "max_leaves_per_month"):
#                     if getattr(record, key) != cfg[key]:
#                         setattr(record, key, cfg[key])
#                         changed = True
#                 if changed:
#                     logger.info(
#                         "Updated limits for leave type %s: max_per_month=%s continuous=%s",
#                         cfg["name"].value,
#                         cfg["max_leaves_per_month"],
#                         cfg["continuous_leaves_allowed"],
#                     )
#                 else:
#                     logger.info("Leave type already exists: %s", cfg["name"].value)
#                 continue

#             session.add(LeaveType(**cfg))
#             logger.info("Seeded leave type: %s", cfg["name"].value)

#         await session.commit()




# # app/core/seed.py
# import logging

# from sqlalchemy import select

# from app.core.config import settings
# from app.core.security import hash_password
# from app.db.session import SessionLocal
# from app.models.leave import LeaveType, LeaveTypeName
# from app.models.user import UserRole
# from app.repositories.user_repository import UserRepository
# from app.models.billing import SubscriptionPlan, BillingInterval

# logger = logging.getLogger(__name__)


# DEFAULT_LEAVE_TYPES = [
#     {
#         "name": LeaveTypeName.casual,
#         "display_name": "Casual Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.sick,
#         "display_name": "Sick Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.earned,
#         "display_name": "Earned Leave",
#         "description": "This is a Default Description for the Leave Type. You can customize this",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
# ]


# async def seed_super_admin() -> None:
#     async with SessionLocal() as session:
#         repo = UserRepository(session)
#         existing = await repo.get_by_email(settings.SUPER_ADMIN_EMAIL)
#         if existing:
#             logger.info("Super admin already exists: %s", existing.email)
#             return

#         user = await repo.create(
#             name=settings.SUPER_ADMIN_NAME,
#             email=settings.SUPER_ADMIN_EMAIL,
#             hashed_password=hash_password(settings.SUPER_ADMIN_PASSWORD),
#             role=UserRole.super_admin,
#             is_active=True,
#         )
#         user.employee_id = f"SA{user.id:05d}"
#         await session.commit()
#         logger.warning(
#             "✅ Super admin created → email=%s password=%s",
#             settings.SUPER_ADMIN_EMAIL,
#             settings.SUPER_ADMIN_PASSWORD,
#         )


# async def seed_leave_types() -> None:
#     async with SessionLocal() as session:
#         for cfg in DEFAULT_LEAVE_TYPES:
#             existing = await session.execute(
#                 select(LeaveType).where(LeaveType.name == cfg["name"])
#             )
#             record = existing.scalar_one_or_none()

#             if record:
#                 changed = False
#                 for key in ("continuous_leaves_allowed", "max_leaves_per_month"):
#                     if getattr(record, key) != cfg[key]:
#                         setattr(record, key, cfg[key])
#                         changed = True
#                 if changed:
#                     logger.info(
#                         "Updated limits for leave type %s: max_per_month=%s continuous=%s",
#                         cfg["name"].value,
#                         cfg["max_leaves_per_month"],
#                         cfg["continuous_leaves_allowed"],
#                     )
#                 else:
#                     logger.info("Leave type already exists: %s", cfg["name"].value)
#                 continue

#             session.add(LeaveType(**cfg))
#             logger.info("Seeded leave type: %s", cfg["name"].value)

#         await session.commit()

# async def seed_plans() -> None:
#     async with SessionLocal() as session:
#         plans = [
#             dict(name="Starter", code="starter", price=999, interval=BillingInterval.monthly,
#                  max_employees=25, max_admins=2, trial_days=14,
#                  features={"payroll": False, "attendance": True, "leave": True}),
#             dict(name="Growth", code="growth", price=2999, interval=BillingInterval.monthly,
#                  max_employees=100, max_admins=5, trial_days=14,
#                  features={"payroll": True, "attendance": True, "leave": True,
#                            "tickets": True, "hiring": True}),
#             dict(name="Enterprise", code="enterprise", price=9999, interval=BillingInterval.monthly,
#                  max_employees=1000, max_admins=20, trial_days=30,
#                  features={"payroll": True, "attendance": True, "leave": True,
#                            "tickets": True, "hiring": True, "api": True}),
#         ]
#         for p in plans:
#             exists = (await session.execute(
#                 select(SubscriptionPlan.id).where(SubscriptionPlan.code == p["code"])
#             )).scalar_one_or_none()
#             if not exists:
#                 session.add(SubscriptionPlan(**p))
#         await session.commit()
#         logger.info("Seeded default subscription plans.")





# # app/core/seed.py
# import logging

# from sqlalchemy import select

# from app.core.config import settings
# from app.core.security import hash_password
# from app.db.session import SessionLocal
# from app.models.leave import LeaveType, LeaveTypeName
# from app.models.user import UserRole
# from app.repositories.user_repository import UserRepository
# from app.models.billing import SubscriptionPlan, BillingInterval

# logger = logging.getLogger(__name__)


# DEFAULT_LEAVE_TYPES = [
#     {
#         "name": LeaveTypeName.casual,
#         "display_name": "Casual Leave",
#         "description": "Default casual leave policy",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.sick,
#         "display_name": "Sick Leave",
#         "description": "Default sick leave policy",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.earned,
#         "display_name": "Earned Leave",
#         "description": "Default earned leave policy",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
# ]


# async def seed_leave_types_for_company(session, company_id: int) -> None:
#     """✅ Seed the 3 default leave types for a specific company.
#     Idempotent — skips types that already exist for that company."""
#     for cfg in DEFAULT_LEAVE_TYPES:
#         existing = await session.execute(
#             select(LeaveType).where(
#                 LeaveType.company_id == company_id,
#                 LeaveType.name == cfg["name"],
#             )
#         )
#         if existing.scalar_one_or_none():
#             continue
#         session.add(LeaveType(**cfg, company_id=company_id))
#         logger.info("Seeded leave type %s for company %s", cfg["name"].value, company_id)
#     # Note: no commit here — caller commits


# # Keep this for the startup seed (assigns all missing types to company 1 as a fallback)
# async def seed_leave_types() -> None:
#     """Ensure the DEFAULT company (id=1) has all leave types. Also migrates
#     any globally-created types that still have NULL company_id to company 1."""
#     async with SessionLocal() as session:
#         # Backward compatibility: attach orphans to company 1
#         orphans = await session.execute(
#             select(LeaveType).where(LeaveType.company_id.is_(None))
#         )
#         for t in orphans.scalars().all():
#             t.company_id = 1

#         await seed_leave_types_for_company(session, company_id=1)
#         await session.commit()


# async def seed_super_admin() -> None:
#     async with SessionLocal() as session:
#         repo = UserRepository(session)
#         existing = await repo.get_by_email(settings.SUPER_ADMIN_EMAIL)
#         if existing:
#             return
#         user = await repo.create(
#             name=settings.SUPER_ADMIN_NAME,
#             email=settings.SUPER_ADMIN_EMAIL,
#             hashed_password=hash_password(settings.SUPER_ADMIN_PASSWORD),
#             role=UserRole.super_admin,
#             is_active=True,
#         )
#         user.employee_id = f"SA{user.id:05d}"
#         await session.commit()
#         logger.warning(
#             "✅ Super admin created → email=%s password=%s",
#             settings.SUPER_ADMIN_EMAIL,
#             settings.SUPER_ADMIN_PASSWORD,
#         )


# async def seed_plans() -> None:
#     async with SessionLocal() as session:
#         plans = [
#             dict(name="Starter", code="starter", price=999, interval=BillingInterval.monthly,
#                  max_employees=25, max_admins=2, trial_days=14,
#                  features={"payroll": False, "attendance": True, "leave": True}),
#             dict(name="Growth", code="growth", price=2999, interval=BillingInterval.monthly,
#                  max_employees=100, max_admins=5, trial_days=14,
#                  features={"payroll": True, "attendance": True, "leave": True,
#                            "tickets": True, "hiring": True}),
#             dict(name="Enterprise", code="enterprise", price=9999, interval=BillingInterval.monthly,
#                  max_employees=1000, max_admins=20, trial_days=30,
#                  features={"payroll": True, "attendance": True, "leave": True,
#                            "tickets": True, "hiring": True, "api": True}),
#         ]
#         for p in plans:
#             exists = (await session.execute(
#                 select(SubscriptionPlan.id).where(SubscriptionPlan.code == p["code"])
#             )).scalar_one_or_none()
#             if not exists:
#                 session.add(SubscriptionPlan(**p))
#         await session.commit()
#         logger.info("Seeded default subscription plans.")



# # app/core/seed.py
# import logging

# from sqlalchemy import select

# from app.core.config import settings
# from app.core.security import hash_password
# from app.db.session import SessionLocal
# from app.models.leave import LeaveType, LeaveTypeName
# from app.models.user import UserRole
# from app.repositories.user_repository import UserRepository
# from app.models.billing import SubscriptionPlan, BillingInterval

# # ✅ NEW — needed by seed_roles
# from app.core.permissions import ALL_PERMISSIONS, ROLE_PRESETS
# from app.models.role import Role, RolePermission, RoleKind

# logger = logging.getLogger(__name__)


# DEFAULT_LEAVE_TYPES = [
#     {
#         "name": LeaveTypeName.casual,
#         "display_name": "Casual Leave",
#         "description": "Default casual leave policy",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.sick,
#         "display_name": "Sick Leave",
#         "description": "Default sick leave policy",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
#     {
#         "name": LeaveTypeName.earned,
#         "display_name": "Earned Leave",
#         "description": "Default earned leave policy",
#         "leaves_per_year": 12.0,
#         "weekends_between_leave": False,
#         "holidays_between_leave": False,
#         "accrual_enabled": True,
#         "accrual_frequency": "monthly",
#         "accrual_period": "No",
#         "allowed_under_probation": False,
#         "allowed_under_notice_period": False,
#         "encashment_allowed": True,
#         "max_encashment_days": 15,
#         "carry_forward_allowed": True,
#         "carry_forward_limit": 15,
#         "max_leaves_per_month": 12.0,
#         "continuous_leaves_allowed": 12,
#         "negative_leaves_allowed": False,
#         "future_dated_allowed": True,
#         "future_dated_after_days": 0,
#         "backdated_allowed": True,
#         "backdated_up_to_days": 15,
#         "next_year_till_month": "January",
#     },
# ]


# async def seed_leave_types_for_company(session, company_id: int) -> None:
#     existing_names = set(
#         (
#             await session.execute(
#                 select(LeaveType.name).where(LeaveType.company_id == company_id)
#             )
#         )
#         .scalars()
#         .all()
#     )
#     for cfg in DEFAULT_LEAVE_TYPES:
#         if cfg["name"] in existing_names:
#             continue
#         session.add(LeaveType(**cfg, company_id=company_id))
#         existing_names.add(cfg["name"])
#         logger.info(
#             "Seeded leave type %s for company %s", cfg["name"].value, company_id
#         )


# async def seed_leave_types() -> None:
#     async with SessionLocal() as session:
#         existing_names = set(
#             (
#                 await session.execute(
#                     select(LeaveType.name).where(LeaveType.company_id == 1)
#                 )
#             )
#             .scalars()
#             .all()
#         )
#         orphans = (
#             (
#                 await session.execute(
#                     select(LeaveType).where(LeaveType.company_id.is_(None))
#                 )
#             )
#             .scalars()
#             .all()
#         )
#         for t in orphans:
#             if t.name in existing_names:
#                 logger.warning(
#                     "Deleting orphan leave type %s — company 1 already has it",
#                     t.name.value if hasattr(t.name, "value") else t.name,
#                 )
#                 await session.delete(t)
#             else:
#                 t.company_id = 1
#                 existing_names.add(t.name)
#                 logger.info(
#                     "Attached orphan leave type %s to company 1",
#                     t.name.value if hasattr(t.name, "value") else t.name,
#                 )
#         await seed_leave_types_for_company(session, company_id=1)
#         await session.commit()


# async def seed_super_admin() -> None:
#     async with SessionLocal() as session:
#         repo = UserRepository(session)
#         existing = await repo.get_by_email(settings.SUPER_ADMIN_EMAIL)
#         if existing:
#             return
#         user = await repo.create(
#             name=settings.SUPER_ADMIN_NAME,
#             email=settings.SUPER_ADMIN_EMAIL,
#             hashed_password=hash_password(settings.SUPER_ADMIN_PASSWORD),
#             role=UserRole.super_admin,
#             is_active=True,
#         )
#         user.employee_id = f"SA{user.id:05d}"
#         await session.commit()
#         logger.warning(
#             "✅ Super admin created → email=%s password=%s",
#             settings.SUPER_ADMIN_EMAIL,
#             settings.SUPER_ADMIN_PASSWORD,
#         )


# # async def seed_plans() -> None:
# #     async with SessionLocal() as session:
# #         plans = [
# #             dict(
# #                 name="Starter",
# #                 code="starter",
# #                 price=999,
# #                 interval=BillingInterval.monthly,
# #                 max_employees=25,
# #                 max_admins=2,
# #                 trial_days=14,
# #                 features={"payroll": False, "attendance": True, "leave": True},
# #             ),
# #             dict(
# #                 name="Growth",
# #                 code="growth",
# #                 price=2999,
# #                 interval=BillingInterval.monthly,
# #                 max_employees=100,
# #                 max_admins=5,
# #                 trial_days=14,
# #                 features={
# #                     "payroll": True,
# #                     "attendance": True,
# #                     "leave": True,
# #                     "tickets": True,
# #                     "hiring": True,
# #                 },
# #             ),
# #             dict(
# #                 name="Enterprise",
# #                 code="enterprise",
# #                 price=9999,
# #                 interval=BillingInterval.monthly,
# #                 max_employees=1000,
# #                 max_admins=20,
# #                 trial_days=30,
# #                 features={
# #                     "payroll": True,
# #                     "attendance": True,
# #                     "leave": True,
# #                     "tickets": True,
# #                     "hiring": True,
# #                     "api": True,
# #                 },
# #             ),
# #         ]
# #         for p in plans:
# #             exists = (
# #                 await session.execute(
# #                     select(SubscriptionPlan.id).where(
# #                         SubscriptionPlan.code == p["code"]
# #                     )
# #                 )
# #             ).scalar_one_or_none()
# #             if not exists:
# #                 session.add(SubscriptionPlan(**p))
# #         await session.commit()
# #         logger.info("Seeded default subscription plans.")



# # app/core/seed.py  — replace the seed_plans() function

# # async def seed_plans() -> None:
#     async with SessionLocal() as session:
#         plans = [
#             dict(
#                 name="Starter",
#                 code="starter",
#                 price=999,
#                 currency="INR",
#                 interval=BillingInterval.monthly,
#                 # Per-user pricing: 999 covers up to 10 seats; ₹99/seat after
#                 per_user_pricing=True,
#                 included_employees=10,
#                 per_employee_price=99,
#                 max_employees=25,
#                 max_admins=2,
#                 trial_days=14,
#                 service_prices={
#                     "payroll": 499,
#                     "attendance": 199,
#                 },
#                 features={"payroll": False, "attendance": True, "leave": True},
#             ),
#             dict(
#                 name="Growth",
#                 code="growth",
#                 price=2999,
#                 currency="INR",
#                 interval=BillingInterval.monthly,
#                 per_user_pricing=True,
#                 included_employees=25,
#                 per_employee_price=79,
#                 max_employees=100,
#                 max_admins=5,
#                 trial_days=14,
#                 service_prices={
#                     "payroll": 999,
#                     "attendance": 399,
#                     "tickets": 299,
#                     "hiring": 499,
#                 },
#                 features={
#                     "payroll": True,
#                     "attendance": True,
#                     "leave": True,
#                     "tickets": True,
#                     "hiring": True,
#                 },
#             ),
#             dict(
#                 name="Enterprise",
#                 code="enterprise",
#                 price=9999,
#                 currency="INR",
#                 interval=BillingInterval.monthly,
#                 per_user_pricing=True,
#                 included_employees=100,
#                 per_employee_price=49,
#                 max_employees=1000,
#                 max_admins=20,
#                 trial_days=30,
#                 service_prices={
#                     "payroll": 1999,
#                     "attendance": 799,
#                     "tickets": 599,
#                     "hiring": 999,
#                     "api": 1499,
#                 },
#                 features={
#                     "payroll": True,
#                     "attendance": True,
#                     "leave": True,
#                     "tickets": True,
#                     "hiring": True,
#                     "api": True,
#                 },
#             ),
#         ]

#         for p in plans:
#             exists = (
#                 await session.execute(
#                     select(SubscriptionPlan.id).where(
#                         SubscriptionPlan.code == p["code"]
#                     )
#                 )
#             ).scalar_one_or_none()

#             if not exists:
#                 session.add(SubscriptionPlan(**p))
#             else:
#                 # Backfill new fields on existing plans
#                 plan = (
#                     await session.execute(
#                         select(SubscriptionPlan).where(
#                             SubscriptionPlan.code == p["code"]
#                         )
#                     )
#                 ).scalar_one()
#                 if plan.service_prices is None:
#                     plan.service_prices = {}
#                 for field in (
#                     "per_user_pricing",
#                     "included_employees",
#                     "per_employee_price",
#                     "service_prices",
#                 ):
#                     if getattr(plan, field) in (None, 0, {}):
#                         setattr(plan, field, p.get(field))

#         await session.commit()
#         logger.info("Seeded / updated subscription plans.")
# # ─────────────────────────────────────────────────────────────
# # ✅ NEW: Role seeding — this is what makes /api/v1/roles work
# # ─────────────────────────────────────────────────────────────


# # app/core/seed.py — replace seed_plans()
# async def seed_plans() -> None:
#     async with SessionLocal() as session:
#         plans = [
#             dict(
#                 name="Starter",
#                 code="starter",
#                 price=0,  # base is 0 — everything is per-user
#                 currency="INR",
#                 interval=BillingInterval.monthly,
#                 per_user_pricing=True,
#                 included_employees=0,
#                 per_employee_price=99,
#                 max_employees=25,
#                 max_admins=2,
#                 trial_days=0,  # ← no trial
#                 service_prices={"payroll": 0, "attendance": 0},
#                 features={"payroll": False, "attendance": True, "leave": True},
#             ),
#             dict(
#                 name="Growth",
#                 code="growth",
#                 price=0,
#                 currency="INR",
#                 interval=BillingInterval.monthly,
#                 per_user_pricing=True,
#                 included_employees=0,
#                 per_employee_price=79,
#                 max_employees=100,
#                 max_admins=5,
#                 trial_days=0,
#                 service_prices={"payroll": 999, "attendance": 0, "tickets": 299, "hiring": 499},
#                 features={"payroll": True, "attendance": True, "leave": True, "tickets": True, "hiring": True},
#             ),
#             dict(
#                 name="Enterprise",
#                 code="enterprise",
#                 price=0,
#                 currency="INR",
#                 interval=BillingInterval.monthly,
#                 per_user_pricing=True,
#                 included_employees=0,
#                 per_employee_price=49,
#                 max_employees=1000,
#                 max_admins=20,
#                 trial_days=0,
#                 service_prices={"payroll": 1999, "attendance": 0, "tickets": 599, "hiring": 999, "api": 1499},
#                 features={"payroll": True, "attendance": True, "leave": True, "tickets": True, "hiring": True, "api": True},
#             ),
#         ]

#         for p in plans:
#             exists = (
#                 await session.execute(
#                     select(SubscriptionPlan).where(SubscriptionPlan.code == p["code"])
#                 )
#             ).scalar_one_or_none()
#             if not exists:
#                 session.add(SubscriptionPlan(**p))
#             else:
#                 for k, v in p.items():
#                     setattr(exists, k, v)
#         await session.commit()
#         logger.info("Seeded / updated subscription plans (per-user, no trials).")
        
        
# async def seed_roles_for_company(session, company_id: int) -> None:
#     """Create the 5 system roles with their default permissions.
#     Idempotent — existing roles are left untouched."""
#     for role_name, perms in ROLE_PRESETS.items():
#         exists = (
#             await session.execute(
#                 select(Role).where(
#                     Role.company_id == company_id, Role.name == role_name
#                 )
#             )
#         ).scalar_one_or_none()
#         if exists:
#             continue

#         role = Role(
#             company_id=company_id,
#             name=role_name,
#             description=f"System role: {role_name}",
#             kind=RoleKind.system.value,
#         )
#         session.add(role)
#         await session.flush()

#         for key in ALL_PERMISSIONS:
#             session.add(
#                 RolePermission(
#                     role_id=role.id,
#                     permission_key=key,
#                     allowed=(key in perms),
#                 )
#             )
#         logger.info("Seeded role %s for company %s", role_name, company_id)


# async def seed_roles() -> None:
#     """Startup helper — seed roles for the default company (id=1)."""
#     async with SessionLocal() as session:
#         await seed_roles_for_company(session, company_id=1)
#         await session.commit()
#         logger.info("Seeded default roles for company 1.")






# app/core/seed.py
import logging

from sqlalchemy import select

from app.core.config import settings
from app.core.permissions import ALL_PERMISSIONS, ROLE_PRESETS
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.billing import BillingInterval, SubscriptionPlan
from app.models.leave import LeaveType, LeaveTypeName
from app.models.role import Role, RoleKind, RolePermission
from app.models.user import UserRole
from app.repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


DEFAULT_LEAVE_TYPES = [
    {
        "name": LeaveTypeName.casual,
        "display_name": "Casual Leave",
        "description": "Default casual leave policy",
        "leaves_per_year": 12.0,
        "weekends_between_leave": False,
        "holidays_between_leave": False,
        "accrual_enabled": True,
        "accrual_frequency": "monthly",
        "accrual_period": "No",
        "allowed_under_probation": False,
        "allowed_under_notice_period": False,
        "encashment_allowed": True,
        "max_encashment_days": 15,
        "carry_forward_allowed": True,
        "carry_forward_limit": 15,
        "max_leaves_per_month": 12.0,
        "continuous_leaves_allowed": 12,
        "negative_leaves_allowed": False,
        "future_dated_allowed": True,
        "future_dated_after_days": 0,
        "backdated_allowed": True,
        "backdated_up_to_days": 15,
        "next_year_till_month": "January",
    },
    {
        "name": LeaveTypeName.sick,
        "display_name": "Sick Leave",
        "description": "Default sick leave policy",
        "leaves_per_year": 12.0,
        "weekends_between_leave": False,
        "holidays_between_leave": False,
        "accrual_enabled": True,
        "accrual_frequency": "monthly",
        "accrual_period": "No",
        "allowed_under_probation": False,
        "allowed_under_notice_period": False,
        "encashment_allowed": True,
        "max_encashment_days": 15,
        "carry_forward_allowed": True,
        "carry_forward_limit": 15,
        "max_leaves_per_month": 12.0,
        "continuous_leaves_allowed": 12,
        "negative_leaves_allowed": False,
        "future_dated_allowed": True,
        "future_dated_after_days": 0,
        "backdated_allowed": True,
        "backdated_up_to_days": 15,
        "next_year_till_month": "January",
    },
    {
        "name": LeaveTypeName.earned,
        "display_name": "Earned Leave",
        "description": "Default earned leave policy",
        "leaves_per_year": 12.0,
        "weekends_between_leave": False,
        "holidays_between_leave": False,
        "accrual_enabled": True,
        "accrual_frequency": "monthly",
        "accrual_period": "No",
        "allowed_under_probation": False,
        "allowed_under_notice_period": False,
        "encashment_allowed": True,
        "max_encashment_days": 15,
        "carry_forward_allowed": True,
        "carry_forward_limit": 15,
        "max_leaves_per_month": 12.0,
        "continuous_leaves_allowed": 12,
        "negative_leaves_allowed": False,
        "future_dated_allowed": True,
        "future_dated_after_days": 0,
        "backdated_allowed": True,
        "backdated_up_to_days": 15,
        "next_year_till_month": "January",
    },
]


async def seed_leave_types_for_company(session, company_id: int) -> None:
    existing_names = set(
        (await session.execute(select(LeaveType.name).where(LeaveType.company_id == company_id)))
        .scalars().all()
    )
    for cfg in DEFAULT_LEAVE_TYPES:
        if cfg["name"] in existing_names:
            continue
        session.add(LeaveType(**cfg, company_id=company_id))
        existing_names.add(cfg["name"])
        logger.info("Seeded leave type %s for company %s", cfg["name"].value, company_id)


async def seed_leave_types() -> None:
    async with SessionLocal() as session:
        existing_names = set(
            (await session.execute(select(LeaveType.name).where(LeaveType.company_id == 1)))
            .scalars().all()
        )
        orphans = (
            (await session.execute(select(LeaveType).where(LeaveType.company_id.is_(None))))
            .scalars().all()
        )
        for t in orphans:
            if t.name in existing_names:
                await session.delete(t)
            else:
                t.company_id = 1
                existing_names.add(t.name)
        await seed_leave_types_for_company(session, company_id=1)
        await session.commit()


async def seed_super_admin() -> None:
    async with SessionLocal() as session:
        repo = UserRepository(session)
        existing = await repo.get_by_email(settings.SUPER_ADMIN_EMAIL)
        if existing:
            return
        user = await repo.create(
            name=settings.SUPER_ADMIN_NAME,
            email=settings.SUPER_ADMIN_EMAIL,
            hashed_password=hash_password(settings.SUPER_ADMIN_PASSWORD),
            role=UserRole.super_admin,
            is_active=True,
        )
        user.employee_id = f"SA{user.id:05d}"
        await session.commit()
        logger.warning(
            "✅ Super admin created → email=%s password=%s",
            settings.SUPER_ADMIN_EMAIL, settings.SUPER_ADMIN_PASSWORD,
        )


async def seed_plans() -> None:
    async with SessionLocal() as session:
        plans = [
            dict(
                name="Starter", code="starter", price=0, currency="INR",
                interval=BillingInterval.monthly, per_user_pricing=True,
                included_employees=0, per_employee_price=99,
                max_employees=25, max_admins=2, trial_days=0,
                service_prices={"payroll": 0, "attendance": 0},
                features={"payroll": False, "attendance": True, "leave": True},
            ),
            dict(
                name="Growth", code="growth", price=0, currency="INR",
                interval=BillingInterval.monthly, per_user_pricing=True,
                included_employees=0, per_employee_price=79,
                max_employees=100, max_admins=5, trial_days=0,
                service_prices={"payroll": 999, "attendance": 0, "tickets": 299, "hiring": 499},
                features={"payroll": True, "attendance": True, "leave": True, "tickets": True, "hiring": True},
            ),
            dict(
                name="Enterprise", code="enterprise", price=0, currency="INR",
                interval=BillingInterval.monthly, per_user_pricing=True,
                included_employees=0, per_employee_price=49,
                max_employees=1000, max_admins=20, trial_days=0,
                service_prices={"payroll": 1999, "attendance": 0, "tickets": 599, "hiring": 999, "api": 1499},
                features={"payroll": True, "attendance": True, "leave": True, "tickets": True, "hiring": True, "api": True},
            ),
        ]
        for p in plans:
            existing = (
                await session.execute(select(SubscriptionPlan).where(SubscriptionPlan.code == p["code"]))
            ).scalar_one_or_none()
            if existing is None:
                session.add(SubscriptionPlan(**p))
            else:
                for k, v in p.items():
                    setattr(existing, k, v)
        await session.commit()
        logger.info("✅ Seeded / updated subscription plans (per-user, no trials).")


async def seed_roles_for_company(session, company_id: int) -> None:
    for role_name, perms in ROLE_PRESETS.items():
        exists = (
            await session.execute(
                select(Role).where(Role.company_id == company_id, Role.name == role_name)
            )
        ).scalar_one_or_none()
        if exists:
            continue
        role = Role(
            company_id=company_id, name=role_name,
            description=f"System role: {role_name}",
            kind=RoleKind.system.value,
            is_active=True,
        )
        session.add(role)
        await session.flush()
        for key in ALL_PERMISSIONS:
            session.add(RolePermission(role_id=role.id, permission_key=key, allowed=(key in perms)))
        logger.info("Seeded role %s for company %s", role_name, company_id)


async def seed_roles() -> None:
    async with SessionLocal() as session:
        await seed_roles_for_company(session, company_id=1)
        await session.commit()
        logger.info("✅ Seeded default roles for company 1.")