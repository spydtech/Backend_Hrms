# from app.core.security import hash_password, verify_password
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError, UnauthorizedError
# from app.models.user import User, UserRole
# from app.repositories.user_repository import UserRepository
# from app.schemas.user import UserRegister


# # Who can register whom
# ROLE_HIERARCHY: dict[UserRole, list[UserRole]] = {
#     UserRole.super_admin: [
#         UserRole.super_admin,
#         UserRole.hr_admin,
#         UserRole.admin,
#         UserRole.employee,
#     ],
#     UserRole.hr_admin: [UserRole.employee],
#     UserRole.admin: [UserRole.employee],
#     UserRole.employee: [],
# }

# ROLE_PREFIX = {
#     UserRole.super_admin: "SA",
#     UserRole.hr_admin: "HR",
#     UserRole.admin: "ADM",
#     UserRole.employee: "EMP-SDT",
# }


# class UserService:
#     def __init__(self, repo: UserRepository) -> None:
#         self.repo = repo

#     async def register(
#         self,
#         data: UserRegister,
#         current_user: User | None,
#     ) -> User:
#         # 1. Email must be unique
#         if await self.repo.get_by_email(data.email):
#             raise ConflictError("Email already registered")

#         # 2. Role permission check
#         if current_user is None:
#             # Public registration → employee only
#             if data.role != UserRole.employee:
#                 raise ForbiddenError(
#                     "Public registration is only allowed for 'employee' role"
#                 )
#         else:
#             allowed = ROLE_HIERARCHY.get(current_user.role, [])
#             if data.role not in allowed:
#                 raise ForbiddenError(
#                     f"You don't have permission to register '{data.role.value}' role"
#                 )

#         # 3. Create user
#         user = await self.repo.create(
#             name=data.name.strip(),
#             email=data.email.lower().strip(),
#             hashed_password=hash_password(data.password),
#             role=data.role,
#             is_active=True,
#         )

#         # 4. Generate employee_id from DB id
#         prefix = ROLE_PREFIX[data.role]
#         user.employee_id = f"{prefix}{user.id:05d}"
#         await self.repo.session.flush()
#         await self.repo.session.refresh(user)
#         return user

#     async def authenticate(self, email: str, password: str) -> User:
#         user = await self.repo.get_by_email(email.lower().strip())
#         if not user or not verify_password(password, user.hashed_password):
#             raise UnauthorizedError("Incorrect email or password")
#         if not user.is_active:
#             raise UnauthorizedError("Account is disabled. Contact your administrator.")
#         return user

#     async def get_or_404(self, user_id: int) -> User:
#         user = await self.repo.get(user_id)
#         if not user:
#             raise NotFoundError("User not found")
#         return user

#     async def list_users(self, offset: int = 0, limit: int = 100) -> list[User]:
#         return await self.repo.list(offset=offset, limit=limit)




# from app.core.security import hash_password, verify_password
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError, UnauthorizedError
# from app.models.user import User, UserRole
# from app.repositories.user_repository import UserRepository
# from app.schemas.user import UserRegister

# # Who can register whom
# ROLE_HIERARCHY: dict[UserRole, list[UserRole]] = {
#     UserRole.super_admin: [
#         UserRole.super_admin,
#         UserRole.hr_admin,
#         UserRole.admin,
#         UserRole.employee,
#     ],
#     UserRole.hr_admin: [UserRole.employee],
#     UserRole.admin: [UserRole.employee],
#     UserRole.employee: [],
# }

# ROLE_PREFIX = {
#     UserRole.super_admin: "SA",
#     UserRole.hr_admin: "HR",
#     UserRole.admin: "ADM",
#     UserRole.employee: "EMP-SDT",
# }


# class UserService:
#     def __init__(self, repo: UserRepository) -> None:
#         self.repo = repo

#     async def register(
#         self,
#         data: UserRegister,
#         current_user: User | None,
#     ) -> User:
#         # 1. Email must be unique
#         if await self.repo.get_by_email(data.email):
#             raise ConflictError("Email already registered")

#         # 2. Role permission check
#         if current_user is None:
#             # Public registration → employee only
#             if data.role != UserRole.employee:
#                 raise ForbiddenError(
#                     "Public registration is only allowed for 'employee' role"
#                 )
#             company_id = None
#         else:
#             allowed = ROLE_HIERARCHY.get(current_user.role, [])
#             if data.role not in allowed:
#                 raise ForbiddenError(
#                     f"You don't have permission to register '{data.role.value}' role"
#                 )
#             # ✅ Inherit the company_id from the creator
#             company_id = current_user.company_id

