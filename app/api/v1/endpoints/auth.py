# from fastapi import APIRouter, status

# from app.api.deps import CurrentUser, DbSession, OptionalUser, UserServiceDep
# from app.core.security import create_access_token, hash_password, verify_password
# from app.exceptions import UnauthorizedError
# from app.schemas.common import MessageResponse, SuccessResponse
# from app.schemas.user import (
#     LoginResponse,
#     ProfileUpdate,
#     RegisterResponse,
#     UserLogin,
#     UserRead,
#     UserRegister,
# )

# router = APIRouter(prefix="/auth", tags=["auth"])


# def _enrich(user) -> dict:
#     full = (user.name or "").strip()
#     first, _, last = full.partition(" ")
#     return {
#         "id": user.id,
#         "name": full,
#         "email": user.email,
#         "role": user.role,
#         "employee_id": user.employee_id,
#         "is_active": user.is_active,
#         "created_at": user.created_at,
#         "employeeId": user.employee_id,
#         "firstName": first or "",
#         "lastName": last or "",
#         "designation": user.designation,
#         "blood_group": user.blood_group,
#         "bloodGroup": user.blood_group,
#         "contact_no": user.contact_no,
#         "phoneNumber": user.contact_no,
#         "alternate_phone": user.alternate_phone,
#         "alternatePhoneNumber": user.alternate_phone,
#         "personal_mail_id": user.personal_mail_id,
#         "personalEmail": user.personal_mail_id,
#         "officialEmail": user.email,
#         "date_of_joining": user.date_of_joining,
#         "joinDate": user.date_of_joining,
#         "date_of_birth": user.date_of_birth,
#         "dob": user.date_of_birth,
#         "pan_number": user.pan_number,
#         "panNumber": user.pan_number,
#         "aadhar_card_number": user.aadhar_card_number,
#         "aadharCardNumber": user.aadhar_card_number,
#         "profile_image": user.profile_image,
#         "profileImage": user.profile_image,
#     }


# @router.post(
#     "/register",
#     response_model=RegisterResponse,
#     status_code=status.HTTP_201_CREATED,
# )
# async def register(
#     data: UserRegister,
#     service: UserServiceDep,
#     current_user: OptionalUser,
#     session: DbSession,
# ):
#     user = await service.register(data, current_user)
#     await session.commit()
#     await session.refresh(user)
#     return RegisterResponse(data=_enrich(user))


# @router.post("/login", response_model=LoginResponse)
# async def login(data: UserLogin, service: UserServiceDep):
#     user = await service.authenticate(data.email, data.password)
#     token = create_access_token(user.id)
#     return LoginResponse(token=token, user=_enrich(user))


# @router.get("/profile", response_model=SuccessResponse[dict])
# async def get_profile(user: CurrentUser):
#     return SuccessResponse(data=_enrich(user))


# @router.put("/profile", response_model=SuccessResponse[dict])
# async def update_profile(data: ProfileUpdate, user: CurrentUser, session: DbSession):
#     if data.name is not None:
#         user.name = data.name.strip()

#     field_map = {
#         "personal_mail_id": data.personal_mail_id or data.personalEmail,
#         "contact_no": data.contact_no or data.phoneNumber,
#         "alternate_phone": data.alternate_phone or data.alternatePhoneNumber,
#         "blood_group": data.blood_group or data.bloodGroup,
#         "date_of_birth": data.date_of_birth or data.dob,
#         "designation": data.designation,
#         "pan_number": data.pan_number or data.panNumber,
#         "aadhar_card_number": data.aadhar_card_number or data.aadharCardNumber,
#         "profile_image": data.profile_image or data.profileImage,
#     }
#     for field, value in field_map.items():
#         if value is not None:
#             setattr(user, field, value)

#     await session.commit()
#     await session.refresh(user)
#     return SuccessResponse(data=_enrich(user), message="Profile updated")


# @router.post("/change-password", response_model=MessageResponse)
# async def change_password(
#     currentPassword: str,
#     newPassword: str,
#     user: CurrentUser,
#     session: DbSession,
# ):
#     if not verify_password(currentPassword, user.hashed_password):
#         raise UnauthorizedError("Current password is incorrect")
#     user.hashed_password = hash_password(newPassword)
#     await session.commit()
#     return MessageResponse(message="password updated successfully")


