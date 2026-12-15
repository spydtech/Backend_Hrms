# # app/api/v1/endpoints/company_settings.py
# from fastapi import APIRouter, status, HTTPException
# from sqlalchemy import select
# from typing import List

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.exceptions import NotFoundError, ForbiddenError
# from app.models.settings import EmployeeType, IDCardSetting, WorkShift, HolidayPolicy
# from app.models.employee_org import EmployeeOrg  # ✅ Added missing import
# from app.schemas.settings import (
#     EmployeeTypeCreate, EmployeeTypeRead,
#     IDCardSettingUpdate, IDCardSettingRead,
#     WorkShiftCreate, WorkShiftRead,
#     HolidayPolicyCreate, HolidayPolicyRead
# )

# router = APIRouter(prefix="/company-settings", tags=["Company Settings"])

# # ✅ FIX: Use the actual Enum values from your UserRole model
# MANAGE_ROLES = ("SUPER_ADMIN", "COMPANY_ADMIN", "ADMIN", "HR_ADMIN", "HR")

# def _require_manage(user: CurrentUser):
#     # ✅ Ensure we are comparing the string value of the Enum
#     role_value = user.role.value if hasattr(user.role, "value") else str(user.role)
    
#     if role_value not in MANAGE_ROLES:
#         raise ForbiddenError("You do not have permission to manage company settings.")

# # ── EMPLOYEE TYPES ──────────────────────────────────────────
# @router.get("/types", response_model=List[EmployeeTypeRead])
# async def list_employee_types(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(EmployeeType).where(EmployeeType.company_id == company.id))
#     return res.scalars().all()

# @router.post("/types", response_model=EmployeeTypeRead, status_code=status.HTTP_201_CREATED)
# async def create_employee_type(payload: EmployeeTypeCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_type = EmployeeType(company_id=company.id, name=payload.name)
#     session.add(new_type)
#     await session.commit()
#     await session.refresh(new_type)
#     return new_type

# @router.put("/types/{type_id}/toggle", response_model=EmployeeTypeRead)
# async def toggle_employee_type(type_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(EmployeeType).where(EmployeeType.id == type_id, EmployeeType.company_id == company.id))
#     emp_type = res.scalar_one_or_none()
#     if not emp_type:
#         raise NotFoundError("Employee type not found")
    
#     emp_type.is_active = not emp_type.is_active
#     await session.commit()
#     await session.refresh(emp_type)
#     return emp_type

# # ── ID CARD SETTINGS ────────────────────────────────────────
# @router.get("/id-card", response_model=IDCardSettingRead)
# async def get_id_card_settings(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(IDCardSetting).where(IDCardSetting.company_id == company.id))
#     settings = res.scalar_one_or_none()
    
#     if not settings:
#         # Create default if not exists
#         settings = IDCardSetting(company_id=company.id)
#         session.add(settings)
#         await session.commit()
#         await session.refresh(settings)
        
#     return settings

# @router.put("/id-card", response_model=IDCardSettingRead)
# async def update_id_card_settings(payload: IDCardSettingUpdate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(IDCardSetting).where(IDCardSetting.company_id == company.id))
#     settings = res.scalar_one_or_none()
    
#     if not settings:
#         settings = IDCardSetting(company_id=company.id)
#         session.add(settings)

#     for field, value in payload.model_dump().items():
#         setattr(settings, field, value)
        
#     await session.commit()
#     await session.refresh(settings)
#     return settings

# # ── WORK SHIFTS ─────────────────────────────────────────────
# @router.get("/shifts", response_model=List[WorkShiftRead])
# async def list_shifts(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(WorkShift).where(WorkShift.company_id == company.id))
#     return res.scalars().all()

# @router.post("/shifts", response_model=WorkShiftRead, status_code=status.HTTP_201_CREATED)
# async def create_shift(payload: WorkShiftCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_shift = WorkShift(company_id=company.id, **payload.model_dump())
#     session.add(new_shift)
#     await session.commit()
#     await session.refresh(new_shift)
#     return new_shift

# @router.put("/shifts/{shift_id}", response_model=WorkShiftRead)
# async def update_shift(shift_id: int, payload: WorkShiftCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(WorkShift).where(WorkShift.id == shift_id, WorkShift.company_id == company.id))
#     shift = res.scalar_one_or_none()
#     if not shift:
#         raise NotFoundError("Shift not found")
        
#     for field, value in payload.model_dump().items():
#         setattr(shift, field, value)
        
#     await session.commit()
#     await session.refresh(shift)
#     return shift

# @router.delete("/shifts/{shift_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_shift(shift_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(WorkShift).where(WorkShift.id == shift_id, WorkShift.company_id == company.id))
#     shift = res.scalar_one_or_none()
#     if not shift:
#         raise NotFoundError("Shift not found")
        
#     await session.delete(shift)
#     await session.commit()

# # ── HOLIDAY POLICIES ────────────────────────────────────────
# @router.get("/holiday-policies", response_model=List[HolidayPolicyRead])
# async def list_holiday_policies(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(HolidayPolicy).where(HolidayPolicy.company_id == company.id))
#     return res.scalars().all()

# @router.post("/holiday-policies", response_model=HolidayPolicyRead, status_code=status.HTTP_201_CREATED)
# async def create_holiday_policy(payload: HolidayPolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_policy = HolidayPolicy(company_id=company.id, **payload.model_dump())
#     session.add(new_policy)
#     await session.commit()
#     await session.refresh(new_policy)
#     return new_policy

# @router.put("/holiday-policies/{policy_id}", response_model=HolidayPolicyRead)
# async def update_holiday_policy(policy_id: int, payload: HolidayPolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(HolidayPolicy).where(HolidayPolicy.id == policy_id, HolidayPolicy.company_id == company.id))
#     policy = res.scalar_one_or_none()
#     if not policy:
#         raise NotFoundError("Holiday policy not found")
        
#     for field, value in payload.model_dump().items():
#         setattr(policy, field, value)
        
#     await session.commit()
#     await session.refresh(policy)
#     return policy


# # ── EMPLOYEE SIDE: MY SHIFT RULES ───────────────────────────
# @router.get("/my-shift-rules", response_model=WorkShiftRead)
# async def get_my_shift_rules(session: DbSession, user: CurrentUser):
#     # 1. Find the employee's org record
#     res = await session.execute(
#         select(EmployeeOrg).where(EmployeeOrg.user_id == user.id)
#     )
#     org = res.scalar_one_or_none()
    
