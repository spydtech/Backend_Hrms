# # app/services/birthday_service.py
# """
# Creates a birthday post on behalf of HR for every active user whose
# `date_of_birth` matches today's month/day.

# Deduplication: at most one post per (target user, day). Safe to run
# repeatedly (hourly scheduler).
# """
# import logging
# from datetime import date

# from sqlalchemy import extract, func, select
# from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

# from app.models.post import Post
# from app.models.user import User, UserRole

# logger = logging.getLogger(__name__)

# BIRTHDAY_MESSAGE_TEMPLATE = (
#     "🎂 Happy Birthday, {name}! 🎉\n\n"
#     "Wishing you a wonderful year ahead filled with joy, success and "
#     "great health. Have a fantastic day!"
# )

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# async def create_birthday_posts(
#     session_factory: async_sessionmaker[AsyncSession],
# ) -> int:
#     """Returns the number of birthday posts created in this run."""
#     today = date.today()

#     async with session_factory() as session:
#         # 1. Pick an HR author for the auto-post
#         author_res = await session.execute(
#             select(User)
#             .where(User.role.in_(HR_ROLES), User.is_active == True)  # noqa: E712
#             .order_by(User.id)
#             .limit(1)
#         )
#         author = author_res.scalars().first()
#         if not author:
#             logger.warning(
#                 "Birthday job: no HR author found (need super_admin/hr_admin/"
#                 "admin). Skipping."
#             )
#             return 0

#         # 2. Find users with birthday today
#         users_res = await session.execute(
#             select(User).where(
#                 User.date_of_birth.isnot(None),
#                 extract("month", User.date_of_birth) == today.month,
#                 extract("day", User.date_of_birth) == today.day,
#                 User.is_active == True,  # noqa: E712
#             )
#         )
#         birthday_users = users_res.scalars().all()

#         if not birthday_users:
#             logger.debug("Birthday job: no birthdays today")
#             return 0

#         # 3. For each, create a post if one hasn't been created today
#         created = 0
#         for u in birthday_users:
#             existing = await session.execute(
#                 select(Post.id).where(
#                     Post.is_auto == True,  # noqa: E712
#                     Post.auto_type == "birthday",
#                     Post.auto_target_user_id == u.id,
#                     func.date(Post.created_at) == today,
#                 ).limit(1)
#             )
#             if existing.scalar_one_or_none():
#                 logger.debug(
#                     "Birthday job: post already exists for %s today", u.name
#                 )
#                 continue

#             post = Post(
#                 author_id=author.id,
#                 content=BIRTHDAY_MESSAGE_TEMPLATE.format(name=u.name),
#                 image_url=None,
#                 is_auto=True,
#                 auto_type="birthday",
#                 auto_target_user_id=u.id,
#             )
#             session.add(post)
#             created += 1
#             logger.info(
#                 "Birthday job: queued birthday post for %s (id=%s)",
#                 u.name,
#                 u.id,
#             )

#         if created:
#             await session.commit()
#             logger.info("Birthday job: created %d post(s)", created)
#         return created


# app/services/birthday_service.py
"""
Creates birthday posts per company.

For each active company:
- Picks an HR author from that company.
- Finds active users in that company with today's birthday.
- Creates one post per (company, target user, day).
- Skips if the company already has such a post today.

Deduplication is per-company — safe to run repeatedly.
"""
import logging
from datetime import date

from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models.company import Company
from app.models.post import Post
from app.models.user import User, UserRole

logger = logging.getLogger(__name__)

BIRTHDAY_MESSAGE_TEMPLATE = (
    "🎂 Happy Birthday, {name}! 🎉\n\n"
    "Wishing you a wonderful year ahead filled with joy, success and "
    "great health. Have a fantastic day!"
)

HR_ROLES = (UserRole.hr_admin, UserRole.admin)  # ⚠️ Exclude super_admin (no company)


async def create_birthday_posts(
    session_factory: async_sessionmaker[AsyncSession],
) -> int:
    """Returns the number of birthday posts created in this run."""
    today = date.today()
    total_created = 0

    async with session_factory() as session:
        # 1. Get all active companies
        companies_res = await session.execute(
            select(Company).where(Company.is_active == True)  # noqa: E712
        )
        companies = companies_res.scalars().all()

        if not companies:
            logger.debug("Birthday job: no active companies")
            return 0

        # 2. Process each company independently
        for company in companies:
            created = await _process_company(session, company.id, today)
            total_created += created

        if total_created:
            await session.commit()
            logger.info("Birthday job: created %d post(s) total", total_created)

        return total_created


async def _process_company(session, company_id: int, today: date) -> int:
    """Create birthday posts for a single company. Returns count created."""

    # 1. Pick an HR author from this company
    author_res = await session.execute(
        select(User)
        .where(
            User.role.in_(HR_ROLES),
            User.is_active == True,  # noqa: E712
            User.company_id == company_id,  # ✅
        )
        .order_by(User.id)
        .limit(1)
    )
    author = author_res.scalars().first()

    if not author:
        logger.debug(
            "Birthday job: no HR author in company %s — skipping", company_id
        )
        return 0

    # 2. Find users with birthdays today IN THIS COMPANY
    users_res = await session.execute(
        select(User).where(
            User.date_of_birth.isnot(None),
            extract("month", User.date_of_birth) == today.month,
            extract("day", User.date_of_birth) == today.day,
            User.is_active == True,  # noqa: E712
            User.company_id == company_id,  # ✅
        )
    )
    birthday_users = users_res.scalars().all()

    if not birthday_users:
        return 0

    # 3. For each, create a post if one hasn't been created today
    created = 0
    for u in birthday_users:
        existing = await session.execute(
            select(Post.id).where(
                Post.is_auto == True,  # noqa: E712
                Post.auto_type == "birthday",
                Post.auto_target_user_id == u.id,
                Post.company_id == company_id,  # ✅
                func.date(Post.created_at) == today,
            ).limit(1)
        )
        if existing.scalar_one_or_none():
            logger.debug(
                "Birthday job: post already exists for %s (company %s) today",
                u.name,
                company_id,
            )
            continue

        post = Post(
            author_id=author.id,
            content=BIRTHDAY_MESSAGE_TEMPLATE.format(name=u.name),
            image_url=None,
            is_auto=True,
            auto_type="birthday",
            auto_target_user_id=u.id,
            company_id=company_id,  # ✅
        )
        session.add(post)
        created += 1
        logger.info(
            "Birthday job: queued post for %s (user=%s, company=%s)",
            u.name,
            u.id,
            company_id,
        )

    return created