# @router.get("/me", response_model=UserRead)
# async def me(user: CurrentUser):
#     return _enrich(user)


# @router.get("/all-users", response_model=SuccessResponse[list[UserRead]])
# async def all_users(_: CurrentUser, service: UserServiceDep):
#     users = await service.list_users()
#     return SuccessResponse(data=[_enrich(u) for u in users])


# @router.post("/logout", response_model=MessageResponse)
# async def logout(_: CurrentUser):
#     return MessageResponse(message="Logged out")







# from fastapi import APIRouter, status

# from app.api.deps import CurrentUser, DbSession, OptionalUser, UserServiceDep
# from app.core.security import create_access_token, hash_password, verify_password
# from app.exceptions import UnauthorizedError
# from app.schemas.common import MessageResponse, SuccessResponse
# from app.schemas.user import (
#     LoginResponse,
#     ProfileUpdate,
#     RegisterResponse,
#     UserLogin,
#     UserRead,
#     UserRegister,
# )

# router = APIRouter(prefix="/auth", tags=["auth"])


# def _enrich(user) -> dict:
#     full = (user.name or "").strip()
#     first, _, last = full.partition(" ")
#     return {
#         "id": user.id,
#         "name": full,
#         "email": user.email,
#         "role": user.role,
#         "employee_id": user.employee_id,
#         "company_id": user.company_id,  # ← ADDED
#         "is_active": user.is_active,
#         "created_at": user.created_at,
#         "employeeId": user.employee_id,
#         "firstName": first or "",
#         "lastName": last or "",
#         "designation": user.designation,
#         "blood_group": user.blood_group,
#         "bloodGroup": user.blood_group,
#         "contact_no": user.contact_no,
#         "phoneNumber": user.contact_no,
#         "alternate_phone": user.alternate_phone,
#         "alternatePhoneNumber": user.alternate_phone,
#         "personal_mail_id": user.personal_mail_id,
#         "personalEmail": user.personal_mail_id,
#         "officialEmail": user.email,
#         "date_of_joining": user.date_of_joining,
#         "joinDate": user.date_of_joining,
#         "date_of_birth": user.date_of_birth,
#         "dob": user.date_of_birth,
#         "pan_number": user.pan_number,
#         "panNumber": user.pan_number,
#         "aadhar_card_number": user.aadhar_card_number,
#         "aadharCardNumber": user.aadhar_card_number,
#         "profile_image": user.profile_image,
#         "profileImage": user.profile_image,
#     }


# @router.post(
#     "/register",
#     response_model=RegisterResponse,
#     status_code=status.HTTP_201_CREATED,
# )
# async def register(
#     data: UserRegister,
#     service: UserServiceDep,
#     current_user: OptionalUser,
#     session: DbSession,
# ):
#     user = await service.register(data, current_user)
#     await session.commit()
#     await session.refresh(user)
#     return RegisterResponse(data=_enrich(user))


# @router.post("/login", response_model=LoginResponse)
# async def login(data: UserLogin, service: UserServiceDep):
#     user = await service.authenticate(data.email, data.password)
#     token = create_access_token(user.id)
#     return LoginResponse(token=token, user=_enrich(user))


# @router.get("/profile", response_model=SuccessResponse[dict])
# async def get_profile(user: CurrentUser):
#     return SuccessResponse(data=_enrich(user))


# @router.put("/profile", response_model=SuccessResponse[dict])
# async def update_profile(data: ProfileUpdate, user: CurrentUser, session: DbSession):
#     if data.name is not None:
#         user.name = data.name.strip()

#     field_map = {
#         "personal_mail_id": data.personal_mail_id or data.personalEmail,
#         "contact_no": data.contact_no or data.phoneNumber,
#         "alternate_phone": data.alternate_phone or data.alternatePhoneNumber,
#         "blood_group": data.blood_group or data.bloodGroup,
#         "date_of_birth": data.date_of_birth or data.dob,
#         "designation": data.designation,
#         "pan_number": data.pan_number or data.panNumber,
#         "aadhar_card_number": data.aadhar_card_number or data.aadharCardNumber,
#         "profile_image": data.profile_image or data.profileImage,
#     }
#     for field, value in field_map.items():
#         if value is not None:
#             setattr(user, field, value)