#     if not org or not org.shift_id:
#         raise HTTPException(status_code=404, detail="No shift assigned to your profile.")

#     # 2. Fetch the shift details
#     res = await session.execute(
#         select(WorkShift).where(WorkShift.id == org.shift_id)
#     )
#     shift = res.scalar_one_or_none()
    
#     if not shift:
#         raise HTTPException(status_code=404, detail="Shift settings not found.")
        
#     return shift





# # app/api/v1/endpoints/company_settings.py
# from fastapi import APIRouter, status, HTTPException
# from sqlalchemy import select
# from sqlalchemy.orm import selectinload
# from typing import List, Optional
# from pydantic import BaseModel

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.exceptions import NotFoundError, ForbiddenError
# from app.models.settings import EmployeeType, IDCardSetting, WorkShift, HolidayPolicy
# from app.models.employee_org import EmployeeOrg
# from app.models.team import Team
# from app.schemas.settings import (
#     EmployeeTypeCreate, EmployeeTypeRead,
#     IDCardSettingUpdate, IDCardSettingRead,
#     WorkShiftCreate, WorkShiftRead,
#     HolidayPolicyCreate, HolidayPolicyRead
# )

# router = APIRouter(prefix="/company-settings", tags=["Company Settings"])

# MANAGE_ROLES = ("SUPER_ADMIN", "COMPANY_ADMIN", "ADMIN", "HR_ADMIN", "HR")

# def _require_manage(user: CurrentUser):
#     role_value = user.role.value if hasattr(user.role, "value") else str(user.role)
#     if role_value not in MANAGE_ROLES:
#         raise ForbiddenError("You do not have permission to manage company settings.")

# # ── EMPLOYEE TYPES ──────────────────────────────────────────
# @router.get("/types", response_model=List[EmployeeTypeRead])
# async def list_employee_types(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(EmployeeType).where(EmployeeType.company_id == company.id))
#     return res.scalars().all()

# @router.post("/types", response_model=EmployeeTypeRead, status_code=status.HTTP_201_CREATED)
# async def create_employee_type(payload: EmployeeTypeCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_type = EmployeeType(company_id=company.id, name=payload.name)
#     session.add(new_type)
#     await session.commit()
#     await session.refresh(new_type)
#     return new_type

# @router.put("/types/{type_id}/toggle", response_model=EmployeeTypeRead)
# async def toggle_employee_type(type_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(EmployeeType).where(EmployeeType.id == type_id, EmployeeType.company_id == company.id))
#     emp_type = res.scalar_one_or_none()
#     if not emp_type:
#         raise NotFoundError("Employee type not found")
    
#     emp_type.is_active = not emp_type.is_active
#     await session.commit()
#     await session.refresh(emp_type)
#     return emp_type

# # ── ID CARD SETTINGS ────────────────────────────────────────
# @router.get("/id-card", response_model=IDCardSettingRead)
# async def get_id_card_settings(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(IDCardSetting).where(IDCardSetting.company_id == company.id))
#     settings = res.scalar_one_or_none()
#     if not settings:
#         settings = IDCardSetting(company_id=company.id)
#         session.add(settings)
#         await session.commit()
#         await session.refresh(settings)
#     return settings

# @router.put("/id-card", response_model=IDCardSettingRead)
# async def update_id_card_settings(payload: IDCardSettingUpdate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(IDCardSetting).where(IDCardSetting.company_id == company.id))
#     settings = res.scalar_one_or_none()
#     if not settings:
#         settings = IDCardSetting(company_id=company.id)
#         session.add(settings)
#     for field, value in payload.model_dump().items():
#         setattr(settings, field, value)
#     await session.commit()
#     await session.refresh(settings)
#     return settings

# # ── WORK SHIFTS ─────────────────────────────────────────────
# @router.get("/shifts", response_model=List[WorkShiftRead])
# async def list_shifts(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(WorkShift).where(WorkShift.company_id == company.id))
#     return res.scalars().all()

# @router.post("/shifts", response_model=WorkShiftRead, status_code=status.HTTP_201_CREATED)
# async def create_shift(payload: WorkShiftCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_shift = WorkShift(company_id=company.id, **payload.model_dump())
#     session.add(new_shift)
#     await session.commit()
#     await session.refresh(new_shift)
#     return new_shift

# @router.put("/shifts/{shift_id}", response_model=WorkShiftRead)
# async def update_shift(shift_id: int, payload: WorkShiftCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(WorkShift).where(WorkShift.id == shift_id, WorkShift.company_id == company.id))
#     shift = res.scalar_one_or_none()
#     if not shift:
#         raise NotFoundError("Shift not found")
#     for field, value in payload.model_dump().items():
#         setattr(shift, field, value)
#     await session.commit()
#     await session.refresh(shift)
#     return shift

# @router.delete("/shifts/{shift_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_shift(shift_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(WorkShift).where(WorkShift.id == shift_id, WorkShift.company_id == company.id))
#     shift = res.scalar_one_or_none()
#     if not shift:
#         raise NotFoundError("Shift not found")
#     await session.delete(shift)
#     await session.commit()

# # ✅ NEW: ASSIGN SHIFT ENDPOINT
# class ShiftAssignRequest(BaseModel):
#     target_type: str  # "employee", "team", or "department"
#     target_id: int

# @router.post("/shifts/{shift_id}/assign")
# async def assign_shift(
#     shift_id: int, 
#     payload: ShiftAssignRequest,
#     session: DbSession, 
#     user: CurrentUser, 
#     company: CurrentCompany
# ):
#     _require_manage(user)
    
#     if payload.target_type == "employee":
#         res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == payload.target_id, EmployeeOrg.company_id == company.id))
#         org = res.scalar_one_or_none()
#         if org:
#             org.shift_id = shift_id
#         else:
#             session.add(EmployeeOrg(company_id=company.id, user_id=payload.target_id, shift_id=shift_id))
            