#         # 3. Create user
#         user = await self.repo.create(
#             name=data.name.strip(),
#             email=data.email.lower().strip(),
#             hashed_password=hash_password(data.password),
#             role=data.role,
#             company_id=company_id,  # ✅ Assign the company
#             is_active=True,
#         )

#         # 4. Generate employee_id from DB id
#         prefix = ROLE_PREFIX[data.role]
#         user.employee_id = f"{prefix}{user.id:05d}"
#         await self.repo.session.flush()
#         await self.repo.session.refresh(user)
#         return user

#     async def authenticate(self, email: str, password: str) -> User:
#         user = await self.repo.get_by_email(email.lower().strip())
#         if not user or not verify_password(password, user.hashed_password):
#             raise UnauthorizedError("Incorrect email or password")
#         if not user.is_active:
#             raise UnauthorizedError("Account is disabled. Contact your administrator.")
#         return user

#     async def get_or_404(self, user_id: int) -> User:
#         user = await self.repo.get(user_id)
#         if not user:
#             raise NotFoundError("User not found")
#         return user

#     # ✅ Filter by company_id
#     async def list_users(self, company_id: int | None = None, offset: int = 0, limit: int = 100) -> list[User]:
#         if company_id is not None:
#             return await self.repo.list_by_company(company_id, offset=offset, limit=limit)
#         # If company_id is None (Super Admin), return all users
#         return await self.repo.list(offset=offset, limit=limit)






# from app.core.security import hash_password, verify_password
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError, UnauthorizedError
# from app.models.user import User, UserRole
# from app.repositories.user_repository import UserRepository
# from app.schemas.user import UserRegister

# ROLE_HIERARCHY: dict[UserRole, list[UserRole]] = {
#     UserRole.super_admin: [
#         UserRole.super_admin,
#         UserRole.hr_admin,
#         UserRole.admin,
#         UserRole.employee,
#     ],
#     UserRole.hr_admin: [UserRole.employee],
#     UserRole.admin: [UserRole.employee],
#     UserRole.employee: [],
# }

# ROLE_PREFIX = {
#     UserRole.super_admin: "SA",
#     UserRole.hr_admin: "HR",
#     UserRole.admin: "ADM",
#     UserRole.employee: "EMP",
# }

# class UserService:
#     def __init__(self, repo: UserRepository) -> None:
#         self.repo = repo

#     async def register(
#         self,
#         data: UserRegister,
#         current_user: User | None,
#     ) -> User:
#         if await self.repo.get_by_email(data.email):
#             raise ConflictError("Email already registered")

#         if current_user is None:
#             if data.role != UserRole.employee:
#                 raise ForbiddenError(
#                     "Public registration is only allowed for 'employee' role"
#                 )
#             company_id = None
#         else:
#             allowed = ROLE_HIERARCHY.get(current_user.role, [])
#             if data.role not in allowed:
#                 raise ForbiddenError(
#                     f"You don't have permission to register '{data.role.value}' role"
#                 )
#             company_id = current_user.company_id

#         user = await self.repo.create(
#             name=data.name.strip(),
#             email=data.email.lower().strip(),
#             hashed_password=hash_password(data.password),
#             role=data.role,
#             company_id=company_id,
#             is_active=True,
#         )

#         # ✅ Generate employee_id sequentially per company
#         if user.company_id is not None:
#             count = await self.repo.count_by_company_and_role(user.company_id, user.role)
#             prefix = ROLE_PREFIX[data.role]
#             user.employee_id = f"{prefix}{count + 1:05d}"
#         else:
#             user.employee_id = f"SA{user.id:05d}"

#         await self.repo.session.flush()
#         await self.repo.session.refresh(user)
#         return user

#     async def authenticate(self, email: str, password: str) -> User:
#         user = await self.repo.get_by_email(email.lower().strip())
#         if not user or not verify_password(password, user.hashed_password):
#             raise UnauthorizedError("Incorrect email or password")
#         if not user.is_active:
#             raise UnauthorizedError("Account is disabled. Contact your administrator.")
#         return user

#     async def get_or_404(self, user_id: int) -> User:
#         user = await self.repo.get(user_id)
#         if not user:
#             raise NotFoundError("User not found")
#         return user