#     await session.commit()
#     await session.refresh(user)
#     return SuccessResponse(data=_enrich(user), message="Profile updated")


# @router.post("/change-password", response_model=MessageResponse)
# async def change_password(
#     currentPassword: str,
#     newPassword: str,
#     user: CurrentUser,
#     session: DbSession,
# ):
#     if not verify_password(currentPassword, user.hashed_password):
#         raise UnauthorizedError("Current password is incorrect")
#     user.hashed_password = hash_password(newPassword)
#     await session.commit()
#     return MessageResponse(message="password updated successfully")


# @router.get("/me", response_model=UserRead)
# async def me(user: CurrentUser):
#     return _enrich(user)


# @router.get("/all-users", response_model=SuccessResponse[list[UserRead]])
# async def all_users(_: CurrentUser, service: UserServiceDep):
#     users = await service.list_users()
#     return SuccessResponse(data=[_enrich(u) for u in users])


# @router.post("/logout", response_model=MessageResponse)
# async def logout(_: CurrentUser):
#     return MessageResponse(message="Logged out")





# from fastapi import APIRouter, status

# from app.api.deps import CurrentUser, DbSession, OptionalUser, UserServiceDep
# from app.core.security import create_access_token, hash_password, verify_password
# from app.exceptions import UnauthorizedError
# from app.models.user import UserRole 
# from app.schemas.common import MessageResponse, SuccessResponse
# from app.schemas.user import (
#     LoginResponse,
#     ProfileUpdate,
#     RegisterResponse,
#     UserLogin,
#     UserRead,
#     UserRegister,
# )

# router = APIRouter(prefix="/auth", tags=["auth"])


# def _enrich(user) -> dict:
#     full = (user.name or "").strip()
#     first, _, last = full.partition(" ")
#     return {
#         "id": user.id,
#         "name": full,
#         "email": user.email,
#         "role": user.role,
#         "employee_id": user.employee_id,
#         "company_id": user.company_id, 
#         "company_slug": user.company.slug if user.company else None,  # ✅ NEW
#         "is_active": user.is_active,
#         "created_at": user.created_at,
#         "employeeId": user.employee_id,
#         "firstName": first or "",
#         "lastName": last or "",
#         "designation": user.designation,
#         "blood_group": user.blood_group,
#         "bloodGroup": user.blood_group,
#         "contact_no": user.contact_no,
#         "phoneNumber": user.contact_no,
#         "alternate_phone": user.alternate_phone,
#         "alternatePhoneNumber": user.alternate_phone,
#         "personal_mail_id": user.personal_mail_id,
#         "personalEmail": user.personal_mail_id,
#         "officialEmail": user.email,
#         "date_of_joining": user.date_of_joining,
#         "joinDate": user.date_of_joining,
#         "date_of_birth": user.date_of_birth,
#         "dob": user.date_of_birth,
#         "pan_number": user.pan_number,
#         "panNumber": user.pan_number,
#         "aadhar_card_number": user.aadhar_card_number,
#         "aadharCardNumber": user.aadhar_card_number,
#         "profile_image": user.profile_image,
#         "profileImage": user.profile_image,
#     }


# @router.post(
#     "/register",
#     response_model=RegisterResponse,
#     status_code=status.HTTP_201_CREATED,
# )
# async def register(
#     data: UserRegister,
#     service: UserServiceDep,
#     current_user: OptionalUser,
#     session: DbSession,
# ):
#     user = await service.register(data, current_user)
#     await session.commit()
#     await session.refresh(user)
#     return RegisterResponse(data=_enrich(user))


# @router.post("/login", response_model=LoginResponse)
# async def login(data: UserLogin, service: UserServiceDep):
#     user = await service.authenticate(data.email, data.password)
#     token = create_access_token(user.id)
#     return LoginResponse(token=token, user=_enrich(user))


# @router.get("/profile", response_model=SuccessResponse[dict])
# async def get_profile(user: CurrentUser):
#     return SuccessResponse(data=_enrich(user))


# @router.put("/profile", response_model=SuccessResponse[dict])
# async def update_profile(data: ProfileUpdate, user: CurrentUser, session: DbSession):
#     if data.name is not None:
#         user.name = data.name.strip()