#     elif payload.target_type == "team":
#         res = await session.execute(
#             select(Team).where(Team.id == payload.target_id, Team.company_id == company.id).options(selectinload(Team.members))
#         )
#         team = res.scalar_one_or_none()
#         if not team:
#             raise NotFoundError("Team not found")
#         for member in team.members:
#             org_res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == member.id))
#             org = org_res.scalar_one_or_none()
#             if org: 
#                 org.shift_id = shift_id
#             else:
#                 session.add(EmployeeOrg(company_id=company.id, user_id=member.id, shift_id=shift_id))
                
#     elif payload.target_type == "department":
#         res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.department_id == payload.target_id, EmployeeOrg.company_id == company.id))
#         orgs = res.scalars().all()
#         for org in orgs:
#             org.shift_id = shift_id

#     await session.commit()
#     return {"success": True, "message": f"Shift assigned successfully to {payload.target_type}."}

# # ── HOLIDAY POLICIES ────────────────────────────────────────
# @router.get("/holiday-policies", response_model=List[HolidayPolicyRead])
# async def list_holiday_policies(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(HolidayPolicy).where(HolidayPolicy.company_id == company.id))
#     return res.scalars().all()

# @router.post("/holiday-policies", response_model=HolidayPolicyRead, status_code=status.HTTP_201_CREATED)
# async def create_holiday_policy(payload: HolidayPolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_policy = HolidayPolicy(company_id=company.id, **payload.model_dump())
#     session.add(new_policy)
#     await session.commit()
#     await session.refresh(new_policy)
#     return new_policy

# @router.put("/holiday-policies/{policy_id}", response_model=HolidayPolicyRead)
# async def update_holiday_policy(policy_id: int, payload: HolidayPolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(HolidayPolicy).where(HolidayPolicy.id == policy_id, HolidayPolicy.company_id == company.id))
#     policy = res.scalar_one_or_none()
#     if not policy:
#         raise NotFoundError("Holiday policy not found")
#     for field, value in payload.model_dump().items():
#         setattr(policy, field, value)
#     await session.commit()
#     await session.refresh(policy)
#     return policy

# # ── EMPLOYEE SIDE: MY SHIFT RULES ───────────────────────────
# @router.get("/my-shift-rules", response_model=WorkShiftRead)
# async def get_my_shift_rules(session: DbSession, user: CurrentUser):
#     res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == user.id))
#     org = res.scalar_one_or_none()
#     if not org or not org.shift_id:
#         raise HTTPException(status_code=404, detail="No shift assigned to your profile.")
#     res = await session.execute(select(WorkShift).where(WorkShift.id == org.shift_id))
#     shift = res.scalar_one_or_none()
#     if not shift:
#         raise HTTPException(status_code=404, detail="Shift settings not found.")
#     return shift





# # app/api/v1/endpoints/company_settings.py
# from fastapi import APIRouter, status, HTTPException
# from sqlalchemy import select, func
# from sqlalchemy.orm import selectinload
# from typing import List, Optional
# from pydantic import BaseModel

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.exceptions import NotFoundError, ForbiddenError
# from app.models.settings import (
#     EmployeeType, IDCardSetting, WorkShift, HolidayPolicy, WorkSchedulePolicy
# )
# from app.models.employee_org import EmployeeOrg
# from app.models.team import Team
# from app.schemas.settings import (
#     EmployeeTypeCreate, EmployeeTypeRead,
#     IDCardSettingUpdate, IDCardSettingRead,
#     WorkShiftCreate, WorkShiftRead,
#     HolidayPolicyCreate, HolidayPolicyRead,
#     WorkSchedulePolicyCreate, WorkSchedulePolicyRead
# )

# router = APIRouter(prefix="/company-settings", tags=["Company Settings"])

# MANAGE_ROLES = ("SUPER_ADMIN", "COMPANY_ADMIN", "ADMIN", "HR_ADMIN", "HR")

# def _require_manage(user: CurrentUser):
#     role_value = user.role.value if hasattr(user.role, "value") else str(user.role)
#     if role_value not in MANAGE_ROLES:
#         raise ForbiddenError("You do not have permission to manage company settings.")

# # ── EMPLOYEE TYPES ──────────────────────────────────────────
# @router.get("/types", response_model=List[EmployeeTypeRead])
# async def list_employee_types(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(EmployeeType).where(EmployeeType.company_id == company.id))
#     return res.scalars().all()

# @router.post("/types", response_model=EmployeeTypeRead, status_code=status.HTTP_201_CREATED)
# async def create_employee_type(payload: EmployeeTypeCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_type = EmployeeType(company_id=company.id, name=payload.name)
#     session.add(new_type)
#     await session.commit()
#     await session.refresh(new_type)
#     return new_type

# @router.put("/types/{type_id}/toggle", response_model=EmployeeTypeRead)
# async def toggle_employee_type(type_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(EmployeeType).where(EmployeeType.id == type_id, EmployeeType.company_id == company.id))
#     emp_type = res.scalar_one_or_none()
#     if not emp_type:
#         raise NotFoundError("Employee type not found")
    
#     emp_type.is_active = not emp_type.is_active
#     await session.commit()
#     await session.refresh(emp_type)
#     return emp_type

# # ── ID CARD SETTINGS ────────────────────────────────────────
# @router.get("/id-card", response_model=IDCardSettingRead)
# async def get_id_card_settings(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(IDCardSetting).where(IDCardSetting.company_id == company.id))
#     settings = res.scalar_one_or_none()
#     if not settings:
#         settings = IDCardSetting(company_id=company.id)
#         session.add(settings)
#         await session.commit()
#         await session.refresh(settings)
#     return settings

# @router.put("/id-card", response_model=IDCardSettingRead)
# async def update_id_card_settings(payload: IDCardSettingUpdate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(IDCardSetting).where(IDCardSetting.company_id == company.id))
#     settings = res.scalar_one_or_none()
#     if not settings:
#         settings = IDCardSetting(company_id=company.id)
#         session.add(settings)
#     for field, value in payload.model_dump(exclude_unset=True).items():
#         setattr(settings, field, value)
#     await session.commit()
#     await session.refresh(settings)
#     return settings

# # ── WORK SHIFTS ─────────────────────────────────────────────
# @router.get("/shifts", response_model=List[WorkShiftRead])
# async def list_shifts(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(WorkShift).where(WorkShift.company_id == company.id))
#     return res.scalars().all()