#     async def list_users(self, company_id: int | None = None, offset: int = 0, limit: int = 100) -> list[User]:
#         if company_id is not None:
#             return await self.repo.list_by_company(company_id, offset=offset, limit=limit)
#         return await self.repo.list(offset=offset, limit=limit)




# # app/services/user_service.py
# from app.core.security import hash_password, verify_password
# from app.exceptions import (
#     ConflictError,
#     ForbiddenError,
#     NotFoundError,
#     UnauthorizedError,
# )
# from app.models.user import User, UserRole
# from app.models.company import Company
# from app.repositories.user_repository import UserRepository
# from app.schemas.user import UserRegister


# ROLE_HIERARCHY: dict[UserRole, list[UserRole]] = {
#     UserRole.super_admin: [
#         UserRole.super_admin,
#         UserRole.company_admin,
#         UserRole.admin,
#         UserRole.hr,
#         UserRole.hr_admin,
#         UserRole.manager,
#         UserRole.employee,
#     ],
#     UserRole.company_admin: [
#         UserRole.admin,
#         UserRole.hr,
#         UserRole.hr_admin,
#         UserRole.manager,
#         UserRole.employee,
#     ],
#     UserRole.admin: [
#         UserRole.hr,
#         UserRole.hr_admin,
#         UserRole.manager,
#         UserRole.employee,
#     ],
#     UserRole.hr:       [UserRole.employee],
#     UserRole.hr_admin: [UserRole.employee],
#     UserRole.manager:  [UserRole.employee],
#     UserRole.employee: [],
# }

# ROLE_PREFIX: dict[UserRole, str] = {
#     UserRole.super_admin:   "SA",
#     UserRole.company_admin: "ADM",
#     UserRole.admin:         "ADM",
#     UserRole.hr:            "HR",
#     UserRole.hr_admin:      "HR",
#     UserRole.manager:       "MGR",
#     UserRole.employee:      "EMP",
# }


# class UserService:
#     def __init__(self, repo: UserRepository) -> None:
#         self.repo = repo

#     async def register(
#         self,
#         data: UserRegister,
#         current_user: User | None,
#     ) -> User:
#         if await self.repo.get_by_email(data.email):
#             raise ConflictError("Email already registered")

#         if current_user is None:
#             if data.role != UserRole.employee:
#                 raise ForbiddenError(
#                     "Public registration is only allowed for 'employee' role"
#                 )
#             company_id = None
#         else:
#             allowed = ROLE_HIERARCHY.get(current_user.role, [])
#             if data.role not in allowed:
#                 raise ForbiddenError(
#                     f"You don't have permission to register '{data.role.value}' role"
#                 )
#             company_id = current_user.company_id

#         user = await self.repo.create(
#             name=data.name.strip(),
#             email=data.email.lower().strip(),
#             hashed_password=hash_password(data.password),
#             role=data.role,
#             company_id=company_id,
#             is_active=True,
#         )

#         # Generate employee_id sequentially per company with prefix
#         if user.company_id is not None:
#             company = await self.repo.session.get(Company, user.company_id)
#             company_prefix = (
#                 company.slug[:3].upper() if company and company.slug else "GEN"
#             )
#             count = await self.repo.count_by_company_and_role(
#                 user.company_id, user.role
#             )
#             prefix = ROLE_PREFIX[data.role]
#             user.employee_id = f"{company_prefix}-{prefix}{count + 1:05d}"
#         else:
#             user.employee_id = f"SA{user.id:05d}"

#         await self.repo.session.flush()
#         await self.repo.session.refresh(user)
#         return user

#     async def authenticate(self, email: str, password: str) -> User:
#         user = await self.repo.get_by_email(email.lower().strip())
#         if not user or not verify_password(password, user.hashed_password):
#             raise UnauthorizedError("Incorrect email or password")
#         if not user.is_active:
#             raise UnauthorizedError(
#                 "Account is disabled. Contact your administrator."
#             )
#         return user

#     async def get_or_404(self, user_id: int) -> User:
#         user = await self.repo.get(user_id)
#         if not user:
#             raise NotFoundError("User not found")
#         return user

#     async def list_users(
#         self,
#         company_id: int | None = None,
#         offset: int = 0,
#         limit: int = 100,
#     ) -> list[User]:
#         if company_id is not None:
#             return await self.repo.list_by_company(
#                 company_id, offset=offset, limit=limit
#             )
#         return await self.repo.list(offset=offset, limit=limit)