#     field_map = {
#         "personal_mail_id": data.personal_mail_id or data.personalEmail,
#         "contact_no": data.contact_no or data.phoneNumber,
#         "alternate_phone": data.alternate_phone or data.alternatePhoneNumber,
#         "blood_group": data.blood_group or data.bloodGroup,
#         "date_of_birth": data.date_of_birth or data.dob,
#         "designation": data.designation,
#         "pan_number": data.pan_number or data.panNumber,
#         "aadhar_card_number": data.aadhar_card_number or data.aadharCardNumber,
#         "profile_image": data.profile_image or data.profileImage,
#     }
#     for field, value in field_map.items():
#         if value is not None:
#             setattr(user, field, value)

#     await session.commit()
#     await session.refresh(user)
#     return SuccessResponse(data=_enrich(user), message="Profile updated")


# @router.post("/change-password", response_model=MessageResponse)
# async def change_password(
#     currentPassword: str,
#     newPassword: str,
#     user: CurrentUser,
#     session: DbSession,
# ):
#     if not verify_password(currentPassword, user.hashed_password):
#         raise UnauthorizedError("Current password is incorrect")
#     user.hashed_password = hash_password(newPassword)
#     await session.commit()
#     return MessageResponse(message="password updated successfully")


# @router.get("/me", response_model=UserRead)
# async def me(user: CurrentUser):
#     return _enrich(user)


# # ✅ Filter users by company
# @router.get("/all-users", response_model=SuccessResponse[list[UserRead]])
# async def all_users(user: CurrentUser, service: UserServiceDep):
#     company_id = None if user.role == UserRole.super_admin else user.company_id
#     users = await service.list_users(company_id=company_id)
#     return SuccessResponse(data=[_enrich(u) for u in users])


# @router.post("/logout", response_model=MessageResponse)
# async def logout(_: CurrentUser):
#     return MessageResponse(message="Logged out")




# app/api/v1/endpoints/auth.py
from fastapi import APIRouter, status
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession, UserServiceDep
from app.core.security import create_access_token, hash_password, verify_password
from app.exceptions import BadRequestError, UnauthorizedError
from app.models.user import UserRole 
from app.models.billing import CompanySubscription
from app.services.tenant_access import company_billing_state, is_payment_admin
from app.schemas.common import MessageResponse, SuccessResponse
from app.schemas.user import (
    LoginResponse,
    ProfileUpdate,
    RegisterResponse,
    UserLogin,
    UserRead,
    UserRegister,
)

router = APIRouter(prefix="/auth", tags=["auth"])


async def _enrich(user, session: DbSession = None) -> dict:
    full = (user.name or "").strip()
    first, _, last = full.partition(" ")

    # ✅ Fetch active services
    active_services = ["core_hr"]
    if user.role == UserRole.super_admin:
        active_services = ["core_hr", "payroll", "hiring", "projects", "attendance", "social"]
    elif session and user.company_id:
        res = await session.execute(
            select(CompanySubscription)
            .where(
                CompanySubscription.company_id == user.company_id,
                CompanySubscription.status.in_(["active", "trialing"])
            )
            .order_by(CompanySubscription.id.desc())
        )
        sub = res.scalar_one_or_none()
        if sub and sub.selected_services:
            active_services = sub.selected_services

    billing_state = {
        "company_suspended": False,
        "payment_due": False,
        "amount_due": 0,
        "due_since": None,
        "plan_code": None,
        "plan_name": None,
        "subscription_status": None,
        "can_upgrade": False,
    }
    if session and user.company_id and user.role != UserRole.super_admin and user.company:
        billing_state = await company_billing_state(session, user.company)
        if not is_payment_admin(user.role):
            billing_state["can_upgrade"] = False

    return {
        **billing_state,
        "id": user.id,
        "name": full,
        "email": user.email,
        "role": user.role,
        "employee_id": user.employee_id,
        "company_id": user.company_id, 
        "company_slug": user.company.slug if user.company else None,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "employeeId": user.employee_id,
        "firstName": first or "",
        "lastName": last or "",
        "designation": user.designation,
        "blood_group": user.blood_group,
        "bloodGroup": user.blood_group,
        "contact_no": user.contact_no,
        "phoneNumber": user.contact_no,
        "alternate_phone": user.alternate_phone,
        "alternatePhoneNumber": user.alternate_phone,
        "personal_mail_id": user.personal_mail_id,
        "personalEmail": user.personal_mail_id,
        "officialEmail": user.email,
        "date_of_joining": user.date_of_joining,
        "joinDate": user.date_of_joining,
        "date_of_birth": user.date_of_birth,
        "dob": user.date_of_birth,
        "pan_number": user.pan_number,
        "panNumber": user.pan_number,
        "aadhar_card_number": user.aadhar_card_number,
        "aadharCardNumber": user.aadhar_card_number,
        "profile_image": user.profile_image,
        "profileImage": user.profile_image,
        "active_services": active_services, # ✅ NEW
    }


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    data: UserRegister,
    service: UserServiceDep,
    current_user: CurrentUser,
    session: DbSession,
):
    user = await service.register(data, current_user)
    await session.commit()
    await session.refresh(user)
    return RegisterResponse(data=await _enrich(user, session))