# @router.post("/shifts", response_model=WorkShiftRead, status_code=status.HTTP_201_CREATED)
# async def create_shift(payload: WorkShiftCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_shift = WorkShift(company_id=company.id, **payload.model_dump())
#     session.add(new_shift)
#     await session.commit()
#     await session.refresh(new_shift)
#     return new_shift

# @router.put("/shifts/{shift_id}", response_model=WorkShiftRead)
# async def update_shift(shift_id: int, payload: WorkShiftCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(WorkShift).where(WorkShift.id == shift_id, WorkShift.company_id == company.id))
#     shift = res.scalar_one_or_none()
#     if not shift:
#         raise NotFoundError("Shift not found")
#     for field, value in payload.model_dump().items():
#         setattr(shift, field, value)
#     await session.commit()
#     await session.refresh(shift)
#     return shift

# @router.delete("/shifts/{shift_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_shift(shift_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(WorkShift).where(WorkShift.id == shift_id, WorkShift.company_id == company.id))
#     shift = res.scalar_one_or_none()
#     if not shift:
#         raise NotFoundError("Shift not found")
#     await session.delete(shift)
#     await session.commit()

# class ShiftAssignRequest(BaseModel):
#     target_type: str
#     target_id: int

# @router.post("/shifts/{shift_id}/assign")
# async def assign_shift(
#     shift_id: int, 
#     payload: ShiftAssignRequest,
#     session: DbSession, 
#     user: CurrentUser, 
#     company: CurrentCompany
# ):
#     _require_manage(user)
    
#     if payload.target_type == "employee":
#         res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == payload.target_id, EmployeeOrg.company_id == company.id))
#         org = res.scalar_one_or_none()
#         if org:
#             org.shift_id = shift_id
#         else:
#             session.add(EmployeeOrg(company_id=company.id, user_id=payload.target_id, shift_id=shift_id))
            
#     elif payload.target_type == "team":
#         res = await session.execute(
#             select(Team).where(Team.id == payload.target_id, Team.company_id == company.id).options(selectinload(Team.members))
#         )
#         team = res.scalar_one_or_none()
#         if not team:
#             raise NotFoundError("Team not found")
#         for member in team.members:
#             org_res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == member.id))
#             org = org_res.scalar_one_or_none()
#             if org: 
#                 org.shift_id = shift_id
#             else:
#                 session.add(EmployeeOrg(company_id=company.id, user_id=member.id, shift_id=shift_id))
                
#     elif payload.target_type == "department":
#         res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.department_id == payload.target_id, EmployeeOrg.company_id == company.id))
#         orgs = res.scalars().all()
#         for org in orgs:
#             org.shift_id = shift_id

#     await session.commit()
#     return {"success": True, "message": f"Shift assigned successfully to {payload.target_type}."}

# # ── HOLIDAY POLICIES ────────────────────────────────────────
# @router.get("/holiday-policies", response_model=List[HolidayPolicyRead])
# async def list_holiday_policies(session: DbSession, company: CurrentCompany):
#     res = await session.execute(select(HolidayPolicy).where(HolidayPolicy.company_id == company.id))
#     return res.scalars().all()

# @router.post("/holiday-policies", response_model=HolidayPolicyRead, status_code=status.HTTP_201_CREATED)
# async def create_holiday_policy(payload: HolidayPolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     new_policy = HolidayPolicy(company_id=company.id, **payload.model_dump())
#     session.add(new_policy)
#     await session.commit()
#     await session.refresh(new_policy)
#     return new_policy

# @router.put("/holiday-policies/{policy_id}", response_model=HolidayPolicyRead)
# async def update_holiday_policy(policy_id: int, payload: HolidayPolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
#     _require_manage(user)
#     res = await session.execute(select(HolidayPolicy).where(HolidayPolicy.id == policy_id, HolidayPolicy.company_id == company.id))
#     policy = res.scalar_one_or_none()
#     if not policy:
#         raise NotFoundError("Holiday policy not found")
#     for field, value in payload.model_dump().items():
#         setattr(policy, field, value)
#     await session.commit()
#     await session.refresh(policy)
#     return policy

# # ── WORK SCHEDULE POLICIES ──────────────────────────────────
# @router.get("/work-schedules", response_model=List[WorkSchedulePolicyRead])
# async def list_work_schedules(session: DbSession, company: CurrentCompany):
#     # Fetch policies
#     res = await session.execute(
#         select(WorkSchedulePolicy).where(WorkSchedulePolicy.company_id == company.id)
#     )
#     policies = res.scalars().all()

#     # Fetch assigned employee counts
#     counts_res = await session.execute(
#         select(EmployeeOrg.work_schedule_id, func.count(EmployeeOrg.id))
#         .where(EmployeeOrg.company_id == company.id, EmployeeOrg.work_schedule_id.isnot(None))
#         .group_by(EmployeeOrg.work_schedule_id)
#     )
#     counts_map = {row[0]: row[1] for row in counts_res.all()}

#     # Build response
#     result = []
#     for policy in policies:
#         policy_dict = WorkSchedulePolicyRead.model_validate(policy)
#         policy_dict.employee_count = counts_map.get(policy.id, 0)
#         result.append(policy_dict)
        
#     return result

# @router.post("/work-schedules", response_model=WorkSchedulePolicyRead, status_code=status.HTTP_201_CREATED)
# async def create_work_schedule(
#     payload: WorkSchedulePolicyCreate, 
#     session: DbSession, 
#     user: CurrentUser, 
#     company: CurrentCompany
# ):
#     _require_manage(user)
#     new_policy = WorkSchedulePolicy(
#         company_id=company.id,
#         policy_name=payload.policy_name,
#         description=payload.description,
#         status=payload.status,
#         work_schedule=payload.work_schedule,
#     )
#     session.add(new_policy)
#     await session.commit()
#     await session.refresh(new_policy)
#     return new_policy

# @router.put("/work-schedules/{policy_id}", response_model=WorkSchedulePolicyRead)
# async def update_work_schedule(
#     policy_id: int, 
#     payload: WorkSchedulePolicyCreate, 
#     session: DbSession, 
#     user: CurrentUser, 
#     company: CurrentCompany
# ):
#     _require_manage(user)
#     res = await session.execute(
#         select(WorkSchedulePolicy).where(
#             WorkSchedulePolicy.id == policy_id, 
#             WorkSchedulePolicy.company_id == company.id
#         )
#     )
#     policy = res.scalar_one_or_none()
#     if not policy:
#         raise NotFoundError("Work schedule not found")
        