# app/services/user_service.py
from app.core.security import hash_password, verify_password
from app.exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)
from app.models.user import User, UserRole
from app.models.company import Company
from app.models.employee_org import EmployeeOrg  # ✅ NEW
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserRegister


ROLE_HIERARCHY: dict[UserRole, list[UserRole]] = {
    UserRole.super_admin: [
        UserRole.super_admin,
        UserRole.company_admin,
        UserRole.admin,
        UserRole.hr,
        UserRole.hr_admin,
        UserRole.manager,
        UserRole.employee,
    ],
    UserRole.company_admin: [
        UserRole.admin,
        UserRole.hr,
        UserRole.hr_admin,
        UserRole.manager,
        UserRole.employee,
    ],
    UserRole.admin: [
        UserRole.hr,
        UserRole.hr_admin,
        UserRole.manager,
        UserRole.employee,
    ],
    UserRole.hr:       [UserRole.employee],
    UserRole.hr_admin: [UserRole.employee],
    UserRole.manager:  [UserRole.employee],
    UserRole.employee: [],
}

ROLE_PREFIX: dict[UserRole, str] = {
    UserRole.super_admin:   "SA",
    UserRole.company_admin: "ADM",
    UserRole.admin:         "ADM",
    UserRole.hr:            "HR",
    UserRole.hr_admin:      "HR",
    UserRole.manager:       "MGR",
    UserRole.employee:      "EMP",
}


class UserService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    async def register(
        self,
        data: UserRegister,
        current_user: User | None,
    ) -> User:
        if current_user is None:
            raise UnauthorizedError("Not authenticated")
        allowed = ROLE_HIERARCHY.get(current_user.role, [])
        if data.role not in allowed:
            raise ForbiddenError(
                f"You don't have permission to register '{data.role.value}' role"
            )
        company_id = current_user.company_id
        if current_user.role != UserRole.super_admin and company_id is None:
            raise ForbiddenError("A company is required to register users")
        if await self.repo.get_by_email(data.email):
            raise ConflictError("Email already registered")

        user = await self.repo.create(
            name=data.name.strip(),
            email=data.email.lower().strip(),
            hashed_password=hash_password(data.password),
            role=data.role,
            company_id=company_id,
            is_active=True,
        )

        # Generate employee_id sequentially per company with prefix
        if user.company_id is not None:
            company = await self.repo.session.get(Company, user.company_id)
            company_prefix = (
                company.slug[:3].upper() if company and company.slug else "GEN"
            )
            count = await self.repo.count_by_company_and_role(
                user.company_id, user.role
            )
            prefix = ROLE_PREFIX[data.role]
            user.employee_id = f"{company_prefix}-{prefix}{count + 1:05d}"

            # ✅ NEW: Automatically create the EmployeeOrg record
            org_record = EmployeeOrg(
                user_id=user.id,
                company_id=user.company_id,
                employment_type="Full-Time",
                date_of_joining=None # You can set this to the current date if needed
            )
            self.repo.session.add(org_record)
            
        else:
            user.employee_id = f"SA{user.id:05d}"

        await self.repo.session.flush()
        await self.repo.session.refresh(user)
        if user.company_id is not None:
            from app.services.n8n_automation import queue_onboarding
            await queue_onboarding(self.repo.session, user)
        return user

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.repo.get_by_email(email.lower().strip())
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Incorrect email or password")
        if not user.is_active:
            raise UnauthorizedError(
                "Account is disabled. Contact your administrator."
            )
        if user.role != UserRole.super_admin and user.company_id:
            from app.models.company import Company
            from app.services.tenant_access import SUSPENDED_MESSAGE, is_payment_admin

            company = await self.repo.session.get(Company, user.company_id)
            if company is not None and not company.is_active and not is_payment_admin(user.role):
                raise UnauthorizedError(SUSPENDED_MESSAGE)
        return user

    async def get_or_404(self, user_id: int) -> User:
        user = await self.repo.get(user_id)
        if not user:
            raise NotFoundError("User not found")
        return user

    async def list_users(
        self,
        company_id: int | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[User]:
        if company_id is not None:
            return await self.repo.list_by_company(
                company_id, offset=offset, limit=limit
            )
        return await self.repo.list_all(offset=offset, limit=limit)