@router.post("/login", response_model=LoginResponse)
async def login(data: UserLogin, service: UserServiceDep, session: DbSession): # ✅ Added session
    user = await service.authenticate(data.email, data.password)
    token = create_access_token(user.id)
    return LoginResponse(token=token, user=await _enrich(user, session)) # ✅ Pass session


@router.get("/profile", response_model=SuccessResponse[dict])
async def get_profile(user: CurrentUser, session: DbSession): # ✅ Added session
    return SuccessResponse(data=await _enrich(user, session))



@router.put("/profile", response_model=SuccessResponse[dict])
async def update_profile(
    data: ProfileUpdate,
    user: CurrentUser,
    session: DbSession,
):
    if data.name is not None:
        user.name = data.name.strip()

    field_map = {
        "personal_mail_id": data.personal_mail_id or data.personalEmail,
        "contact_no": data.contact_no or data.phoneNumber,
        "alternate_phone": data.alternate_phone or data.alternatePhoneNumber,
        "blood_group": data.blood_group or data.bloodGroup,
        "date_of_birth": data.date_of_birth or data.dob,
        "designation": data.designation,
        "pan_number": data.pan_number or data.panNumber,
        "aadhar_card_number": data.aadhar_card_number or data.aadharCardNumber,
    }

    for field, value in field_map.items():
        if value is not None:
            setattr(user, field, value)

    # Explicit profile image update
    if data.profile_image is not None:
        user.profile_image = data.profile_image
    elif data.profileImage is not None:
        user.profile_image = data.profileImage

    await session.commit()
    await session.refresh(user)

    return SuccessResponse(
        data=await _enrich(user, session),
        message="Profile updated successfully",
    )


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    data: "PasswordChange",
    user: CurrentUser,
    session: DbSession,
):
    if not verify_password(data.currentPassword, user.hashed_password):
        raise UnauthorizedError("Current password is incorrect")
    if len(data.newPassword.encode()) > 72:
        raise BadRequestError("Password must be at most 72 bytes")
    if data.confirmPassword is not None and data.confirmPassword != data.newPassword:
        raise BadRequestError("New passwords do not match")
    user.hashed_password = hash_password(data.newPassword)
    await session.commit()
    return MessageResponse(message="password updated successfully")


class PasswordChange(BaseModel):
    currentPassword: str = Field(min_length=1)
    newPassword: str = Field(min_length=8, max_length=72)
    confirmPassword: str | None = None


@router.get("/me", response_model=UserRead)
async def me(user: CurrentUser, session: DbSession): # ✅ Added session
    return await _enrich(user, session)


# ✅ Filter users by company
@router.get("/all-users", response_model=SuccessResponse[list[UserRead]])
async def all_users(user: CurrentUser, service: UserServiceDep, session: DbSession):
    company_id = None if user.role == UserRole.super_admin else user.company_id
    users = await service.list_users(company_id=company_id)
    return SuccessResponse(data=[await _enrich(u, session) for u in users])


@router.post("/logout", response_model=MessageResponse)
async def logout(_: CurrentUser):
    return MessageResponse(message="Logged out")