#     update_data = payload.model_dump(exclude_unset=True)
#     for field, value in update_data.items():
#         setattr(policy, field, value)
        
#     await session.commit()
#     await session.refresh(policy)
#     return policy

# @router.delete("/work-schedules/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_work_schedule(
#     policy_id: int, 
#     session: DbSession, 
#     user: CurrentUser, 
#     company: CurrentCompany
# ):
#     _require_manage(user)
#     res = await session.execute(
#         select(WorkSchedulePolicy).where(
#             WorkSchedulePolicy.id == policy_id, 
#             WorkSchedulePolicy.company_id == company.id
#         )
#     )
#     policy = res.scalar_one_or_none()
#     if not policy:
#         raise NotFoundError("Work schedule not found")
        
#     await session.delete(policy)
#     await session.commit()

# # ✅ ASSIGN WORK SCHEDULE
# class ScheduleAssignRequest(BaseModel):
#     target_type: str
#     target_id: int

# @router.post("/work-schedules/{policy_id}/assign")
# async def assign_work_schedule(
#     policy_id: int, 
#     payload: ScheduleAssignRequest,
#     session: DbSession, 
#     user: CurrentUser, 
#     company: CurrentCompany
# ):
#     _require_manage(user)
    
#     if payload.target_type == "employee":
#         res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == payload.target_id, EmployeeOrg.company_id == company.id))
#         org = res.scalar_one_or_none()
#         if org:
#             org.work_schedule_id = policy_id
#         else:
#             session.add(EmployeeOrg(company_id=company.id, user_id=payload.target_id, work_schedule_id=policy_id))
            
#     elif payload.target_type == "team":
#         res = await session.execute(
#             select(Team).where(Team.id == payload.target_id, Team.company_id == company.id).options(selectinload(Team.members))
#         )
#         team = res.scalar_one_or_none()
#         if not team:
#             raise NotFoundError("Team not found")
#         for member in team.members:
#             org_res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == member.id))
#             org = org_res.scalar_one_or_none()
#             if org: 
#                 org.work_schedule_id = policy_id
#             else:
#                 session.add(EmployeeOrg(company_id=company.id, user_id=member.id, work_schedule_id=policy_id))

#     await session.commit()
#     return {"success": True, "message": f"Schedule assigned successfully to {payload.target_type}."}

# # ── EMPLOYEE SIDE: MY SHIFT RULES ───────────────────────────
# @router.get("/my-shift-rules", response_model=WorkShiftRead)
# async def get_my_shift_rules(session: DbSession, user: CurrentUser):
#     res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == user.id))
#     org = res.scalar_one_or_none()
#     if not org or not org.shift_id:
#         raise HTTPException(status_code=404, detail="No shift assigned to your profile.")
#     res = await session.execute(select(WorkShift).where(WorkShift.id == org.shift_id))
#     shift = res.scalar_one_or_none()
#     if not shift:
#         raise HTTPException(status_code=404, detail="Shift settings not found.")
#     return shift






# # ── EMPLOYEE SIDE: MY WORK SCHEDULE ─────────────────────────
# # app/api/v1/endpoints/company_settings.py
# # ── EMPLOYEE SIDE: MY WORK SCHEDULE ─────────────────────────
# @router.get("/my-work-schedule", response_model=WorkSchedulePolicyRead)
# async def get_my_work_schedule(session: DbSession, user: CurrentUser, company: CurrentCompany):
#     res = await session.execute(
#         select(EmployeeOrg).where(
#             EmployeeOrg.user_id == user.id,
#             EmployeeOrg.company_id == company.id,
#         )
#     )
#     org = res.scalar_one_or_none()

#     if not org or not org.work_schedule_id:
#         raise HTTPException(status_code=404, detail="No work schedule assigned to your profile.")

#     res = await session.execute(
#         select(WorkSchedulePolicy).where(
#             WorkSchedulePolicy.id == org.work_schedule_id,
#             WorkSchedulePolicy.company_id == company.id,
#         )
#     )
#     schedule = res.scalar_one_or_none()

#     if not schedule:
#         raise HTTPException(status_code=404, detail="Work schedule settings not found.")

#     return schedule





# app/api/v1/endpoints/company_settings.py
from fastapi import APIRouter, status, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List, Optional
from pydantic import BaseModel

from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.exceptions import NotFoundError, ForbiddenError
from app.models.settings import (
    EmployeeType, IDCardSetting, WorkShift, HolidayPolicy, WorkSchedulePolicy
)
from app.models.org import EmployeeOrg
from app.models.team import Team
from app.schemas.settings import (
    EmployeeTypeCreate, EmployeeTypeRead,
    IDCardSettingUpdate, IDCardSettingRead,
    WorkShiftCreate, WorkShiftRead,
    HolidayPolicyCreate, HolidayPolicyRead,
    WorkSchedulePolicyCreate, WorkSchedulePolicyRead
)
from app.models.company_location import CompanyLocation
from app.models.company_inbox_setting import CompanyInboxSetting
from app.models.company import Company
from app.models.user import UserRole
from app.schemas.company_settings import LocationCreate, LocationRead, LogoUpdate
from app.services.activity_logger import log_activity
from app.models.audit import ActivityLog

router = APIRouter(prefix="/company-settings", tags=["Company Settings"])

MANAGE_ROLES = ("SUPER_ADMIN", "COMPANY_ADMIN", "ADMIN", "HR_ADMIN", "HR")

def _require_manage(user: CurrentUser):
    role_value = user.role.value if hasattr(user.role, "value") else str(user.role)
    if role_value not in MANAGE_ROLES:
        raise ForbiddenError("You do not have permission to manage company settings.")


class InboxSettingUpdate(BaseModel):
    enabled: bool


@router.get("/inbox")
async def get_inbox_setting(session: DbSession, user: CurrentUser, company: CurrentCompany):
    setting = await session.get(CompanyInboxSetting, company.id)
    return {"enabled": setting.enabled if setting is not None else True}


@router.put("/inbox")
async def update_inbox_setting(payload: InboxSettingUpdate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    if user.role not in (UserRole.super_admin, UserRole.company_admin, UserRole.admin, UserRole.hr_admin):
        raise ForbiddenError("Only company administrators can manage Inbox")
    await session.execute(select(Company.id).where(Company.id == company.id).with_for_update())
    setting = (await session.execute(
        select(CompanyInboxSetting).where(CompanyInboxSetting.company_id == company.id).with_for_update()
    )).scalar_one_or_none()
    if setting is None:
        setting = CompanyInboxSetting(company_id=company.id)
        session.add(setting)
    setting.enabled = payload.enabled
    await log_activity(
        session, company_id=company.id, user_id=user.id,
        action="company.inbox_updated", entity_type="company", entity_id=company.id,
        title="Inbox setting updated",
        description="Inbox enabled" if payload.enabled else "Inbox disabled",
    )
    await session.commit()
    return {"enabled": payload.enabled}

# ── EMPLOYEE TYPES ──────────────────────────────────────────
@router.get("/types", response_model=List[EmployeeTypeRead])
async def list_employee_types(session: DbSession, company: CurrentCompany):
    res = await session.execute(select(EmployeeType).where(EmployeeType.company_id == company.id))
    return res.scalars().all()

@router.post("/types", response_model=EmployeeTypeRead, status_code=status.HTTP_201_CREATED)
async def create_employee_type(payload: EmployeeTypeCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    new_type = EmployeeType(company_id=company.id, name=payload.name)
    session.add(new_type)
    await session.flush()
    await log_activity(
        session,
        company_id=company.id,
        user_id=user.id,
        action="employee_type.created",
        entity_type="employee_type",
        entity_id=new_type.id,
        title="Employee type created",
        description=f"Created employee type {new_type.name}",
    )
    await session.commit()
    await session.refresh(new_type)
    return new_type

@router.put("/types/{type_id}/toggle", response_model=EmployeeTypeRead)
async def toggle_employee_type(type_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    res = await session.execute(select(EmployeeType).where(EmployeeType.id == type_id, EmployeeType.company_id == company.id))
    emp_type = res.scalar_one_or_none()
    if not emp_type:
        raise NotFoundError("Employee type not found")
    emp_type.is_active = not emp_type.is_active
    await log_activity(
        session,
        company_id=company.id,
        user_id=user.id,
        action="employee_type.toggled",
        entity_type="employee_type",
        entity_id=emp_type.id,
        title="Employee type updated",
        description=f"{emp_type.name} was {'activated' if emp_type.is_active else 'deactivated'}",
    )
    await session.commit()
    await session.refresh(emp_type)
    return emp_type

# ── ID CARD SETTINGS ────────────────────────────────────────
@router.get("/id-card", response_model=IDCardSettingRead)
async def get_id_card_settings(session: DbSession, company: CurrentCompany):
    res = await session.execute(select(IDCardSetting).where(IDCardSetting.company_id == company.id))
    settings = res.scalar_one_or_none()
    if not settings:
        settings = IDCardSetting(company_id=company.id)
        session.add(settings)
        await session.commit()
        await session.refresh(settings)
    return settings

@router.put("/id-card", response_model=IDCardSettingRead)
async def update_id_card_settings(payload: IDCardSettingUpdate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    res = await session.execute(select(IDCardSetting).where(IDCardSetting.company_id == company.id))
    settings = res.scalar_one_or_none()
    if not settings:
        settings = IDCardSetting(company_id=company.id)
        session.add(settings)
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(settings, field, value)
    await session.flush()
    await log_activity(
        session,
        company_id=company.id,
        user_id=user.id,
        action="id_card.updated",
        entity_type="id_card_setting",
        entity_id=settings.id,
        title="ID card settings updated",
        description="Updated: " + (", ".join(sorted(changes)) or "no fields"),
    )
    await session.commit()
    await session.refresh(settings)
    return settings

# ── WORK SHIFTS ─────────────────────────────────────────────
@router.get("/shifts", response_model=List[WorkShiftRead])
async def list_shifts(session: DbSession, company: CurrentCompany):
    res = await session.execute(select(WorkShift).where(WorkShift.company_id == company.id))
    return res.scalars().all()

@router.post("/shifts", response_model=WorkShiftRead, status_code=status.HTTP_201_CREATED)
async def create_shift(payload: WorkShiftCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    new_shift = WorkShift(company_id=company.id, **payload.model_dump())
    session.add(new_shift)
    await session.commit()
    await session.refresh(new_shift)
    return new_shift

@router.put("/shifts/{shift_id}", response_model=WorkShiftRead)
async def update_shift(shift_id: int, payload: WorkShiftCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    res = await session.execute(select(WorkShift).where(WorkShift.id == shift_id, WorkShift.company_id == company.id))
    shift = res.scalar_one_or_none()
    if not shift:
        raise NotFoundError("Shift not found")
    for field, value in payload.model_dump().items():
        setattr(shift, field, value)
    await session.commit()
    await session.refresh(shift)
    return shift

@router.delete("/shifts/{shift_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_shift(shift_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    res = await session.execute(select(WorkShift).where(WorkShift.id == shift_id, WorkShift.company_id == company.id))
    shift = res.scalar_one_or_none()
    if not shift:
        raise NotFoundError("Shift not found")
    await session.delete(shift)
    await session.commit()

class ShiftAssignRequest(BaseModel):
    target_type: str
    target_id: int

@router.post("/shifts/{shift_id}/assign")
async def assign_shift(shift_id: int, payload: ShiftAssignRequest, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    if payload.target_type == "employee":
        res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == payload.target_id, EmployeeOrg.company_id == company.id))
        org = res.scalar_one_or_none()
        if org:
            org.shift_id = shift_id
        else:
            session.add(EmployeeOrg(company_id=company.id, user_id=payload.target_id, shift_id=shift_id))
    elif payload.target_type == "team":
        res = await session.execute(select(Team).where(Team.id == payload.target_id, Team.company_id == company.id).options(selectinload(Team.members)))
        team = res.scalar_one_or_none()
        if not team:
            raise NotFoundError("Team not found")
        for member in team.members:
            org_res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == member.id))
            org = org_res.scalar_one_or_none()
            if org:
                org.shift_id = shift_id
            else:
                session.add(EmployeeOrg(company_id=company.id, user_id=member.id, shift_id=shift_id))
    elif payload.target_type == "department":
        res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.department_id == payload.target_id, EmployeeOrg.company_id == company.id))
        orgs = res.scalars().all()
        for org in orgs:
            org.shift_id = shift_id
    await session.commit()
    return {"success": True, "message": f"Shift assigned successfully to {payload.target_type}."}

# ── HOLIDAY POLICIES ────────────────────────────────────────
@router.get("/holiday-policies", response_model=List[HolidayPolicyRead])
async def list_holiday_policies(session: DbSession, company: CurrentCompany):
    res = await session.execute(select(HolidayPolicy).where(HolidayPolicy.company_id == company.id))
    return res.scalars().all()

@router.post("/holiday-policies", response_model=HolidayPolicyRead, status_code=status.HTTP_201_CREATED)
async def create_holiday_policy(payload: HolidayPolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    new_policy = HolidayPolicy(company_id=company.id, **payload.model_dump())
    session.add(new_policy)
    await session.commit()
    await session.refresh(new_policy)
    return new_policy

@router.put("/holiday-policies/{policy_id}", response_model=HolidayPolicyRead)
async def update_holiday_policy(policy_id: int, payload: HolidayPolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    res = await session.execute(select(HolidayPolicy).where(HolidayPolicy.id == policy_id, HolidayPolicy.company_id == company.id))
    policy = res.scalar_one_or_none()
    if not policy:
        raise NotFoundError("Holiday policy not found")
    for field, value in payload.model_dump().items():
        setattr(policy, field, value)
    await session.commit()
    await session.refresh(policy)
    return policy

# ── WORK SCHEDULE POLICIES ──────────────────────────────────
@router.get("/work-schedules", response_model=List[WorkSchedulePolicyRead])
async def list_work_schedules(session: DbSession, company: CurrentCompany):
    res = await session.execute(select(WorkSchedulePolicy).where(WorkSchedulePolicy.company_id == company.id))
    policies = res.scalars().all()

    counts_res = await session.execute(
        select(EmployeeOrg.work_schedule_id, func.count(EmployeeOrg.id))
        .where(EmployeeOrg.company_id == company.id, EmployeeOrg.work_schedule_id.isnot(None))
        .group_by(EmployeeOrg.work_schedule_id)
    )
    counts_map = {row[0]: row[1] for row in counts_res.all()}

    result = []
    for policy in policies:
        policy_dict = WorkSchedulePolicyRead.model_validate(policy)
        policy_dict.employee_count = counts_map.get(policy.id, 0)
        result.append(policy_dict)
    return result

@router.post("/work-schedules", response_model=WorkSchedulePolicyRead, status_code=status.HTTP_201_CREATED)
async def create_work_schedule(payload: WorkSchedulePolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    new_policy = WorkSchedulePolicy(
        company_id=company.id,
        policy_name=payload.policy_name,
        description=payload.description,
        status=payload.status,
        work_schedule=payload.work_schedule,
    )
    session.add(new_policy)
    await session.commit()
    await session.refresh(new_policy)
    return new_policy

@router.put("/work-schedules/{policy_id}", response_model=WorkSchedulePolicyRead)
async def update_work_schedule(policy_id: int, payload: WorkSchedulePolicyCreate, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    res = await session.execute(select(WorkSchedulePolicy).where(WorkSchedulePolicy.id == policy_id, WorkSchedulePolicy.company_id == company.id))
    policy = res.scalar_one_or_none()
    if not policy:
        raise NotFoundError("Work schedule not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(policy, field, value)
    await session.commit()
    await session.refresh(policy)
    return policy

@router.delete("/work-schedules/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_work_schedule(policy_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)
    res = await session.execute(select(WorkSchedulePolicy).where(WorkSchedulePolicy.id == policy_id, WorkSchedulePolicy.company_id == company.id))
    policy = res.scalar_one_or_none()
    if not policy:
        raise NotFoundError("Work schedule not found")
    await session.delete(policy)
    await session.commit()

# ── ASSIGN WORK SCHEDULE ────────────────────────────────────
class ScheduleAssignRequest(BaseModel):
    target_type: str
    target_id: int

@router.post("/work-schedules/{policy_id}/assign")
async def assign_work_schedule(policy_id: int, payload: ScheduleAssignRequest, session: DbSession, user: CurrentUser, company: CurrentCompany):
    _require_manage(user)

    if payload.target_type == "employee":
        res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == payload.target_id, EmployeeOrg.company_id == company.id))
        org = res.scalar_one_or_none()
        if org:
            org.work_schedule_id = policy_id
        else:
            session.add(EmployeeOrg(company_id=company.id, user_id=payload.target_id, work_schedule_id=policy_id))

    elif payload.target_type == "team":
        res = await session.execute(select(Team).where(Team.id == payload.target_id, Team.company_id == company.id).options(selectinload(Team.members)))
        team = res.scalar_one_or_none()
        if not team:
            raise NotFoundError("Team not found")
        for member in team.members:
            org_res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == member.id))
            org = org_res.scalar_one_or_none()
            if org:
                org.work_schedule_id = policy_id
            else:
                session.add(EmployeeOrg(company_id=company.id, user_id=member.id, work_schedule_id=policy_id))

    await session.commit()
    return {"success": True, "message": f"Schedule assigned successfully to {payload.target_type}."}

# ── EMPLOYEE SIDE: MY SHIFT RULES ───────────────────────────
@router.get("/my-shift-rules", response_model=WorkShiftRead)
async def get_my_shift_rules(session: DbSession, user: CurrentUser):
    res = await session.execute(select(EmployeeOrg).where(EmployeeOrg.user_id == user.id))
    org = res.scalar_one_or_none()
    if not org or not org.shift_id:
        raise HTTPException(status_code=404, detail="No shift assigned to your profile.")
    res = await session.execute(select(WorkShift).where(WorkShift.id == org.shift_id))
    shift = res.scalar_one_or_none()
    if not shift:
        raise HTTPException(status_code=404, detail="Shift settings not found.")
    return shift

# ── EMPLOYEE SIDE: MY WORK SCHEDULE ─────────────────────────
@router.get("/my-work-schedule", response_model=WorkSchedulePolicyRead)
async def get_my_work_schedule(session: DbSession, user: CurrentUser, company: CurrentCompany):
    res = await session.execute(
        select(EmployeeOrg).where(
            EmployeeOrg.user_id == user.id,
            EmployeeOrg.company_id == company.id,
        )
    )
    org = res.scalar_one_or_none()

    if not org or not org.work_schedule_id:
        raise HTTPException(status_code=404, detail="No work schedule assigned to your profile.")

    res = await session.execute(
        select(WorkSchedulePolicy).where(
            WorkSchedulePolicy.id == org.work_schedule_id,
            WorkSchedulePolicy.company_id == company.id,
        )
    )
    schedule = res.scalar_one_or_none()

    if not schedule:
        raise HTTPException(status_code=404, detail="Work schedule settings not found.")

    # Safely construct the response to avoid Pydantic validation errors
    return WorkSchedulePolicyRead(
        id=schedule.id,
        policy_name=schedule.policy_name,
        description=schedule.description,
        status=schedule.status,
        work_schedule=schedule.work_schedule,
        created_at=schedule.created_at,
        employee_count=0,
    )
    
    
 # ── COMPANY LOGO ──────────────────────────────────────────

@router.get("/logo")
async def get_company_logo(company: CurrentCompany):
    return {
        "success": True,
        "logo_url": company.logo_url,
        "company_name": company.name,
        "legal_name": company.legal_name,
        "address": company.address,
        "pan": company.pan,
        "tan": company.tan,
        "currency": company.currency,
    }


@router.post("/logo", response_model=dict)
async def update_company_logo(
    payload: LogoUpdate,
    session: DbSession,
    company: CurrentCompany,
):
    company.logo_url = payload.logo_url

    await session.commit()
    await session.refresh(company)

    return {
        "success": True,
        "message": "Company logo saved successfully",
        "logo_url": company.logo_url
    }
# ── WORK LOCATIONS ──────────────────────────────────────────
# ── WORK LOCATIONS ──────────────────────────────────────────
@router.get("/locations", response_model=List[LocationRead])
async def list_locations(session: DbSession, company: CurrentCompany):
    res = await session.execute(
        select(CompanyLocation).where(CompanyLocation.company_id == company.id)
    )
    return res.scalars().all()


@router.post("/locations", response_model=LocationRead, status_code=status.HTTP_201_CREATED)
async def create_location(
    payload: LocationCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    new_loc = CompanyLocation(
        company_id=company.id,
        **payload.model_dump()
    )
    session.add(new_loc)
    await session.flush()   # ← get new_loc.id before commit

    # ✅ Log the activity so it appears in the activity feed
    await log_activity(
        session,
        company_id=company.id,
        user_id=user.id,
        action="location.created",
        entity_type="company_location",
        entity_id=new_loc.id,
        title=f"Added work location: {new_loc.location_name}",
        description=f"{new_loc.city}, {new_loc.state} · {new_loc.latitude:.5f}, {new_loc.longitude:.5f}",
        metadata={
            "city": new_loc.city,
            "state": new_loc.state,
            "latitude": new_loc.latitude,
            "longitude": new_loc.longitude,
        },
    )

    await session.commit()
    await session.refresh(new_loc)
    return new_loc


# ─────────────────────────────────────────────
# UPDATE WORK LOCATION
# PUT /company-settings/locations/{loc_id}
# ─────────────────────────────────────────────

@router.put("/locations/{loc_id}", response_model=LocationRead)
async def update_location(
    loc_id: int,
    payload: LocationCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)

    result = await session.execute(
        select(CompanyLocation).where(
            CompanyLocation.id == loc_id,
            CompanyLocation.company_id == company.id,
        )
    )

    location = result.scalar_one_or_none()

    if not location:
        raise NotFoundError("Work location not found")

    # Update existing record; do not create a new record
    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(location, field, value)

    await session.flush()

    # Activity logging
    await log_activity(
        session,
        company_id=company.id,
        user_id=user.id,
        action="location.updated",
        entity_type="company_location",
        entity_id=location.id,
        title=f"Updated work location: {location.location_name}",
        description=f"{location.city}, {location.state}",
        metadata={
            "city": location.city,
            "state": location.state,
            "latitude": location.latitude,
            "longitude": location.longitude,
        },
    )

    await session.commit()
    await session.refresh(location)

    return location



# ─────────────────────────────────────────────
# DELETE WORK LOCATION
# DELETE /company-settings/locations/{loc_id}
# ─────────────────────────────────────────────
@router.delete("/locations/{loc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_location(
    loc_id: int,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)

    result = await session.execute(
        select(CompanyLocation).where(
            CompanyLocation.id == loc_id,
            CompanyLocation.company_id == company.id,
        )
    )
    location = result.scalar_one_or_none()

    if not location:
        raise NotFoundError("Work location not found")

    # Snapshot fields BEFORE delete so the log row has something to show
    location_name = location.location_name
    city = location.city
    state = location.state

    await session.delete(location)
    await session.flush()

    await log_activity(
        session,
        company_id=company.id,
        user_id=user.id,
        action="location.deleted",
        entity_type="company_location",
        entity_id=loc_id,
        title=f"Deleted work location: {location_name}",
        description=f"{city}, {state}",
        metadata={
            "city": city,
            "state": state,
            "location_name": location_name,
        },
    )

    await session.commit()
    # 204 = No Content; FastAPI will send an empty body
    return None



# ─────────────────────────────────────────────
# ACTIVITY LOG — list recent entries
# GET /company-settings/activity-logs?entity_type=company_location&limit=50
# ─────────────────────────────────────────────
@router.get("/activity-logs")
async def list_activity_logs(
    session: DbSession,
    company: CurrentCompany,
    entity_type: Optional[str] = None,
    limit: int = 50,
):
    stmt = (
        select(ActivityLog)
        .where(ActivityLog.company_id == company.id)
        .order_by(ActivityLog.id.desc())
        .limit(max(1, min(limit, 200)))
    )
    if entity_type:
        stmt = stmt.where(ActivityLog.entity == entity_type)

    rows = (await session.execute(stmt)).scalars().all()

    return [
        {
            "id": row.id,
            "action": row.action,
            "module": row.module,
            "entity": row.entity,
            "entity_id": row.entity_id,
            "actor_id": row.actor_id,
            "diff": row.diff or {},
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]