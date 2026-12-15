# from datetime import date, datetime

# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.payroll import (
#     Allowance, Deduction, PayrollActivity, PayrollBatch, PayrollBatchMember,
#     PayrollForm, PayrollRun, PayrollSettings, PaySlipSetting, Payslip, Settlement,
# )
# from app.models.user import User, UserRole
# from app.schemas.payroll import (
#     AllowanceCreate, AllowanceRead, AllowanceUpdate,
#     BatchCreate, BatchRead, BatchUpdate,
#     DeductionCreate, DeductionRead, DeductionUpdate,
#     PayrollFormCreate, PayrollFormRead,
#     PayrollRunCreate, PayrollRunRead, PayslipRead,
#     PayrollSettingsRead, PayrollSettingsUpdate,
#     PaySlipSettingRead, PaySlipSettingUpdate,
#     SettlementCreate, SettlementRead,
# )
# from app.services.payroll_service import (
#     compute_payslip_for_member, compute_run_totals,
# )

# router = APIRouter(prefix="/payroll", tags=["payroll"])
# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# def _log(session, user, action, description, entity_type=None, entity_id=None):
#     session.add(PayrollActivity(
#         user_id=getattr(user, "id", None), action=action,
#         description=description, entity_type=entity_type, entity_id=entity_id,
#     ))


# # ---------- Batches ----------
# @router.get("/batches", response_model=list[BatchRead])
# async def list_batches(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollBatch).order_by(PayrollBatch.name))
#     out = []
#     for b in result.scalars().all():
#         out.append({
#             "id": b.id, "name": b.name, "description": b.description,
#             "status": b.status, "created_by_id": b.created_by_id,
#             "last_payroll_run_at": b.last_payroll_run_at,
#             "created_at": b.created_at,
#             "member_count": len(b.members or []),
#             "members": [
#                 {
#                     "id": m.id, "user_id": m.user_id,
#                     "name": m.user.name if m.user else None,
#                     "email": m.user.email if m.user else None,
#                     "monthly_basic": float(m.monthly_basic or 0),
#                     "monthly_hra": float(m.monthly_hra or 0),
#                     "monthly_allowances": float(m.monthly_allowances or 0),
#                     "joined_on": m.joined_on,
#                 } for m in (b.members or [])
#             ],
#         })
#     return out


# @router.get("/batches/{batch_id}", response_model=BatchRead)
# async def get_batch(batch_id: int, session: DbSession, _: CurrentUser):
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     return {
#         "id": b.id, "name": b.name, "description": b.description, "status": b.status,
#         "created_by_id": b.created_by_id, "last_payroll_run_at": b.last_payroll_run_at,
#         "created_at": b.created_at, "member_count": len(b.members or []),
#         "members": [
#             {
#                 "id": m.id, "user_id": m.user_id,
#                 "name": m.user.name if m.user else None,
#                 "email": m.user.email if m.user else None,
#                 "monthly_basic": float(m.monthly_basic or 0),
#                 "monthly_hra": float(m.monthly_hra or 0),
#                 "monthly_allowances": float(m.monthly_allowances or 0),
#                 "joined_on": m.joined_on,
#             } for m in (b.members or [])
#         ],
#     }


# @router.post("/batches", response_model=BatchRead, status_code=status.HTTP_201_CREATED)
# async def create_batch(payload: BatchCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create batches")
#     existing = await session.execute(select(PayrollBatch).where(PayrollBatch.name == payload.name))
#     if existing.scalar_one_or_none():
#         raise ConflictError("Batch name already exists")

#     batch = PayrollBatch(
#         name=payload.name.strip(), description=payload.description,
#         status=payload.status or "Active", created_by_id=current_user.id,
#     )
#     session.add(batch)
#     await session.flush()

#     for m in payload.members:
#         session.add(PayrollBatchMember(
#             batch_id=batch.id, user_id=m.user_id,
#             monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#             monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#         ))

#     _log(session, current_user, "batch.create", f"Created batch {batch.name}", "PayrollBatch", batch.id)
#     await session.commit()
#     await session.refresh(batch)
#     return await get_batch(batch.id, session, current_user)


# @router.put("/batches/{batch_id}", response_model=BatchRead)
# async def update_batch(batch_id: int, payload: BatchUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     data = payload.model_dump(exclude_unset=True, by_alias=False)
#     for f in ("name", "description", "status"):
#         if f in data:
#             setattr(b, f, data[f])
#     if payload.members is not None:
#         for m in list(b.members or []):
#             await session.delete(m)
#         await session.flush()
#         for m in payload.members:
#             session.add(PayrollBatchMember(
#                 batch_id=b.id, user_id=m.user_id,
#                 monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#                 monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#             ))
#     _log(session, current_user, "batch.update", f"Updated batch {b.name}", "PayrollBatch", b.id)
#     await session.commit()
#     await session.refresh(b)
#     return await get_batch(b.id, session, current_user)


# @router.delete("/batches/{batch_id}")
# async def delete_batch(batch_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     await session.delete(b)
#     await session.commit()
#     return {"success": True}


# # ---------- Allowances ----------
# @router.get("/allowances", response_model=list[AllowanceRead])
# async def list_allowances(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Allowance).order_by(Allowance.display_name))
#     return list(result.scalars().all())


# @router.post("/allowances", response_model=AllowanceRead, status_code=status.HTTP_201_CREATED)
# async def create_allowance(payload: AllowanceCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = Allowance(**payload.model_dump())
#     session.add(a)
#     _log(session, current_user, "allowance.create", f"Added allowance {a.display_name}", "Allowance", None)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.put("/allowances/{allowance_id}", response_model=AllowanceRead)
# async def update_allowance(allowance_id: int, payload: AllowanceUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a:
#         raise NotFoundError("Allowance not found")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(a, k, v)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.delete("/allowances/{allowance_id}")
# async def delete_allowance(allowance_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a:
#         raise NotFoundError("Allowance not found")
#     await session.delete(a)
#     await session.commit()
#     return {"success": True}


# # ---------- Deductions ----------
# @router.get("/deductions", response_model=list[DeductionRead])
# async def list_deductions(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Deduction).order_by(Deduction.display_name))
#     return list(result.scalars().all())


# @router.post("/deductions", response_model=DeductionRead, status_code=status.HTTP_201_CREATED)
# async def create_deduction(payload: DeductionCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = Deduction(**payload.model_dump())
#     session.add(d)
#     _log(session, current_user, "deduction.create", f"Added deduction {d.display_name}", "Deduction", None)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.put("/deductions/{deduction_id}", response_model=DeductionRead)
# async def update_deduction(deduction_id: int, payload: DeductionUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d:
#         raise NotFoundError("Deduction not found")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(d, k, v)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.delete("/deductions/{deduction_id}")
# async def delete_deduction(deduction_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d:
#         raise NotFoundError("Deduction not found")
#     await session.delete(d)
#     await session.commit()
#     return {"success": True}


# # ---------- Settings ----------
# async def _get_or_create_settings(session) -> PayrollSettings:
#     result = await session.execute(select(PayrollSettings).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PayrollSettings()
#         session.add(s)
#         await session.commit()
#         await session.refresh(s)
#     return s


# @router.get("/settings", response_model=PayrollSettingsRead)
# async def get_settings(session: DbSession, _: CurrentUser):
#     return await _get_or_create_settings(session)


# @router.put("/settings", response_model=PayrollSettingsRead)
# async def update_settings(payload: PayrollSettingsUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payroll settings")
#     s = await _get_or_create_settings(session)
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     _log(session, current_user, "settings.update", "Updated payroll settings", "PayrollSettings", s.id)
#     await session.commit()
#     await session.refresh(s)
#     return s


# @router.get("/payslip-settings", response_model=PaySlipSettingRead)
# async def get_payslip_settings(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PaySlipSetting).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting()
#         session.add(s)
#         await session.commit()
#         await session.refresh(s)
#     return s


# @router.put("/payslip-settings", response_model=PaySlipSettingRead)
# async def update_payslip_settings(payload: PaySlipSettingUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payslip settings")
#     result = await session.execute(select(PaySlipSetting).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting()
#         session.add(s)
#         await session.flush()
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Runs ----------
# @router.get("/runs", response_model=list[PayrollRunRead])
# async def list_runs(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollRun).order_by(PayrollRun.started_at.desc()))
#     return list(result.scalars().all())


# @router.get("/runs/{run_id}", response_model=PayrollRunRead)
# async def get_run(run_id: int, session: DbSession, _: CurrentUser):
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     return r


# @router.post("/runs", response_model=PayrollRunRead, status_code=status.HTTP_201_CREATED)
# async def create_run(payload: PayrollRunCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can start payroll")

#     batch = await session.get(PayrollBatch, payload.batch_id)
#     if not batch:
#         raise NotFoundError("Batch not found")

#     settings = await _get_or_create_settings(session)

#     run = PayrollRun(
#         batch_id=batch.id,
#         pay_period_start=payload.pay_period_start,
#         pay_period_end=payload.pay_period_end,
#         payroll_type=payload.payroll_type or "Monthly",
#         status="Processing",
#         started_by_id=current_user.id,
#         notes=payload.notes,
#     )
#     session.add(run)
#     await session.flush()

#     for member in batch.members or []:
#         session.add(compute_payslip_for_member(member, run, settings))

#     await session.flush()
#     await session.refresh(run, ["payslips"])
#     compute_run_totals(run)
#     batch.last_payroll_run_at = datetime.utcnow()

#     _log(session, current_user, "run.create", f"Started payroll for {batch.name}", "PayrollRun", run.id)
#     await session.commit()
#     await session.refresh(run)
#     return run


# @router.post("/runs/{run_id}/complete", response_model=PayrollRunRead)
# async def complete_run(run_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can complete payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     r.status = "Completed"
#     r.completed_at = datetime.utcnow()
#     _log(session, current_user, "run.complete", f"Completed payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.post("/runs/{run_id}/void", response_model=PayrollRunRead)
# async def void_run(run_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can void payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     r.status = "Voided"
#     _log(session, current_user, "run.void", f"Voided payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.get("/runs/{run_id}/payslips", response_model=list[PayslipRead])
# async def list_run_payslips(run_id: int, session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Payslip).where(Payslip.payroll_run_id == run_id))
#     return list(result.scalars().all())


# # ---------- Payslips ----------
# @router.get("/payslips", response_model=list[PayslipRead])
# async def list_payslips(
#     session: DbSession, current_user: CurrentUser,
#     user_id: int | None = None, year: int | None = None,
# ):
#     stmt = select(Payslip).order_by(Payslip.created_at.desc())
#     if not _is_hr(current_user):
#         stmt = stmt.where(Payslip.user_id == current_user.id)
#     elif user_id:
#         stmt = stmt.where(Payslip.user_id == user_id)
#     if year:
#         stmt = stmt.where(
#             Payslip.created_at >= date(year, 1, 1),
#             Payslip.created_at < date(year + 1, 1, 1),
#         )
#     result = await session.execute(stmt)
#     return list(result.scalars().all())


# # ---------- Forms ----------
# @router.get("/forms", response_model=list[PayrollFormRead])
# async def list_forms(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollForm).order_by(PayrollForm.created_on.desc()))
#     return list(result.scalars().all())


# @router.post("/forms", response_model=PayrollFormRead, status_code=status.HTTP_201_CREATED)
# async def create_form(payload: PayrollFormCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can generate forms")
#     f = PayrollForm(
#         form_type=payload.form_type, financial_year=payload.financial_year,
#         created_by_id=current_user.id, created_for_id=payload.created_for_id,
#     )
#     session.add(f)
#     _log(session, current_user, "form.create", f"Generated {f.form_type}", "PayrollForm", None)
#     await session.commit()
#     await session.refresh(f)
#     return f


# # ---------- Settlements ----------
# @router.get("/settlements", response_model=list[SettlementRead])
# async def list_settlements(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Settlement).order_by(Settlement.run_date.desc()))
#     return list(result.scalars().all())


# @router.post("/settlements", response_model=SettlementRead, status_code=status.HTTP_201_CREATED)
# async def create_settlement(payload: SettlementCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create settlements")
#     s = Settlement(**payload.model_dump())
#     session.add(s)
#     _log(session, current_user, "settlement.create", f"Added settlement for user {s.user_id}", "Settlement", None)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Dashboard ----------
# @router.get("/dashboard")
# async def get_dashboard(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Payslip).order_by(Payslip.created_at.desc()).limit(500))
#     slips = list(result.scalars().all())

#     total_gross = sum((s.gross for s in slips), start=0)
#     total_net = sum((s.net_amount for s in slips), start=0)
#     total_tds = sum((s.income_tax + s.surcharge + s.cess for s in slips), start=0)
#     total_pt = sum((s.professional_tax for s in slips), start=0)
#     total_epf = sum((s.pf_employee for s in slips), start=0)
#     total_er_pf = sum((s.pf_employer for s in slips), start=0)
#     total_esi_emp = sum((s.esi_employee for s in slips), start=0)
#     total_esi_er = sum((s.esi_employer for s in slips), start=0)

#     return {
#         "payDetails": {
#             "gross": float(total_gross), "netPay": float(total_net),
#             "tds": float(total_tds), "pt": float(total_pt),
#         },
#         "pfEsi": {
#             "epf": float(total_epf), "eesi": float(total_esi_emp),
#             "erPf": float(total_er_pf), "erEsi": float(total_esi_er),
#         },
#         "employeeDeduction": {
#             "pf": float(total_epf), "pt": float(total_pt), "esi": float(total_esi_emp),
#         },
#         "employerDeduction": {
#             "pf": float(total_er_pf), "esi": float(total_esi_er),
#         },
#     }


# # ---------- Activities ----------
# @router.get("/activities")
# async def list_activities(session: DbSession, _: CurrentUser, limit: int = 50):
#     result = await session.execute(
#         select(PayrollActivity)
#         .order_by(PayrollActivity.created_at.desc())
#         .limit(max(1, min(limit, 200)))
#     )
#     return [
#         {
#             "id": a.id, "action": a.action, "description": a.description,
#             "entityType": a.entity_type, "entityId": a.entity_id,
#             "createdAt": a.created_at,
#             "user": (
#                 {
#                     "id": a.user.id, "name": a.user.name,
#                     "email": a.user.email, "profileImage": a.user.profile_image,
#                 } if a.user else None
#             ),
#         }
#         for a in result.scalars().all()
#     ]




# from datetime import date, datetime
# from decimal import Decimal

# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.payroll import (
#     Allowance, Deduction, PayrollActivity, PayrollBatch, PayrollBatchMember,
#     PayrollForm, PayrollRun, PayrollSettings, PaySlipSetting, Payslip, Settlement,
# )
# from app.models.user import User, UserRole
# from app.schemas.payroll import (
#     AllowanceCreate, AllowanceRead, AllowanceUpdate,
#     BatchCreate, BatchRead, BatchUpdate,
#     DeductionCreate, DeductionRead, DeductionUpdate,
#     PayrollFormCreate, PayrollFormRead,
#     PayrollRunCreate, PayrollRunRead, PayslipRead,
#     PayrollSettingsRead, PayrollSettingsUpdate,
#     PaySlipSettingRead, PaySlipSettingUpdate,
#     SettlementCreate, SettlementRead,
#     SalaryStructureRead,
# )
# from app.services.payroll_service import (
#     compute_payslip_for_member, compute_run_totals,
# )

# router = APIRouter(prefix="/payroll", tags=["payroll"])
# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# def _log(session, user, action, description, entity_type=None, entity_id=None):
#     session.add(PayrollActivity(
#         user_id=getattr(user, "id", None), action=action,
#         description=description, entity_type=entity_type, entity_id=entity_id,
#     ))


# # ---------- Batches ----------
# @router.get("/batches", response_model=list[BatchRead])
# async def list_batches(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollBatch).order_by(PayrollBatch.name))
#     out = []
#     for b in result.scalars().all():
#         out.append({
#             "id": b.id, "name": b.name, "description": b.description,
#             "status": b.status, "created_by_id": b.created_by_id,
#             "last_payroll_run_at": b.last_payroll_run_at,
#             "created_at": b.created_at,
#             "member_count": len(b.members or []),
#             "members": [
#                 {
#                     "id": m.id, "user_id": m.user_id,
#                     "name": m.user.name if m.user else None,
#                     "email": m.user.email if m.user else None,
#                     "monthly_basic": float(m.monthly_basic or 0),
#                     "monthly_hra": float(m.monthly_hra or 0),
#                     "monthly_allowances": float(m.monthly_allowances or 0),
#                     "joined_on": m.joined_on,
#                 } for m in (b.members or [])
#             ],
#         })
#     return out


# @router.get("/batches/{batch_id}", response_model=BatchRead)
# async def get_batch(batch_id: int, session: DbSession, _: CurrentUser):
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     return {
#         "id": b.id, "name": b.name, "description": b.description, "status": b.status,
#         "created_by_id": b.created_by_id, "last_payroll_run_at": b.last_payroll_run_at,
#         "created_at": b.created_at, "member_count": len(b.members or []),
#         "members": [
#             {
#                 "id": m.id, "user_id": m.user_id,
#                 "name": m.user.name if m.user else None,
#                 "email": m.user.email if m.user else None,
#                 "monthly_basic": float(m.monthly_basic or 0),
#                 "monthly_hra": float(m.monthly_hra or 0),
#                 "monthly_allowances": float(m.monthly_allowances or 0),
#                 "joined_on": m.joined_on,
#             } for m in (b.members or [])
#         ],
#     }


# @router.post("/batches", response_model=BatchRead, status_code=status.HTTP_201_CREATED)
# async def create_batch(payload: BatchCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create batches")
#     existing = await session.execute(select(PayrollBatch).where(PayrollBatch.name == payload.name))
#     if existing.scalar_one_or_none():
#         raise ConflictError("Batch name already exists")

#     batch = PayrollBatch(
#         name=payload.name.strip(), description=payload.description,
#         status=payload.status or "Active", created_by_id=current_user.id,
#     )
#     session.add(batch)
#     await session.flush()

#     for m in payload.members:
#         session.add(PayrollBatchMember(
#             batch_id=batch.id, user_id=m.user_id,
#             monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#             monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#         ))

#     _log(session, current_user, "batch.create", f"Created batch {batch.name}", "PayrollBatch", batch.id)
#     await session.commit()
#     await session.refresh(batch)
#     return await get_batch(batch.id, session, current_user)


# @router.put("/batches/{batch_id}", response_model=BatchRead)
# async def update_batch(batch_id: int, payload: BatchUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     data = payload.model_dump(exclude_unset=True, by_alias=False)
#     for f in ("name", "description", "status"):
#         if f in data:
#             setattr(b, f, data[f])
#     if payload.members is not None:
#         for m in list(b.members or []):
#             await session.delete(m)
#         await session.flush()
#         for m in payload.members:
#             session.add(PayrollBatchMember(
#                 batch_id=b.id, user_id=m.user_id,
#                 monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#                 monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#             ))
#     _log(session, current_user, "batch.update", f"Updated batch {b.name}", "PayrollBatch", b.id)
#     await session.commit()
#     await session.refresh(b)
#     return await get_batch(b.id, session, current_user)


# @router.delete("/batches/{batch_id}")
# async def delete_batch(batch_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     await session.delete(b)
#     await session.commit()
#     return {"success": True}


# # ---------- Allowances ----------
# @router.get("/allowances", response_model=list[AllowanceRead])
# async def list_allowances(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Allowance).order_by(Allowance.display_name))
#     return list(result.scalars().all())


# @router.post("/allowances", response_model=AllowanceRead, status_code=status.HTTP_201_CREATED)
# async def create_allowance(payload: AllowanceCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = Allowance(**payload.model_dump())
#     session.add(a)
#     _log(session, current_user, "allowance.create", f"Added allowance {a.display_name}", "Allowance", None)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.put("/allowances/{allowance_id}", response_model=AllowanceRead)
# async def update_allowance(allowance_id: int, payload: AllowanceUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a:
#         raise NotFoundError("Allowance not found")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(a, k, v)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.delete("/allowances/{allowance_id}")
# async def delete_allowance(allowance_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a:
#         raise NotFoundError("Allowance not found")
#     await session.delete(a)
#     await session.commit()
#     return {"success": True}


# # ---------- Deductions ----------
# @router.get("/deductions", response_model=list[DeductionRead])
# async def list_deductions(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Deduction).order_by(Deduction.display_name))
#     return list(result.scalars().all())


# @router.post("/deductions", response_model=DeductionRead, status_code=status.HTTP_201_CREATED)
# async def create_deduction(payload: DeductionCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = Deduction(**payload.model_dump())
#     session.add(d)
#     _log(session, current_user, "deduction.create", f"Added deduction {d.display_name}", "Deduction", None)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.put("/deductions/{deduction_id}", response_model=DeductionRead)
# async def update_deduction(deduction_id: int, payload: DeductionUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d:
#         raise NotFoundError("Deduction not found")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(d, k, v)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.delete("/deductions/{deduction_id}")
# async def delete_deduction(deduction_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d:
#         raise NotFoundError("Deduction not found")
#     await session.delete(d)
#     await session.commit()
#     return {"success": True}


# # ---------- Settings ----------
# async def _get_or_create_settings(session) -> PayrollSettings:
#     result = await session.execute(select(PayrollSettings).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PayrollSettings()
#         session.add(s)
#         await session.commit()
#         await session.refresh(s)
#     return s


# @router.get("/settings", response_model=PayrollSettingsRead)
# async def get_settings(session: DbSession, _: CurrentUser):
#     return await _get_or_create_settings(session)


# @router.put("/settings", response_model=PayrollSettingsRead)
# async def update_settings(payload: PayrollSettingsUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payroll settings")
#     s = await _get_or_create_settings(session)
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     _log(session, current_user, "settings.update", "Updated payroll settings", "PayrollSettings", s.id)
#     await session.commit()
#     await session.refresh(s)
#     return s


# @router.get("/payslip-settings", response_model=PaySlipSettingRead)
# async def get_payslip_settings(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PaySlipSetting).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting()
#         session.add(s)
#         await session.commit()
#         await session.refresh(s)
#     return s


# @router.put("/payslip-settings", response_model=PaySlipSettingRead)
# async def update_payslip_settings(payload: PaySlipSettingUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payslip settings")
#     result = await session.execute(select(PaySlipSetting).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting()
#         session.add(s)
#         await session.flush()
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Runs ----------
# @router.get("/runs", response_model=list[PayrollRunRead])
# async def list_runs(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollRun).order_by(PayrollRun.started_at.desc()))
#     return list(result.scalars().all())


# @router.get("/runs/{run_id}", response_model=PayrollRunRead)
# async def get_run(run_id: int, session: DbSession, _: CurrentUser):
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     return r


# @router.post("/runs", response_model=PayrollRunRead, status_code=status.HTTP_201_CREATED)
# async def create_run(payload: PayrollRunCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can start payroll")

#     batch = await session.get(PayrollBatch, payload.batch_id)
#     if not batch:
#         raise NotFoundError("Batch not found")

#     settings = await _get_or_create_settings(session)

#     run = PayrollRun(
#         batch_id=batch.id,
#         pay_period_start=payload.pay_period_start,
#         pay_period_end=payload.pay_period_end,
#         payroll_type=payload.payroll_type or "Monthly",
#         status="Processing",
#         started_by_id=current_user.id,
#         notes=payload.notes,
#     )
#     session.add(run)
#     await session.flush()

#     for member in batch.members or []:
#         session.add(compute_payslip_for_member(member, run, settings))

#     await session.flush()
#     await session.refresh(run, ["payslips"])
#     compute_run_totals(run)
#     batch.last_payroll_run_at = datetime.utcnow()

#     _log(session, current_user, "run.create", f"Started payroll for {batch.name}", "PayrollRun", run.id)
#     await session.commit()
#     await session.refresh(run)
#     return run


# @router.post("/runs/{run_id}/complete", response_model=PayrollRunRead)
# async def complete_run(run_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can complete payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     r.status = "Completed"
#     r.completed_at = datetime.utcnow()
#     _log(session, current_user, "run.complete", f"Completed payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.post("/runs/{run_id}/void", response_model=PayrollRunRead)
# async def void_run(run_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can void payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     r.status = "Voided"
#     _log(session, current_user, "run.void", f"Voided payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.get("/runs/{run_id}/payslips", response_model=list[PayslipRead])
# async def list_run_payslips(run_id: int, session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Payslip).where(Payslip.payroll_run_id == run_id))
#     return list(result.scalars().all())


# # ---------- Payslips ----------
# @router.get("/payslips", response_model=list[PayslipRead])
# async def list_payslips(
#     session: DbSession, current_user: CurrentUser,
#     user_id: int | None = None, year: int | None = None,
# ):
#     stmt = select(Payslip).order_by(Payslip.created_at.desc())
#     if not _is_hr(current_user):
#         stmt = stmt.where(Payslip.user_id == current_user.id)
#     elif user_id:
#         stmt = stmt.where(Payslip.user_id == user_id)
#     if year:
#         stmt = stmt.where(
#             Payslip.created_at >= date(year, 1, 1),
#             Payslip.created_at < date(year + 1, 1, 1),
#         )
#     result = await session.execute(stmt)
#     return list(result.scalars().all())


# # ---------- Forms ----------
# @router.get("/forms", response_model=list[PayrollFormRead])
# async def list_forms(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollForm).order_by(PayrollForm.created_on.desc()))
#     return list(result.scalars().all())


# @router.post("/forms", response_model=PayrollFormRead, status_code=status.HTTP_201_CREATED)
# async def create_form(payload: PayrollFormCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can generate forms")
#     f = PayrollForm(
#         form_type=payload.form_type, financial_year=payload.financial_year,
#         created_by_id=current_user.id, created_for_id=payload.created_for_id,
#     )
#     session.add(f)
#     _log(session, current_user, "form.create", f"Generated {f.form_type}", "PayrollForm", None)
#     await session.commit()
#     await session.refresh(f)
#     return f


# # ---------- Settlements ----------
# @router.get("/settlements", response_model=list[SettlementRead])
# async def list_settlements(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Settlement).order_by(Settlement.run_date.desc()))
#     return list(result.scalars().all())


# @router.post("/settlements", response_model=SettlementRead, status_code=status.HTTP_201_CREATED)
# async def create_settlement(payload: SettlementCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create settlements")
#     s = Settlement(**payload.model_dump())
#     session.add(s)
#     _log(session, current_user, "settlement.create", f"Added settlement for user {s.user_id}", "Settlement", None)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Dashboard ----------
# @router.get("/dashboard")
# async def get_dashboard(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Payslip).order_by(Payslip.created_at.desc()).limit(500))
#     slips = list(result.scalars().all())

#     total_gross = sum((s.gross for s in slips), start=0)
#     total_net = sum((s.net_amount for s in slips), start=0)
#     total_tds = sum((s.income_tax + s.surcharge + s.cess for s in slips), start=0)
#     total_pt = sum((s.professional_tax for s in slips), start=0)
#     total_epf = sum((s.pf_employee for s in slips), start=0)
#     total_er_pf = sum((s.pf_employer for s in slips), start=0)
#     total_esi_emp = sum((s.esi_employee for s in slips), start=0)
#     total_esi_er = sum((s.esi_employer for s in slips), start=0)

#     return {
#         "payDetails": {
#             "gross": float(total_gross), "netPay": float(total_net),
#             "tds": float(total_tds), "pt": float(total_pt),
#         },
#         "pfEsi": {
#             "epf": float(total_epf), "eesi": float(total_esi_emp),
#             "erPf": float(total_er_pf), "erEsi": float(total_esi_er),
#         },
#         "employeeDeduction": {
#             "pf": float(total_epf), "pt": float(total_pt), "esi": float(total_esi_emp),
#         },
#         "employerDeduction": {
#             "pf": float(total_er_pf), "esi": float(total_esi_er),
#         },
#     }


# # ---------- Activities ----------
# @router.get("/activities")
# async def list_activities(session: DbSession, _: CurrentUser, limit: int = 50):
#     result = await session.execute(
#         select(PayrollActivity)
#         .order_by(PayrollActivity.created_at.desc())
#         .limit(max(1, min(limit, 200)))
#     )
#     return [
#         {
#             "id": a.id, "action": a.action, "description": a.description,
#             "entityType": a.entity_type, "entityId": a.entity_id,
#             "createdAt": a.created_at,
#             "user": (
#                 {
#                     "id": a.user.id, "name": a.user.name,
#                     "email": a.user.email, "profileImage": a.user.profile_image,
#                 } if a.user else None
#             ),
#         }
#         for a in result.scalars().all()
#     ]


# # ---------- Salary Structure ----------
# @router.get("/salary-structure", response_model=SalaryStructureRead)
# async def get_salary_structure(
#     session: DbSession,
#     current_user: CurrentUser,
#     user_id: int | None = None,
# ):
#     """
#     Returns the current salary structure of an employee.

#     - Non-HR users: always see their own structure (user_id is ignored).
#     - HR users: can pass `?user_id=<id>` to view any employee's structure;
#       without it, they get their own.
#     """
#     if user_id is not None and not _is_hr(current_user) and user_id != current_user.id:
#         raise ForbiddenError("You can only view your own salary structure")

#     target_id = user_id or current_user.id

#     user = await session.get(User, target_id)
#     if not user:
#         raise NotFoundError("Employee not found")

#     basic = Decimal(0)
#     hra = Decimal(0)
#     allowances = Decimal(0)
#     effective_date = None

#     member_res = await session.execute(
#         select(PayrollBatchMember)
#         .where(
#             PayrollBatchMember.user_id == target_id,
#             PayrollBatchMember.is_active == True,   # noqa: E712
#         )
#         .order_by(PayrollBatchMember.created_at.desc())
#         .limit(1)
#     )
#     member = member_res.scalar_one_or_none()

#     if member:
#         basic = Decimal(member.monthly_basic or 0)
#         hra = Decimal(member.monthly_hra or 0)
#         allowances = Decimal(member.monthly_allowances or 0)
#         effective_date = (
#             member.joined_on
#             or (member.created_at.date() if member.created_at else None)
#         )
#     else:
#         slip_res = await session.execute(
#             select(Payslip)
#             .where(Payslip.user_id == target_id)
#             .order_by(Payslip.created_at.desc())
#             .limit(1)
#         )
#         slip = slip_res.scalar_one_or_none()
#         if slip:
#             basic = Decimal(slip.basic or 0)
#             hra = Decimal(slip.hra or 0)
#             allowances = Decimal(slip.allowances or 0)
#             effective_date = slip.created_at.date() if slip.created_at else None

#     total_monthly = basic + hra + allowances
#     total_yearly = total_monthly * 12

#     components: list[dict] = []
#     if basic > 0:
#         components.append({
#             "component": "Basic Salary",
#             "monthly": float(basic),
#             "yearly": float(basic * 12),
#         })
#     if hra > 0:
#         components.append({
#             "component": "House Rent Allowance (H.R.A)",
#             "monthly": float(hra),
#             "yearly": float(hra * 12),
#         })
#     if allowances > 0:
#         components.append({
#             "component": "Other Allowances",
#             "monthly": float(allowances),
#             "yearly": float(allowances * 12),
#         })

#     return {
#         "employeeId": user.employee_id,
#         "employeeName": user.name,
#         "designation": user.designation,
#         "effectiveDate": effective_date.isoformat() if effective_date else None,
#         "components": components,
#         "totals": {
#             "monthly": float(total_monthly),
#             "yearly": float(total_yearly),
#         },
#     }






# # app/api/v1/endpoints/payroll.py
# from datetime import date, datetime
# from decimal import Decimal

# from fastapi import APIRouter, status, Depends  # ✅ Added Depends
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession, require_service  # ✅ Added require_service
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.payroll import (
#     Allowance, Deduction, PayrollActivity, PayrollBatch, PayrollBatchMember,
#     PayrollForm, PayrollRun, PayrollSettings, PaySlipSetting, Payslip, Settlement,
# )
# from app.models.user import User, UserRole
# from app.schemas.payroll import (
#     AllowanceCreate, AllowanceRead, AllowanceUpdate,
#     BatchCreate, BatchRead, BatchUpdate,
#     DeductionCreate, DeductionRead, DeductionUpdate,
#     PayrollFormCreate, PayrollFormRead,
#     PayrollRunCreate, PayrollRunRead, PayslipRead,
#     PayrollSettingsRead, PayrollSettingsUpdate,
#     PaySlipSettingRead, PaySlipSettingUpdate,
#     SettlementCreate, SettlementRead,
#     SalaryStructureRead,
# )
# from app.services.payroll_service import (
#     compute_payslip_for_member, compute_run_totals,
# )

# # ✅ FIXED: Added dependencies=[Depends(require_service("payroll"))]
# router = APIRouter(
#     prefix="/payroll",
#     tags=["payroll"],
#     dependencies=[Depends(require_service("payroll"))]
# )

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# def _log(session, user, action, description, entity_type=None, entity_id=None):
#     session.add(PayrollActivity(
#         user_id=getattr(user, "id", None), action=action,
#         description=description, entity_type=entity_type, entity_id=entity_id,
#     ))


# # ---------- Batches ----------
# @router.get("/batches", response_model=list[BatchRead])
# async def list_batches(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollBatch).order_by(PayrollBatch.name))
#     out = []
#     for b in result.scalars().all():
#         out.append({
#             "id": b.id, "name": b.name, "description": b.description,
#             "status": b.status, "created_by_id": b.created_by_id,
#             "last_payroll_run_at": b.last_payroll_run_at,
#             "created_at": b.created_at,
#             "member_count": len(b.members or []),
#             "members": [
#                 {
#                     "id": m.id, "user_id": m.user_id,
#                     "name": m.user.name if m.user else None,
#                     "email": m.user.email if m.user else None,
#                     "monthly_basic": float(m.monthly_basic or 0),
#                     "monthly_hra": float(m.monthly_hra or 0),
#                     "monthly_allowances": float(m.monthly_allowances or 0),
#                     "joined_on": m.joined_on,
#                 } for m in (b.members or [])
#             ],
#         })
#     return out


# @router.get("/batches/{batch_id}", response_model=BatchRead)
# async def get_batch(batch_id: int, session: DbSession, _: CurrentUser):
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     return {
#         "id": b.id, "name": b.name, "description": b.description, "status": b.status,
#         "created_by_id": b.created_by_id, "last_payroll_run_at": b.last_payroll_run_at,
#         "created_at": b.created_at, "member_count": len(b.members or []),
#         "members": [
#             {
#                 "id": m.id, "user_id": m.user_id,
#                 "name": m.user.name if m.user else None,
#                 "email": m.user.email if m.user else None,
#                 "monthly_basic": float(m.monthly_basic or 0),
#                 "monthly_hra": float(m.monthly_hra or 0),
#                 "monthly_allowances": float(m.monthly_allowances or 0),
#                 "joined_on": m.joined_on,
#             } for m in (b.members or [])
#         ],
#     }


# @router.post("/batches", response_model=BatchRead, status_code=status.HTTP_201_CREATED)
# async def create_batch(payload: BatchCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create batches")
#     existing = await session.execute(select(PayrollBatch).where(PayrollBatch.name == payload.name))
#     if existing.scalar_one_or_none():
#         raise ConflictError("Batch name already exists")

#     batch = PayrollBatch(
#         name=payload.name.strip(), description=payload.description,
#         status=payload.status or "Active", created_by_id=current_user.id,
#     )
#     session.add(batch)
#     await session.flush()

#     for m in payload.members:
#         session.add(PayrollBatchMember(
#             batch_id=batch.id, user_id=m.user_id,
#             monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#             monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#         ))

#     _log(session, current_user, "batch.create", f"Created batch {batch.name}", "PayrollBatch", batch.id)
#     await session.commit()
#     await session.refresh(batch)
#     return await get_batch(batch.id, session, current_user)


# @router.put("/batches/{batch_id}", response_model=BatchRead)
# async def update_batch(batch_id: int, payload: BatchUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     data = payload.model_dump(exclude_unset=True, by_alias=False)
#     for f in ("name", "description", "status"):
#         if f in data:
#             setattr(b, f, data[f])
#     if payload.members is not None:
#         for m in list(b.members or []):
#             await session.delete(m)
#         await session.flush()
#         for m in payload.members:
#             session.add(PayrollBatchMember(
#                 batch_id=b.id, user_id=m.user_id,
#                 monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#                 monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#             ))
#     _log(session, current_user, "batch.update", f"Updated batch {b.name}", "PayrollBatch", b.id)
#     await session.commit()
#     await session.refresh(b)
#     return await get_batch(b.id, session, current_user)


# @router.delete("/batches/{batch_id}")
# async def delete_batch(batch_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b:
#         raise NotFoundError("Batch not found")
#     await session.delete(b)
#     await session.commit()
#     return {"success": True}


# # ---------- Allowances ----------
# @router.get("/allowances", response_model=list[AllowanceRead])
# async def list_allowances(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Allowance).order_by(Allowance.display_name))
#     return list(result.scalars().all())


# @router.post("/allowances", response_model=AllowanceRead, status_code=status.HTTP_201_CREATED)
# async def create_allowance(payload: AllowanceCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = Allowance(**payload.model_dump())
#     session.add(a)
#     _log(session, current_user, "allowance.create", f"Added allowance {a.display_name}", "Allowance", None)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.put("/allowances/{allowance_id}", response_model=AllowanceRead)
# async def update_allowance(allowance_id: int, payload: AllowanceUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a:
#         raise NotFoundError("Allowance not found")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(a, k, v)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.delete("/allowances/{allowance_id}")
# async def delete_allowance(allowance_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a:
#         raise NotFoundError("Allowance not found")
#     await session.delete(a)
#     await session.commit()
#     return {"success": True}


# # ---------- Deductions ----------
# @router.get("/deductions", response_model=list[DeductionRead])
# async def list_deductions(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Deduction).order_by(Deduction.display_name))
#     return list(result.scalars().all())


# @router.post("/deductions", response_model=DeductionRead, status_code=status.HTTP_201_CREATED)
# async def create_deduction(payload: DeductionCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = Deduction(**payload.model_dump())
#     session.add(d)
#     _log(session, current_user, "deduction.create", f"Added deduction {d.display_name}", "Deduction", None)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.put("/deductions/{deduction_id}", response_model=DeductionRead)
# async def update_deduction(deduction_id: int, payload: DeductionUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d:
#         raise NotFoundError("Deduction not found")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(d, k, v)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.delete("/deductions/{deduction_id}")
# async def delete_deduction(deduction_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d:
#         raise NotFoundError("Deduction not found")
#     await session.delete(d)
#     await session.commit()
#     return {"success": True}


# # ---------- Settings ----------
# async def _get_or_create_settings(session) -> PayrollSettings:
#     result = await session.execute(select(PayrollSettings).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PayrollSettings()
#         session.add(s)
#         await session.commit()
#         await session.refresh(s)
#     return s


# @router.get("/settings", response_model=PayrollSettingsRead)
# async def get_settings(session: DbSession, _: CurrentUser):
#     return await _get_or_create_settings(session)


# @router.put("/settings", response_model=PayrollSettingsRead)
# async def update_settings(payload: PayrollSettingsUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payroll settings")
#     s = await _get_or_create_settings(session)
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     _log(session, current_user, "settings.update", "Updated payroll settings", "PayrollSettings", s.id)
#     await session.commit()
#     await session.refresh(s)
#     return s


# @router.get("/payslip-settings", response_model=PaySlipSettingRead)
# async def get_payslip_settings(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PaySlipSetting).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting()
#         session.add(s)
#         await session.commit()
#         await session.refresh(s)
#     return s


# @router.put("/payslip-settings", response_model=PaySlipSettingRead)
# async def update_payslip_settings(payload: PaySlipSettingUpdate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payslip settings")
#     result = await session.execute(select(PaySlipSetting).limit(1))
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting()
#         session.add(s)
#         await session.flush()
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Runs ----------
# @router.get("/runs", response_model=list[PayrollRunRead])
# async def list_runs(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollRun).order_by(PayrollRun.started_at.desc()))
#     return list(result.scalars().all())


# @router.get("/runs/{run_id}", response_model=PayrollRunRead)
# async def get_run(run_id: int, session: DbSession, _: CurrentUser):
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     return r


# @router.post("/runs", response_model=PayrollRunRead, status_code=status.HTTP_201_CREATED)
# async def create_run(payload: PayrollRunCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can start payroll")

#     batch = await session.get(PayrollBatch, payload.batch_id)
#     if not batch:
#         raise NotFoundError("Batch not found")

#     settings = await _get_or_create_settings(session)

#     run = PayrollRun(
#         batch_id=batch.id,
#         pay_period_start=payload.pay_period_start,
#         pay_period_end=payload.pay_period_end,
#         payroll_type=payload.payroll_type or "Monthly",
#         status="Processing",
#         started_by_id=current_user.id,
#         notes=payload.notes,
#     )
#     session.add(run)
#     await session.flush()

#     for member in batch.members or []:
#         session.add(compute_payslip_for_member(member, run, settings))

#     await session.flush()
#     await session.refresh(run, ["payslips"])
#     compute_run_totals(run)
#     batch.last_payroll_run_at = datetime.utcnow()

#     _log(session, current_user, "run.create", f"Started payroll for {batch.name}", "PayrollRun", run.id)
#     await session.commit()
#     await session.refresh(run)
#     return run


# @router.post("/runs/{run_id}/complete", response_model=PayrollRunRead)
# async def complete_run(run_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can complete payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     r.status = "Completed"
#     r.completed_at = datetime.utcnow()
#     _log(session, current_user, "run.complete", f"Completed payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.post("/runs/{run_id}/void", response_model=PayrollRunRead)
# async def void_run(run_id: int, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can void payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r:
#         raise NotFoundError("Payroll run not found")
#     r.status = "Voided"
#     _log(session, current_user, "run.void", f"Voided payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.get("/runs/{run_id}/payslips", response_model=list[PayslipRead])
# async def list_run_payslips(run_id: int, session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Payslip).where(Payslip.payroll_run_id == run_id))
#     return list(result.scalars().all())


# # ---------- Payslips ----------
# @router.get("/payslips", response_model=list[PayslipRead])
# async def list_payslips(
#     session: DbSession, current_user: CurrentUser,
#     user_id: int | None = None, year: int | None = None,
# ):
#     stmt = select(Payslip).order_by(Payslip.created_at.desc())
#     if not _is_hr(current_user):
#         stmt = stmt.where(Payslip.user_id == current_user.id)
#     elif user_id:
#         stmt = stmt.where(Payslip.user_id == user_id)
#     if year:
#         stmt = stmt.where(
#             Payslip.created_at >= date(year, 1, 1),
#             Payslip.created_at < date(year + 1, 1, 1),
#         )
#     result = await session.execute(stmt)
#     return list(result.scalars().all())


# # ---------- Forms ----------
# @router.get("/forms", response_model=list[PayrollFormRead])
# async def list_forms(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(PayrollForm).order_by(PayrollForm.created_on.desc()))
#     return list(result.scalars().all())


# @router.post("/forms", response_model=PayrollFormRead, status_code=status.HTTP_201_CREATED)
# async def create_form(payload: PayrollFormCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can generate forms")
#     f = PayrollForm(
#         form_type=payload.form_type, financial_year=payload.financial_year,
#         created_by_id=current_user.id, created_for_id=payload.created_for_id,
#     )
#     session.add(f)
#     _log(session, current_user, "form.create", f"Generated {f.form_type}", "PayrollForm", None)
#     await session.commit()
#     await session.refresh(f)
#     return f


# # ---------- Settlements ----------
# @router.get("/settlements", response_model=list[SettlementRead])
# async def list_settlements(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Settlement).order_by(Settlement.run_date.desc()))
#     return list(result.scalars().all())


# @router.post("/settlements", response_model=SettlementRead, status_code=status.HTTP_201_CREATED)
# async def create_settlement(payload: SettlementCreate, session: DbSession, current_user: CurrentUser):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create settlements")
#     s = Settlement(**payload.model_dump())
#     session.add(s)
#     _log(session, current_user, "settlement.create", f"Added settlement for user {s.user_id}", "Settlement", None)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Dashboard ----------
# @router.get("/dashboard")
# async def get_dashboard(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Payslip).order_by(Payslip.created_at.desc()).limit(500))
#     slips = list(result.scalars().all())

#     total_gross = sum((s.gross for s in slips), start=0)
#     total_net = sum((s.net_amount for s in slips), start=0)
#     total_tds = sum((s.income_tax + s.surcharge + s.cess for s in slips), start=0)
#     total_pt = sum((s.professional_tax for s in slips), start=0)
#     total_epf = sum((s.pf_employee for s in slips), start=0)
#     total_er_pf = sum((s.pf_employer for s in slips), start=0)
#     total_esi_emp = sum((s.esi_employee for s in slips), start=0)
#     total_esi_er = sum((s.esi_employer for s in slips), start=0)

#     return {
#         "payDetails": {
#             "gross": float(total_gross), "netPay": float(total_net),
#             "tds": float(total_tds), "pt": float(total_pt),
#         },
#         "pfEsi": {
#             "epf": float(total_epf), "eesi": float(total_esi_emp),
#             "erPf": float(total_er_pf), "erEsi": float(total_esi_er),
#         },
#         "employeeDeduction": {
#             "pf": float(total_epf), "pt": float(total_pt), "esi": float(total_esi_emp),
#         },
#         "employerDeduction": {
#             "pf": float(total_er_pf), "esi": float(total_esi_er),
#         },
#     }


# # ---------- Activities ----------
# @router.get("/activities")
# async def list_activities(session: DbSession, _: CurrentUser, limit: int = 50):
#     result = await session.execute(
#         select(PayrollActivity)
#         .order_by(PayrollActivity.created_at.desc())
#         .limit(max(1, min(limit, 200)))
#     )
#     return [
#         {
#             "id": a.id, "action": a.action, "description": a.description,
#             "entityType": a.entity_type, "entityId": a.entity_id,
#             "createdAt": a.created_at,
#             "user": (
#                 {
#                     "id": a.user.id, "name": a.user.name,
#                     "email": a.user.email, "profileImage": a.user.profile_image,
#                 } if a.user else None
#             ),
#         }
#         for a in result.scalars().all()
#     ]


# # ---------- Salary Structure ----------
# @router.get("/salary-structure", response_model=SalaryStructureRead)
# async def get_salary_structure(
#     session: DbSession,
#     current_user: CurrentUser,
#     user_id: int | None = None,
# ):
#     """
#     Returns the current salary structure of an employee.

#     - Non-HR users: always see their own structure (user_id is ignored).
#     - HR users: can pass `?user_id=<id>` to view any employee's structure;
#       without it, they get their own.
#     """
#     if user_id is not None and not _is_hr(current_user) and user_id != current_user.id:
#         raise ForbiddenError("You can only view your own salary structure")

#     target_id = user_id or current_user.id

#     user = await session.get(User, target_id)
#     if not user:
#         raise NotFoundError("Employee not found")

#     basic = Decimal(0)
#     hra = Decimal(0)
#     allowances = Decimal(0)
#     effective_date = None

#     member_res = await session.execute(
#         select(PayrollBatchMember)
#         .where(
#             PayrollBatchMember.user_id == target_id,
#             PayrollBatchMember.is_active == True,   # noqa: E712
#         )
#         .order_by(PayrollBatchMember.created_at.desc())
#         .limit(1)
#     )
#     member = member_res.scalar_one_or_none()

#     if member:
#         basic = Decimal(member.monthly_basic or 0)
#         hra = Decimal(member.monthly_hra or 0)
#         allowances = Decimal(member.monthly_allowances or 0)
#         effective_date = (
#             member.joined_on
#             or (member.created_at.date() if member.created_at else None)
#         )
#     else:
#         slip_res = await session.execute(
#             select(Payslip)
#             .where(Payslip.user_id == target_id)
#             .order_by(Payslip.created_at.desc())
#             .limit(1)
#         )
#         slip = slip_res.scalar_one_or_none()
#         if slip:
#             basic = Decimal(slip.basic or 0)
#             hra = Decimal(slip.hra or 0)
#             allowances = Decimal(slip.allowances or 0)
#             effective_date = slip.created_at.date() if slip.created_at else None

#     total_monthly = basic + hra + allowances
#     total_yearly = total_monthly * 12

#     components: list[dict] = []
#     if basic > 0:
#         components.append({
#             "component": "Basic Salary",
#             "monthly": float(basic),
#             "yearly": float(basic * 12),
#         })
#     if hra > 0:
#         components.append({
#             "component": "House Rent Allowance (H.R.A)",
#             "monthly": float(hra),
#             "yearly": float(hra * 12),
#         })
#     if allowances > 0:
#         components.append({
#             "component": "Other Allowances",
#             "monthly": float(allowances),
#             "yearly": float(allowances * 12),
#         })

#     return {
#         "employeeId": user.employee_id,
#         "employeeName": user.name,
#         "designation": user.designation,
#         "effectiveDate": effective_date.isoformat() if effective_date else None,
#         "components": components,
#         "totals": {
#             "monthly": float(total_monthly),
#             "yearly": float(total_yearly),
#         },
#     }





# # app/api/v1/endpoints/payroll.py
# from datetime import date, datetime
# from decimal import Decimal

# from fastapi import APIRouter, status, Depends
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession, CurrentCompany, require_service
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.payroll import (
#     Allowance, Deduction, PayrollActivity, PayrollBatch, PayrollBatchMember,
#     PayrollForm, PayrollRun, PayrollSettings, PaySlipSetting, Payslip, Settlement,
# )
# from app.models.user import User, UserRole
# from app.schemas.payroll import (
#     AllowanceCreate, AllowanceRead, AllowanceUpdate,
#     BatchCreate, BatchRead, BatchUpdate,
#     DeductionCreate, DeductionRead, DeductionUpdate,
#     PayrollFormCreate, PayrollFormRead,
#     PayrollRunCreate, PayrollRunRead, PayslipRead,
#     PayrollSettingsRead, PayrollSettingsUpdate,
#     PaySlipSettingRead, PaySlipSettingUpdate,
#     SettlementCreate, SettlementRead,
#     SalaryStructureRead,
# )
# from app.services.payroll_service import (
#     compute_lop_for_member, compute_payslip_for_member, compute_run_totals,
# )

# router = APIRouter(
#     prefix="/payroll",
#     tags=["payroll"],
#     dependencies=[Depends(require_service("payroll"))],
# )

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# def _log(session, user, company_id, action, description, entity_type=None, entity_id=None):
#     session.add(PayrollActivity(
#         user_id=getattr(user, "id", None),
#         company_id=company_id,
#         action=action, description=description,
#         entity_type=entity_type, entity_id=entity_id,
#     ))


# def _batch_to_dict(b: PayrollBatch) -> dict:
#     return {
#         "id": b.id, "name": b.name, "description": b.description,
#         "status": b.status, "created_by_id": b.created_by_id,
#         "last_payroll_run_at": b.last_payroll_run_at,
#         "created_at": b.created_at,
#         "member_count": len(b.members or []),
#         "members": [
#             {
#                 "id": m.id, "user_id": m.user_id,
#                 "name": m.user.name if m.user else None,
#                 "email": m.user.email if m.user else None,
#                 "monthly_basic": float(m.monthly_basic or 0),
#                 "monthly_hra": float(m.monthly_hra or 0),
#                 "monthly_allowances": float(m.monthly_allowances or 0),
#                 "joined_on": m.joined_on,
#             } for m in (b.members or [])
#         ],
#     }


# # ---------- Batches ----------
# @router.get("/batches", response_model=list[BatchRead])
# async def list_batches(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(PayrollBatch)
#         .where(PayrollBatch.company_id == company.id)
#         .order_by(PayrollBatch.name)
#     )
#     return [_batch_to_dict(b) for b in result.scalars().all()]


# @router.get("/batches/{batch_id}", response_model=BatchRead)
# async def get_batch(batch_id: int, session: DbSession, _: CurrentUser, company: CurrentCompany):
#     b = await session.get(PayrollBatch, batch_id)
#     if not b or b.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")
#     return _batch_to_dict(b)


# @router.post("/batches", response_model=BatchRead, status_code=status.HTTP_201_CREATED)
# async def create_batch(payload: BatchCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create batches")
#     existing = await session.execute(
#         select(PayrollBatch).where(
#             PayrollBatch.company_id == company.id,
#             PayrollBatch.name == payload.name,
#         )
#     )
#     if existing.scalar_one_or_none():
#         raise ConflictError("Batch name already exists in your company")

#     batch = PayrollBatch(
#         company_id=company.id,
#         name=payload.name.strip(), description=payload.description,
#         status=payload.status or "Active", created_by_id=current_user.id,
#     )
#     session.add(batch)
#     await session.flush()

#     for m in payload.members:
#         session.add(PayrollBatchMember(
#             company_id=company.id,
#             batch_id=batch.id, user_id=m.user_id,
#             monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#             monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#         ))

#     _log(session, current_user, company.id, "batch.create", f"Created batch {batch.name}", "PayrollBatch", batch.id)
#     await session.commit()
#     await session.refresh(batch)
#     return _batch_to_dict(batch)


# @router.put("/batches/{batch_id}", response_model=BatchRead)
# async def update_batch(batch_id: int, payload: BatchUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b or b.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")
#     data = payload.model_dump(exclude_unset=True, by_alias=False)
#     for f in ("name", "description", "status"):
#         if f in data:
#             setattr(b, f, data[f])
#     if payload.members is not None:
#         for m in list(b.members or []):
#             await session.delete(m)
#         await session.flush()
#         for m in payload.members:
#             session.add(PayrollBatchMember(
#                 company_id=company.id,
#                 batch_id=b.id, user_id=m.user_id,
#                 monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#                 monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#             ))
#     _log(session, current_user, company.id, "batch.update", f"Updated batch {b.name}", "PayrollBatch", b.id)
#     await session.commit()
#     await session.refresh(b)
#     return _batch_to_dict(b)


# @router.delete("/batches/{batch_id}")
# async def delete_batch(batch_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b or b.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")
#     name = b.name
#     await session.delete(b)
#     _log(session, current_user, company.id, "batch.delete", f"Deleted batch {name}", "PayrollBatch", batch_id)
#     await session.commit()
#     return {"success": True}


# # ---------- Allowances ----------
# @router.get("/allowances", response_model=list[AllowanceRead])
# async def list_allowances(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Allowance).where(Allowance.company_id == company.id).order_by(Allowance.display_name)
#     )
#     return list(result.scalars().all())


# @router.post("/allowances", response_model=AllowanceRead, status_code=status.HTTP_201_CREATED)
# async def create_allowance(payload: AllowanceCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = Allowance(**payload.model_dump(), company_id=company.id)
#     session.add(a)
#     _log(session, current_user, company.id, "allowance.create", f"Added allowance {a.display_name}", "Allowance", None)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.put("/allowances/{allowance_id}", response_model=AllowanceRead)
# async def update_allowance(allowance_id: int, payload: AllowanceUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a or a.company_id != company.id:
#         raise NotFoundError("Allowance not found in your company")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(a, k, v)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.delete("/allowances/{allowance_id}")
# async def delete_allowance(allowance_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a or a.company_id != company.id:
#         raise NotFoundError("Allowance not found in your company")
#     await session.delete(a)
#     await session.commit()
#     return {"success": True}


# # ---------- Deductions ----------
# @router.get("/deductions", response_model=list[DeductionRead])
# async def list_deductions(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Deduction).where(Deduction.company_id == company.id).order_by(Deduction.display_name)
#     )
#     return list(result.scalars().all())


# @router.post("/deductions", response_model=DeductionRead, status_code=status.HTTP_201_CREATED)
# async def create_deduction(payload: DeductionCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = Deduction(**payload.model_dump(), company_id=company.id)
#     session.add(d)
#     _log(session, current_user, company.id, "deduction.create", f"Added deduction {d.display_name}", "Deduction", None)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.put("/deductions/{deduction_id}", response_model=DeductionRead)
# async def update_deduction(deduction_id: int, payload: DeductionUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d or d.company_id != company.id:
#         raise NotFoundError("Deduction not found in your company")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(d, k, v)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.delete("/deductions/{deduction_id}")
# async def delete_deduction(deduction_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d or d.company_id != company.id:
#         raise NotFoundError("Deduction not found in your company")
#     await session.delete(d)
#     await session.commit()
#     return {"success": True}


# # ---------- Settings ----------
# async def _get_or_create_settings(session, company_id: int) -> PayrollSettings:
#     result = await session.execute(
#         select(PayrollSettings).where(PayrollSettings.company_id == company_id).limit(1)
#     )
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PayrollSettings(company_id=company_id)
#         session.add(s)
#         await session.flush()
#     return s


# @router.get("/settings", response_model=PayrollSettingsRead)
# async def get_settings(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     s = await _get_or_create_settings(session, company.id)
#     await session.commit()
#     await session.refresh(s)
#     return s


# @router.put("/settings", response_model=PayrollSettingsRead)
# async def update_settings(payload: PayrollSettingsUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payroll settings")
#     s = await _get_or_create_settings(session, company.id)
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     _log(session, current_user, company.id, "settings.update", "Updated payroll settings", "PayrollSettings", s.id)
#     await session.commit()
#     await session.refresh(s)
#     return s


# @router.get("/payslip-settings", response_model=PaySlipSettingRead)
# async def get_payslip_settings(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(PaySlipSetting).where(PaySlipSetting.company_id == company.id).limit(1)
#     )
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting(company_id=company.id)
#         session.add(s)
#         await session.commit()
#         await session.refresh(s)
#     return s


# @router.put("/payslip-settings", response_model=PaySlipSettingRead)
# async def update_payslip_settings(payload: PaySlipSettingUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payslip settings")
#     result = await session.execute(
#         select(PaySlipSetting).where(PaySlipSetting.company_id == company.id).limit(1)
#     )
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting(company_id=company.id)
#         session.add(s)
#         await session.flush()
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Runs ----------
# @router.get("/runs", response_model=list[PayrollRunRead])
# async def list_runs(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(PayrollRun)
#         .where(PayrollRun.company_id == company.id)
#         .order_by(PayrollRun.started_at.desc())
#     )
#     return list(result.scalars().all())


# @router.get("/runs/{run_id}", response_model=PayrollRunRead)
# async def get_run(run_id: int, session: DbSession, _: CurrentUser, company: CurrentCompany):
#     r = await session.get(PayrollRun, run_id)
#     if not r or r.company_id != company.id:
#         raise NotFoundError("Payroll run not found in your company")
#     return r


# @router.post("/runs", response_model=PayrollRunRead, status_code=status.HTTP_201_CREATED)
# async def create_run(payload: PayrollRunCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can start payroll")

#     batch = await session.get(PayrollBatch, payload.batch_id)
#     if not batch or batch.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")

#     if payload.pay_period_end < payload.pay_period_start:
#         raise ConflictError("pay_period_end cannot be before pay_period_start")

#     settings = await _get_or_create_settings(session, company.id)

#     run = PayrollRun(
#         company_id=company.id,
#         batch_id=batch.id,
#         pay_period_start=payload.pay_period_start,
#         pay_period_end=payload.pay_period_end,
#         payroll_type=payload.payroll_type or "Monthly",
#         status="Processing",
#         started_by_id=current_user.id,
#         notes=payload.notes,
#     )
#     session.add(run)
#     await session.flush()

#     for member in batch.members or []:
#         if not member.is_active:
#             continue
#         lop_days, lop_amount = await compute_lop_for_member(session, member, run)
#         session.add(compute_payslip_for_member(
#             member, run, settings,
#             lop_days=lop_days, lop_amount=lop_amount,
#         ))

#     await session.flush()
#     await session.refresh(run, ["payslips"])
#     compute_run_totals(run)
#     batch.last_payroll_run_at = datetime.utcnow()

#     _log(session, current_user, company.id, "run.create", f"Started payroll for {batch.name}", "PayrollRun", run.id)
#     await session.commit()
#     await session.refresh(run)
#     return run


# @router.post("/runs/{run_id}/complete", response_model=PayrollRunRead)
# async def complete_run(run_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can complete payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r or r.company_id != company.id:
#         raise NotFoundError("Payroll run not found in your company")
#     if r.status not in ("Processing", "Draft"):
#         raise ConflictError(f"Cannot complete a {r.status} run")
#     r.status = "Completed"
#     r.completed_at = datetime.utcnow()
#     await session.refresh(r, ["payslips"])
#     compute_run_totals(r)
#     _log(session, current_user, company.id, "run.complete", f"Completed payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.post("/runs/{run_id}/void", response_model=PayrollRunRead)
# async def void_run(run_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can void payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r or r.company_id != company.id:
#         raise NotFoundError("Payroll run not found in your company")
#     if r.status == "Completed":
#         raise ConflictError("Cannot void a completed run — create a reversal instead")
#     r.status = "Voided"
#     _log(session, current_user, company.id, "run.void", f"Voided payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.get("/runs/{run_id}/payslips", response_model=list[PayslipRead])
# async def list_run_payslips(run_id: int, session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Payslip).where(
#             Payslip.payroll_run_id == run_id,
#             Payslip.company_id == company.id,
#         )
#     )
#     return list(result.scalars().all())


# # ---------- Payslips ----------
# @router.get("/payslips", response_model=list[PayslipRead])
# async def list_payslips(
#     session: DbSession, current_user: CurrentUser, company: CurrentCompany,
#     user_id: int | None = None, year: int | None = None,
# ):
#     stmt = (
#         select(Payslip)
#         .where(Payslip.company_id == company.id)
#         .order_by(Payslip.created_at.desc())
#     )
#     if not _is_hr(current_user):
#         stmt = stmt.where(Payslip.user_id == current_user.id)
#     elif user_id:
#         stmt = stmt.where(Payslip.user_id == user_id)
#     if year:
#         stmt = stmt.where(
#             Payslip.created_at >= date(year, 1, 1),
#             Payslip.created_at < date(year + 1, 1, 1),
#         )
#     result = await session.execute(stmt)
#     return list(result.scalars().all())


# # ---------- Forms ----------
# @router.get("/forms", response_model=list[PayrollFormRead])
# async def list_forms(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(PayrollForm)
#         .where(PayrollForm.company_id == company.id)
#         .order_by(PayrollForm.created_on.desc())
#     )
#     return list(result.scalars().all())


# @router.post("/forms", response_model=PayrollFormRead, status_code=status.HTTP_201_CREATED)
# async def create_form(payload: PayrollFormCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can generate forms")
#     f = PayrollForm(
#         company_id=company.id,
#         form_type=payload.form_type, financial_year=payload.financial_year,
#         created_by_id=current_user.id, created_for_id=payload.created_for_id,
#     )
#     session.add(f)
#     _log(session, current_user, company.id, "form.create", f"Generated {f.form_type}", "PayrollForm", None)
#     await session.commit()
#     await session.refresh(f)
#     return f


# # ---------- Settlements ----------
# @router.get("/settlements", response_model=list[SettlementRead])
# async def list_settlements(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Settlement)
#         .where(Settlement.company_id == company.id)
#         .order_by(Settlement.run_date.desc())
#     )
#     return list(result.scalars().all())


# @router.post("/settlements", response_model=SettlementRead, status_code=status.HTTP_201_CREATED)
# async def create_settlement(payload: SettlementCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create settlements")
#     s = Settlement(**payload.model_dump(), company_id=company.id)
#     session.add(s)
#     _log(session, current_user, company.id, "settlement.create", f"Added settlement for user {s.user_id}", "Settlement", None)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Dashboard ----------
# @router.get("/dashboard")
# async def get_dashboard(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Payslip)
#         .where(Payslip.company_id == company.id)
#         .order_by(Payslip.created_at.desc())
#         .limit(500)
#     )
#     slips = list(result.scalars().all())
#     total_gross = sum((s.gross for s in slips), start=Decimal("0"))
#     total_net = sum((s.net_amount for s in slips), start=Decimal("0"))
#     total_tds = sum((s.income_tax + s.surcharge + s.cess for s in slips), start=Decimal("0"))
#     total_pt = sum((s.professional_tax for s in slips), start=Decimal("0"))
#     total_epf = sum((s.pf_employee for s in slips), start=Decimal("0"))
#     total_er_pf = sum((s.pf_employer for s in slips), start=Decimal("0"))
#     total_esi_emp = sum((s.esi_employee for s in slips), start=Decimal("0"))
#     total_esi_er = sum((s.esi_employer for s in slips), start=Decimal("0"))
#     return {
#         "payDetails": {"gross": float(total_gross), "netPay": float(total_net),
#                        "tds": float(total_tds), "pt": float(total_pt)},
#         "pfEsi": {"epf": float(total_epf), "eesi": float(total_esi_emp),
#                   "erPf": float(total_er_pf), "erEsi": float(total_esi_er)},
#         "employeeDeduction": {"pf": float(total_epf), "pt": float(total_pt), "esi": float(total_esi_emp)},
#         "employerDeduction": {"pf": float(total_er_pf), "esi": float(total_esi_er)},
#     }


# # ---------- Activities ----------
# @router.get("/activities")
# async def list_activities(session: DbSession, _: CurrentUser, company: CurrentCompany, limit: int = 50):
#     result = await session.execute(
#         select(PayrollActivity)
#         .where(PayrollActivity.company_id == company.id)
#         .order_by(PayrollActivity.created_at.desc())
#         .limit(max(1, min(limit, 200)))
#     )
#     return [
#         {
#             "id": a.id, "action": a.action, "description": a.description,
#             "entityType": a.entity_type, "entityId": a.entity_id,
#             "createdAt": a.created_at,
#             "user": (
#                 {"id": a.user.id, "name": a.user.name, "email": a.user.email,
#                  "profileImage": a.user.profile_image}
#                 if a.user else None
#             ),
#         }
#         for a in result.scalars().all()
#     ]


# # ---------- Salary Structure ----------
# @router.get("/salary-structure", response_model=SalaryStructureRead)
# async def get_salary_structure(session: DbSession, current_user: CurrentUser, company: CurrentCompany,
#                                user_id: int | None = None):
#     if user_id is not None and not _is_hr(current_user) and user_id != current_user.id:
#         raise ForbiddenError("You can only view your own salary structure")
#     if user_id is not None and _is_hr(current_user):
#         target = await session.get(User, user_id)
#         if not target or target.company_id != company.id:
#             raise NotFoundError("Employee not found in your company")

#     target_id = user_id or current_user.id
#     user = await session.get(User, target_id)
#     if not user:
#         raise NotFoundError("Employee not found")

#     basic = hra = allowances = Decimal(0)
#     effective_date = None

#     member_res = await session.execute(
#         select(PayrollBatchMember)
#         .where(
#             PayrollBatchMember.user_id == target_id,
#             PayrollBatchMember.company_id == company.id,
#             PayrollBatchMember.is_active == True,  # noqa: E712
#         )
#         .order_by(PayrollBatchMember.created_at.desc())
#         .limit(1)
#     )
#     member = member_res.scalar_one_or_none()
#     if member:
#         basic = Decimal(member.monthly_basic or 0)
#         hra = Decimal(member.monthly_hra or 0)
#         allowances = Decimal(member.monthly_allowances or 0)
#         effective_date = member.joined_on or (member.created_at.date() if member.created_at else None)
#     else:
#         slip_res = await session.execute(
#             select(Payslip)
#             .where(Payslip.user_id == target_id, Payslip.company_id == company.id)
#             .order_by(Payslip.created_at.desc())
#             .limit(1)
#         )
#         slip = slip_res.scalar_one_or_none()
#         if slip:
#             basic = Decimal(slip.basic or 0)
#             hra = Decimal(slip.hra or 0)
#             allowances = Decimal(slip.allowances or 0)
#             effective_date = slip.created_at.date() if slip.created_at else None

#     total_monthly = basic + hra + allowances
#     components = []
#     if basic > 0:
#         components.append({"component": "Basic Salary", "monthly": float(basic), "yearly": float(basic * 12)})
#     if hra > 0:
#         components.append({"component": "House Rent Allowance (H.R.A)", "monthly": float(hra), "yearly": float(hra * 12)})
#     if allowances > 0:
#         components.append({"component": "Other Allowances", "monthly": float(allowances), "yearly": float(allowances * 12)})

#     return {
#         "employeeId": user.employee_id, "employeeName": user.name,
#         "designation": user.designation,
#         "effectiveDate": effective_date.isoformat() if effective_date else None,
#         "components": components,
#         "totals": {"monthly": float(total_monthly), "yearly": float(total_monthly * 12)},
#     }







# # app/api/v1/endpoints/payroll.py
# from datetime import date, datetime
# from decimal import Decimal

# from fastapi import APIRouter, status, Depends
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession, CurrentCompany, require_service
# from app.models.company_settings import CompanySetting  # adjust import path
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.payroll import (
#     Allowance, Deduction, PayrollActivity, PayrollBatch, PayrollBatchMember,
#     PayrollForm, PayrollRun, PayrollSettings, PaySlipSetting, Payslip, Settlement,
# )
# from app.models.user import User, UserRole
# from app.schemas.payroll import (
#     AllowanceCreate, AllowanceRead, AllowanceUpdate,
#     BatchCreate, BatchRead, BatchUpdate,
#     DeductionCreate, DeductionRead, DeductionUpdate,
#     PayrollFormCreate, PayrollFormRead,
#     PayrollRunCreate, PayrollRunRead, PayslipRead,
#     PayrollSettingsRead, PayrollSettingsUpdate,
#     PaySlipSettingRead, PaySlipSettingUpdate,
#     SettlementCreate, SettlementRead,
#     SalaryStructureRead,
# )
# from app.services.payroll_service import (
#     compute_lop_for_member, compute_payslip_for_member, compute_run_totals,
# )

# router = APIRouter(
#     prefix="/payroll",
#     tags=["payroll"],
#     dependencies=[Depends(require_service("payroll"))],
# )

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(u) -> bool:
#     return u.role in HR_ROLES


# def _log(session, user, company_id, action, description, entity_type=None, entity_id=None):
#     session.add(PayrollActivity(
#         user_id=getattr(user, "id", None),
#         company_id=company_id,
#         action=action, description=description,
#         entity_type=entity_type, entity_id=entity_id,
#     ))


# def _batch_to_dict(b: PayrollBatch) -> dict:
#     return {
#         "id": b.id, "name": b.name, "description": b.description,
#         "status": b.status, "created_by_id": b.created_by_id,
#         "last_payroll_run_at": b.last_payroll_run_at,
#         "created_at": b.created_at,
#         "member_count": len(b.members or []),
#         "members": [
#             {
#                 "id": m.id, "user_id": m.user_id,
#                 "name": m.user.name if m.user else None,
#                 "email": m.user.email if m.user else None,
#                 "monthly_basic": float(m.monthly_basic or 0),
#                 "monthly_hra": float(m.monthly_hra or 0),
#                 "monthly_allowances": float(m.monthly_allowances or 0),
#                 "joined_on": m.joined_on,
#             } for m in (b.members or [])
#         ],
#     }


# # ---------- Batches ----------
# @router.get("/batches", response_model=list[BatchRead])
# async def list_batches(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(PayrollBatch)
#         .where(PayrollBatch.company_id == company.id)
#         .order_by(PayrollBatch.name)
#     )
#     return [_batch_to_dict(b) for b in result.scalars().all()]


# @router.get("/batches/{batch_id}", response_model=BatchRead)
# async def get_batch(batch_id: int, session: DbSession, _: CurrentUser, company: CurrentCompany):
#     b = await session.get(PayrollBatch, batch_id)
#     if not b or b.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")
#     return _batch_to_dict(b)


# @router.post("/batches", response_model=BatchRead, status_code=status.HTTP_201_CREATED)
# async def create_batch(payload: BatchCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create batches")
#     existing = await session.execute(
#         select(PayrollBatch).where(
#             PayrollBatch.company_id == company.id,
#             PayrollBatch.name == payload.name,
#         )
#     )
#     if existing.scalar_one_or_none():
#         raise ConflictError("Batch name already exists in your company")

#     batch = PayrollBatch(
#         company_id=company.id,
#         name=payload.name.strip(), description=payload.description,
#         status=payload.status or "Active", created_by_id=current_user.id,
#     )
#     session.add(batch)
#     await session.flush()

#     for m in payload.members:
#         session.add(PayrollBatchMember(
#             company_id=company.id,
#             batch_id=batch.id, user_id=m.user_id,
#             monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#             monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#         ))

#     _log(session, current_user, company.id, "batch.create", f"Created batch {batch.name}", "PayrollBatch", batch.id)
#     await session.commit()
#     await session.refresh(batch)
#     return _batch_to_dict(batch)


# @router.put("/batches/{batch_id}", response_model=BatchRead)
# async def update_batch(batch_id: int, payload: BatchUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b or b.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")
#     data = payload.model_dump(exclude_unset=True, by_alias=False)
#     for f in ("name", "description", "status"):
#         if f in data:
#             setattr(b, f, data[f])
#     if payload.members is not None:
#         for m in list(b.members or []):
#             await session.delete(m)
#         await session.flush()
#         for m in payload.members:
#             session.add(PayrollBatchMember(
#                 company_id=company.id,
#                 batch_id=b.id, user_id=m.user_id,
#                 monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
#                 monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
#             ))
#     _log(session, current_user, company.id, "batch.update", f"Updated batch {b.name}", "PayrollBatch", b.id)
#     await session.commit()
#     await session.refresh(b)
#     return _batch_to_dict(b)


# @router.delete("/batches/{batch_id}")
# async def delete_batch(batch_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete batches")
#     b = await session.get(PayrollBatch, batch_id)
#     if not b or b.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")
#     name = b.name
#     await session.delete(b)
#     _log(session, current_user, company.id, "batch.delete", f"Deleted batch {name}", "PayrollBatch", batch_id)
#     await session.commit()
#     return {"success": True}


# # ---------- Allowances ----------
# @router.get("/allowances", response_model=list[AllowanceRead])
# async def list_allowances(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Allowance).where(Allowance.company_id == company.id).order_by(Allowance.display_name)
#     )
#     return list(result.scalars().all())


# @router.post("/allowances", response_model=AllowanceRead, status_code=status.HTTP_201_CREATED)
# async def create_allowance(payload: AllowanceCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = Allowance(**payload.model_dump(), company_id=company.id)
#     session.add(a)
#     _log(session, current_user, company.id, "allowance.create", f"Added allowance {a.display_name}", "Allowance", None)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.put("/allowances/{allowance_id}", response_model=AllowanceRead)
# async def update_allowance(allowance_id: int, payload: AllowanceUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a or a.company_id != company.id:
#         raise NotFoundError("Allowance not found in your company")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(a, k, v)
#     await session.commit()
#     await session.refresh(a)
#     return a


# @router.delete("/allowances/{allowance_id}")
# async def delete_allowance(allowance_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage allowances")
#     a = await session.get(Allowance, allowance_id)
#     if not a or a.company_id != company.id:
#         raise NotFoundError("Allowance not found in your company")
#     await session.delete(a)
#     await session.commit()
#     return {"success": True}


# # ---------- Deductions ----------
# @router.get("/deductions", response_model=list[DeductionRead])
# async def list_deductions(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Deduction).where(Deduction.company_id == company.id).order_by(Deduction.display_name)
#     )
#     return list(result.scalars().all())


# @router.post("/deductions", response_model=DeductionRead, status_code=status.HTTP_201_CREATED)
# async def create_deduction(payload: DeductionCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = Deduction(**payload.model_dump(), company_id=company.id)
#     session.add(d)
#     _log(session, current_user, company.id, "deduction.create", f"Added deduction {d.display_name}", "Deduction", None)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.put("/deductions/{deduction_id}", response_model=DeductionRead)
# async def update_deduction(deduction_id: int, payload: DeductionUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d or d.company_id != company.id:
#         raise NotFoundError("Deduction not found in your company")
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(d, k, v)
#     await session.commit()
#     await session.refresh(d)
#     return d


# @router.delete("/deductions/{deduction_id}")
# async def delete_deduction(deduction_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can manage deductions")
#     d = await session.get(Deduction, deduction_id)
#     if not d or d.company_id != company.id:
#         raise NotFoundError("Deduction not found in your company")
#     await session.delete(d)
#     await session.commit()
#     return {"success": True}


# # ---------- Settings ----------
# async def _get_or_create_settings(session, company_id: int) -> PayrollSettings:
#     result = await session.execute(
#         select(PayrollSettings).where(PayrollSettings.company_id == company_id).limit(1)
#     )
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PayrollSettings(company_id=company_id)
#         session.add(s)
#         await session.flush()
#     return s


# @router.get("/settings", response_model=PayrollSettingsRead)
# async def get_settings(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     s = await _get_or_create_settings(session, company.id)
#     await session.commit()
#     await session.refresh(s)
#     return s


# @router.put("/settings", response_model=PayrollSettingsRead)
# async def update_settings(payload: PayrollSettingsUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payroll settings")
#     s = await _get_or_create_settings(session, company.id)
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     _log(session, current_user, company.id, "settings.update", "Updated payroll settings", "PayrollSettings", s.id)
#     await session.commit()
#     await session.refresh(s)
#     return s


# @router.get("/payslip-settings", response_model=PaySlipSettingRead)
# async def get_payslip_settings(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(PaySlipSetting).where(PaySlipSetting.company_id == company.id).limit(1)
#     )
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting(company_id=company.id)
#         session.add(s)
#         await session.commit()
#         await session.refresh(s)
#     return s


# @router.put("/payslip-settings", response_model=PaySlipSettingRead)
# async def update_payslip_settings(payload: PaySlipSettingUpdate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can change payslip settings")
#     result = await session.execute(
#         select(PaySlipSetting).where(PaySlipSetting.company_id == company.id).limit(1)
#     )
#     s = result.scalar_one_or_none()
#     if not s:
#         s = PaySlipSetting(company_id=company.id)
#         session.add(s)
#         await session.flush()
#     for k, v in payload.model_dump(exclude_unset=True).items():
#         setattr(s, k, v)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # # ---------- Runs ----------
# # @router.get("/runs", response_model=list[PayrollRunRead])
# # async def list_runs(session: DbSession, _: CurrentUser, company: CurrentCompany):
# #     result = await session.execute(
# #         select(PayrollRun)
# #         .where(PayrollRun.company_id == company.id)
# #         .order_by(PayrollRun.started_at.desc())
# #     )
# #     return list(result.scalars().all())

# @router.post("/runs", response_model=PayrollRunRead, status_code=status.HTTP_201_CREATED)
# async def create_run(payload: PayrollRunCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can start payroll")

#     batch = await session.get(PayrollBatch, payload.batch_id)
#     if not batch or batch.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")

#     if payload.pay_period_end < payload.pay_period_start:
#         raise ConflictError("pay_period_end cannot be before pay_period_start")

#     # ✅ Idempotency: refuse duplicate run for the same batch + period
#     existing = await session.execute(
#         select(PayrollRun).where(
#             PayrollRun.company_id == company.id,
#             PayrollRun.batch_id == batch.id,
#             PayrollRun.pay_period_start == payload.pay_period_start,
#             PayrollRun.pay_period_end == payload.pay_period_end,
#             PayrollRun.status.in_(["Processing", "Completed"]),
#         )
#     )
#     if existing.scalars().first():
#         raise ConflictError("A payroll run already exists for this batch and period")

#     # ✅ Skip employees already paid in an overlapping completed run
#     paid_user_ids: set[int] = set()
#     overlap_runs = await session.execute(
#         select(PayrollRun.id).where(
#             PayrollRun.company_id == company.id,
#             PayrollRun.status == "Completed",
#             PayrollRun.pay_period_start <= payload.pay_period_end,
#             PayrollRun.pay_period_end >= payload.pay_period_start,
#         )
#     )
#     run_ids = [r for r in overlap_runs.scalars().all()]
#     if run_ids:
#         paid_rows = await session.execute(
#             select(Payslip.user_id).where(Payslip.payroll_run_id.in_(run_ids))
#         )
#         paid_user_ids = {r for r in paid_rows.scalars().all()}

#     settings = await _get_or_create_settings(session, company.id)

#     run = PayrollRun(
#         company_id=company.id,
#         batch_id=batch.id,
#         pay_period_start=payload.pay_period_start,
#         pay_period_end=payload.pay_period_end,
#         payroll_type=payload.payroll_type or "Monthly",
#         status="Processing",
#         started_by_id=current_user.id,
#         notes=payload.notes,
#     )
#     session.add(run)
#     await session.flush()

#     created = 0
#     skipped = 0
#     for member in batch.members or []:
#         if not member.is_active:
#             continue
#         if member.user_id in paid_user_ids:
#             skipped += 1
#             continue
#         lop_days, lop_amount = await compute_lop_for_member(session, member, run)
#         session.add(compute_payslip_for_member(
#             member, run, settings,
#             lop_days=lop_days, lop_amount=lop_amount,
#         ))
#         created += 1

#     await session.flush()
#     await session.refresh(run, ["payslips"])
#     compute_run_totals(run)
#     batch.last_payroll_run_at = datetime.utcnow()

#     _log(
#         session, current_user, company.id, "run.create",
#         f"Started payroll for {batch.name} — {created} payslips, {skipped} skipped (already paid)",
#         "PayrollRun", run.id,
#     )
#     await session.commit()
#     await session.refresh(run)
#     return run

# @router.get("/runs/{run_id}", response_model=PayrollRunRead)
# async def get_run(run_id: int, session: DbSession, _: CurrentUser, company: CurrentCompany):
#     r = await session.get(PayrollRun, run_id)
#     if not r or r.company_id != company.id:
#         raise NotFoundError("Payroll run not found in your company")
#     return r


# @router.post("/runs", response_model=PayrollRunRead, status_code=status.HTTP_201_CREATED)
# async def create_run(payload: PayrollRunCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can start payroll")

#     batch = await session.get(PayrollBatch, payload.batch_id)
#     if not batch or batch.company_id != company.id:
#         raise NotFoundError("Batch not found in your company")

#     if payload.pay_period_end < payload.pay_period_start:
#         raise ConflictError("pay_period_end cannot be before pay_period_start")

#     settings = await _get_or_create_settings(session, company.id)

#     run = PayrollRun(
#         company_id=company.id,
#         batch_id=batch.id,
#         pay_period_start=payload.pay_period_start,
#         pay_period_end=payload.pay_period_end,
#         payroll_type=payload.payroll_type or "Monthly",
#         status="Processing",
#         started_by_id=current_user.id,
#         notes=payload.notes,
#     )
#     session.add(run)
#     await session.flush()

#     for member in batch.members or []:
#         if not member.is_active:
#             continue
#         lop_days, lop_amount = await compute_lop_for_member(session, member, run)
#         session.add(compute_payslip_for_member(
#             member, run, settings,
#             lop_days=lop_days, lop_amount=lop_amount,
#         ))

#     await session.flush()
#     await session.refresh(run, ["payslips"])
#     compute_run_totals(run)
#     batch.last_payroll_run_at = datetime.utcnow()

#     _log(session, current_user, company.id, "run.create", f"Started payroll for {batch.name}", "PayrollRun", run.id)
#     await session.commit()
#     await session.refresh(run)
#     return run


# @router.post("/runs/{run_id}/complete", response_model=PayrollRunRead)
# async def complete_run(run_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can complete payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r or r.company_id != company.id:
#         raise NotFoundError("Payroll run not found in your company")
#     if r.status not in ("Processing", "Draft"):
#         raise ConflictError(f"Cannot complete a {r.status} run")
#     r.status = "Completed"
#     r.completed_at = datetime.utcnow()
#     await session.refresh(r, ["payslips"])
#     compute_run_totals(r)
#     _log(session, current_user, company.id, "run.complete", f"Completed payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.post("/runs/{run_id}/void", response_model=PayrollRunRead)
# async def void_run(run_id: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can void payroll")
#     r = await session.get(PayrollRun, run_id)
#     if not r or r.company_id != company.id:
#         raise NotFoundError("Payroll run not found in your company")
#     if r.status == "Completed":
#         raise ConflictError("Cannot void a completed run — create a reversal instead")
#     r.status = "Voided"
#     _log(session, current_user, company.id, "run.void", f"Voided payroll run #{r.id}", "PayrollRun", r.id)
#     await session.commit()
#     await session.refresh(r)
#     return r


# @router.get("/runs/{run_id}/payslips", response_model=list[PayslipRead])
# async def list_run_payslips(run_id: int, session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Payslip).where(
#             Payslip.payroll_run_id == run_id,
#             Payslip.company_id == company.id,
#         )
#     )
#     return list(result.scalars().all())


# # ---------- Payslips ----------
# @router.get("/payslips", response_model=list[PayslipRead])
# async def list_payslips(
#     session: DbSession, current_user: CurrentUser, company: CurrentCompany,
#     user_id: int | None = None, year: int | None = None,
# ):
#     stmt = (
#         select(Payslip)
#         .where(Payslip.company_id == company.id)
#         .order_by(Payslip.created_at.desc())
#     )
#     if not _is_hr(current_user):
#         stmt = stmt.where(Payslip.user_id == current_user.id)
#     elif user_id:
#         stmt = stmt.where(Payslip.user_id == user_id)
#     if year:
#         stmt = stmt.where(
#             Payslip.created_at >= date(year, 1, 1),
#             Payslip.created_at < date(year + 1, 1, 1),
#         )
#     result = await session.execute(stmt)
#     return list(result.scalars().all())


# # ---------- Forms ----------
# @router.get("/forms", response_model=list[PayrollFormRead])
# async def list_forms(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(PayrollForm)
#         .where(PayrollForm.company_id == company.id)
#         .order_by(PayrollForm.created_on.desc())
#     )
#     return list(result.scalars().all())


# @router.post("/forms", response_model=PayrollFormRead, status_code=status.HTTP_201_CREATED)
# async def create_form(payload: PayrollFormCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can generate forms")
#     f = PayrollForm(
#         company_id=company.id,
#         form_type=payload.form_type, financial_year=payload.financial_year,
#         created_by_id=current_user.id, created_for_id=payload.created_for_id,
#     )
#     session.add(f)
#     _log(session, current_user, company.id, "form.create", f"Generated {f.form_type}", "PayrollForm", None)
#     await session.commit()
#     await session.refresh(f)
#     return f


# # ---------- Settlements ----------
# @router.get("/settlements", response_model=list[SettlementRead])
# async def list_settlements(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Settlement)
#         .where(Settlement.company_id == company.id)
#         .order_by(Settlement.run_date.desc())
#     )
#     return list(result.scalars().all())


# @router.post("/settlements", response_model=SettlementRead, status_code=status.HTTP_201_CREATED)
# async def create_settlement(payload: SettlementCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create settlements")
#     s = Settlement(**payload.model_dump(), company_id=company.id)
#     session.add(s)
#     _log(session, current_user, company.id, "settlement.create", f"Added settlement for user {s.user_id}", "Settlement", None)
#     await session.commit()
#     await session.refresh(s)
#     return s


# # ---------- Dashboard ----------
# @router.get("/dashboard")
# async def get_dashboard(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     result = await session.execute(
#         select(Payslip)
#         .where(Payslip.company_id == company.id)
#         .order_by(Payslip.created_at.desc())
#         .limit(500)
#     )
#     slips = list(result.scalars().all())
#     total_gross = sum((s.gross for s in slips), start=Decimal("0"))
#     total_net = sum((s.net_amount for s in slips), start=Decimal("0"))
#     total_tds = sum((s.income_tax + s.surcharge + s.cess for s in slips), start=Decimal("0"))
#     total_pt = sum((s.professional_tax for s in slips), start=Decimal("0"))
#     total_epf = sum((s.pf_employee for s in slips), start=Decimal("0"))
#     total_er_pf = sum((s.pf_employer for s in slips), start=Decimal("0"))
#     total_esi_emp = sum((s.esi_employee for s in slips), start=Decimal("0"))
#     total_esi_er = sum((s.esi_employer for s in slips), start=Decimal("0"))
#     return {
#         "payDetails": {"gross": float(total_gross), "netPay": float(total_net),
#                        "tds": float(total_tds), "pt": float(total_pt)},
#         "pfEsi": {"epf": float(total_epf), "eesi": float(total_esi_emp),
#                   "erPf": float(total_er_pf), "erEsi": float(total_esi_er)},
#         "employeeDeduction": {"pf": float(total_epf), "pt": float(total_pt), "esi": float(total_esi_emp)},
#         "employerDeduction": {"pf": float(total_er_pf), "esi": float(total_esi_er)},
#     }


# # ---------- Activities ----------
# @router.get("/activities")
# async def list_activities(session: DbSession, _: CurrentUser, company: CurrentCompany, limit: int = 50):
#     result = await session.execute(
#         select(PayrollActivity)
#         .where(PayrollActivity.company_id == company.id)
#         .order_by(PayrollActivity.created_at.desc())
#         .limit(max(1, min(limit, 200)))
#     )
#     return [
#         {
#             "id": a.id, "action": a.action, "description": a.description,
#             "entityType": a.entity_type, "entityId": a.entity_id,
#             "createdAt": a.created_at,
#             "user": (
#                 {"id": a.user.id, "name": a.user.name, "email": a.user.email,
#                  "profileImage": a.user.profile_image}
#                 if a.user else None
#             ),
#         }
#         for a in result.scalars().all()
#     ]


# # ---------- Salary Structure ----------
# @router.get("/salary-structure", response_model=SalaryStructureRead)
# async def get_salary_structure(session: DbSession, current_user: CurrentUser, company: CurrentCompany,
#                                user_id: int | None = None):
#     if user_id is not None and not _is_hr(current_user) and user_id != current_user.id:
#         raise ForbiddenError("You can only view your own salary structure")
#     if user_id is not None and _is_hr(current_user):
#         target = await session.get(User, user_id)
#         if not target or target.company_id != company.id:
#             raise NotFoundError("Employee not found in your company")

#     target_id = user_id or current_user.id
#     user = await session.get(User, target_id)
#     if not user:
#         raise NotFoundError("Employee not found")

#     basic = hra = allowances = Decimal(0)
#     effective_date = None

#     member_res = await session.execute(
#         select(PayrollBatchMember)
#         .where(
#             PayrollBatchMember.user_id == target_id,
#             PayrollBatchMember.company_id == company.id,
#             PayrollBatchMember.is_active == True,  # noqa: E712
#         )
#         .order_by(PayrollBatchMember.created_at.desc())
#         .limit(1)
#     )
#     member = member_res.scalar_one_or_none()
#     if member:
#         basic = Decimal(member.monthly_basic or 0)
#         hra = Decimal(member.monthly_hra or 0)
#         allowances = Decimal(member.monthly_allowances or 0)
#         effective_date = member.joined_on or (member.created_at.date() if member.created_at else None)
#     else:
#         slip_res = await session.execute(
#             select(Payslip)
#             .where(Payslip.user_id == target_id, Payslip.company_id == company.id)
#             .order_by(Payslip.created_at.desc())
#             .limit(1)
#         )
#         slip = slip_res.scalar_one_or_none()
#         if slip:
#             basic = Decimal(slip.basic or 0)
#             hra = Decimal(slip.hra or 0)
#             allowances = Decimal(slip.allowances or 0)
#             effective_date = slip.created_at.date() if slip.created_at else None

#     total_monthly = basic + hra + allowances
#     components = []
#     if basic > 0:
#         components.append({"component": "Basic Salary", "monthly": float(basic), "yearly": float(basic * 12)})
#     if hra > 0:
#         components.append({"component": "House Rent Allowance (H.R.A)", "monthly": float(hra), "yearly": float(hra * 12)})
#     if allowances > 0:
#         components.append({"component": "Other Allowances", "monthly": float(allowances), "yearly": float(allowances * 12)})

#     return {
#         "employeeId": user.employee_id, "employeeName": user.name,
#         "designation": user.designation,
#         "effectiveDate": effective_date.isoformat() if effective_date else None,
#         "components": components,
#         "totals": {"monthly": float(total_monthly), "yearly": float(total_monthly * 12)},
#     }
    
    
    
# # ---------- Payslip detail + PDF ----------
# @router.get("/payslips/{payslip_id}", response_model=PayslipRead)
# async def get_payslip(
#     payslip_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     slip = await session.get(Payslip, payslip_id)
#     if not slip or slip.company_id != company.id:
#         raise NotFoundError("Payslip not found in your company")
#     if not _is_hr(current_user) and slip.user_id != current_user.id:
#         raise ForbiddenError("You cannot view this payslip")
#     return slip


# @router.get("/payslips/{payslip_id}/pdf")
# async def download_payslip_pdf(
#     payslip_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     slip = await session.get(Payslip, payslip_id)
#     if not slip or slip.company_id != company.id:
#         raise NotFoundError("Payslip not found in your company")
#     if not _is_hr(current_user) and slip.user_id != current_user.id:
#         raise ForbiddenError("You cannot download this payslip")

#     # Load payslip display settings for the company
#     ps_res = await session.execute(
#         select(PaySlipSetting).where(PaySlipSetting.company_id == company.id).limit(1)
#     )
#     settings = ps_res.scalar_one_or_none()

#     # Load company branding
#     comp = await session.get(Company, company.id)
#     company_name = getattr(comp, "name", "Company") if comp else "Company"
#     company_address = getattr(comp, "address", None) if comp else None

#     # Try company settings table for logo_url
#     logo_url = None
#     try:
#         cs_res = await session.execute(
#             select(CompanySetting).where(
#                 CompanySetting.company_id == company.id,
#                 CompanySetting.key == "logo_url",
#             ).limit(1)
#         )
#         cs = cs_res.scalar_one_or_none()
#         logo_url = getattr(cs, "value", None) if cs else None
#     except Exception:
#         logo_url = None

#     pdf_bytes = render_payslip_pdf(
#         slip, settings,
#         company_name=company_name,
#         company_logo_url=logo_url,
#         company_address=company_address,
#     )
#     filename = f"payslip-{slip.id}.pdf"
#     return Response(
#         content=pdf_bytes,
#         media_type="application/pdf",
#         headers={"Content-Disposition": f'inline; filename="{filename}"'},
#     )





# app/api/v1/endpoints/payroll.py
from __future__ import annotations

import calendar
import hashlib
import json
from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentCompany, CurrentUser, DbSession, require_service
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.company import Company
from app.models.employee_org import EmployeeOrg
from app.models.payroll import (
    EmployeeSalary, LoanAdvance, PayrollActivity, PayrollAdjustment,
    PayrollBatch, PayrollBatchMember, PayrollRun, PayrollSettings,
    PaySlipSetting, Payslip, SalaryComponent, EmployeePFAccount, PFStatutoryRule, PFMembership,
    PFRunAllocation, EPFOPaymentRecord,
)
from app.models.user import User, UserRole
from app.schemas.payroll import (
    PFAccountRead, PFAccountUpsert, PFAllocationPreviewIn, PFAllocationPreviewRead,
    PFSavedRulePreviewIn, PFStatutoryRuleCreate, PFStatutoryRuleRead,
    PFMembershipCreate, PFMembershipRead, PFRunAllocationRead,
    EPFOPaymentCreate, EPFOPaymentRead, EPFOPaymentVoid,
    AdjustmentCreate, AdjustmentRead, BatchCreate, BatchRead, BatchUpdate,
    ComponentCreate, ComponentRead, ComponentUpdate,
    EmployeeSalaryRead, EmployeeSalaryUpsert,
    PayrollSettingsRead, PayrollSettingsUpdate,
    PaySlipSettingRead, PaySlipSettingUpdate,
    PayslipRead, RunCreateIn, RunPreviewIn, RunRead,
)
from app.services.payroll_engine import PFPolicy, PayrollEngine, compute_run_totals, q2

router = APIRouter(
    prefix="/payroll",
    tags=["payroll"],
    dependencies=[Depends(require_service("payroll"))],
)

HR_ROLES = (
    UserRole.super_admin, UserRole.company_admin, UserRole.hr_admin,
    UserRole.hr, UserRole.admin,
)


def _is_hr(u) -> bool:
    return u.role in HR_ROLES


@router.post("/pf-allocation/preview", response_model=PFAllocationPreviewRead)
async def preview_pf_allocation(
    payload: PFAllocationPreviewIn, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can preview PF allocation")
    employee_pf = q2(payload.pf_wages * payload.employee_rate / Decimal(100))
    employer_total = q2(payload.pf_wages * payload.employer_rate / Decimal(100))
    employer_eps = q2(payload.eps_wages * payload.eps_rate / Decimal(100)) if payload.eps_applicable else Decimal("0.00")
    if employer_eps > employer_total:
        raise ConflictError("EPS allocation cannot exceed the employer PF contribution")
    return PFAllocationPreviewRead(
        employee_pf=employee_pf,
        employer_total=employer_total,
        employer_epf=employer_total - employer_eps,
        employer_eps=employer_eps,
    )


def _log(session, user, company_id, action, description, entity_type=None, entity_id=None):
    session.add(PayrollActivity(
        user_id=getattr(user, "id", None), company_id=company_id,
        action=action, description=description,
        entity_type=entity_type, entity_id=entity_id,
    ))


async def _lock_company(session, company_id):
    result = await session.execute(
        select(Company.id).where(Company.id == company_id).with_for_update()
    )
    if result.scalar_one_or_none() is None:
        raise NotFoundError("Company not found")


@router.get("/pf-rules", response_model=list[PFStatutoryRuleRead])
async def list_pf_rules(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view PF rules")
    result = await session.execute(
        select(PFStatutoryRule)
        .where(PFStatutoryRule.company_id == company.id)
        .order_by(PFStatutoryRule.effective_from.desc())
    )
    return list(result.scalars().all())


@router.post("/pf-rules", response_model=PFStatutoryRuleRead, status_code=status.HTTP_201_CREATED)
async def create_pf_rule(
    payload: PFStatutoryRuleCreate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can manage PF rules")
    await _lock_company(session, company.id)
    overlap = await session.execute(
        select(PFStatutoryRule.id).where(
            PFStatutoryRule.company_id == company.id,
            PFStatutoryRule.effective_from <= payload.effective_to,
            PFStatutoryRule.effective_to >= payload.effective_from,
        ).limit(1).with_for_update()
    )
    if overlap.scalar_one_or_none() is not None:
        raise ConflictError("PF rule dates overlap an existing rule")
    rule = PFStatutoryRule(
        **payload.model_dump(), company_id=company.id, created_by_id=current_user.id,
    )
    session.add(rule)
    await session.flush()
    _log(session, current_user, company.id, "pf_rule.created",
         f"Created PF rule for {rule.effective_from} through {rule.effective_to}", "pf_rule", rule.id)
    await session.commit()
    await session.refresh(rule)
    return rule


@router.get("/pf-memberships", response_model=list[PFMembershipRead])
async def list_pf_memberships(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view PF memberships")
    result = await session.execute(
        select(PFMembership).where(PFMembership.company_id == company.id)
        .order_by(PFMembership.user_id, PFMembership.effective_from.desc())
    )
    return list(result.scalars().all())


@router.post("/pf-memberships", response_model=PFMembershipRead, status_code=status.HTTP_201_CREATED)
async def create_pf_membership(
    payload: PFMembershipCreate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can manage PF memberships")
    await _lock_company(session, company.id)
    target = await session.get(User, payload.user_id)
    if not target or target.company_id != company.id:
        raise NotFoundError("Employee not found")
    overlap = await session.execute(
        select(PFMembership.id).where(
            PFMembership.company_id == company.id,
            PFMembership.user_id == payload.user_id,
            PFMembership.effective_from <= payload.effective_to,
            PFMembership.effective_to >= payload.effective_from,
        ).limit(1).with_for_update()
    )
    if overlap.scalar_one_or_none() is not None:
        raise ConflictError("PF membership dates overlap an existing membership")
    membership = PFMembership(
        **payload.model_dump(), company_id=company.id, created_by_id=current_user.id,
    )
    session.add(membership)
    await session.flush()
    _log(session, current_user, company.id, "pf_membership.created",
         f"Created PF membership for employee #{payload.user_id}", "pf_membership", membership.id)
    await session.commit()
    await session.refresh(membership)
    return membership


@router.post("/pf-rules/{rule_id}/preview", response_model=PFAllocationPreviewRead)
async def preview_saved_pf_rule(
    rule_id: int, payload: PFSavedRulePreviewIn, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can preview PF rules")
    result = await session.execute(
        select(PFStatutoryRule).where(
            PFStatutoryRule.id == rule_id, PFStatutoryRule.company_id == company.id,
        )
    )
    rule = result.scalar_one_or_none()
    if rule is None:
        raise NotFoundError("PF rule not found")
    if not (rule.effective_from <= payload.period_start <= payload.period_end <= rule.effective_to):
        raise ConflictError("PF rule must cover the entire payroll period")
    if not rule.pf_on_actual_basic and payload.pf_wages > rule.pf_wage_ceiling:
        raise ConflictError("PF wages exceed the configured rule ceiling")
    if payload.eps_wages > rule.eps_wage_ceiling:
        raise ConflictError("EPS wages exceed the configured rule ceiling")
    return await preview_pf_allocation(
        PFAllocationPreviewIn(
            **payload.model_dump(),
            rule_effective_from=rule.effective_from,
            rule_effective_to=rule.effective_to,
            employee_rate=rule.employee_rate,
            employer_rate=rule.employer_rate,
            eps_rate=rule.eps_rate,
        ),
        current_user,
        company,
    )


@router.get("/epfo-payments", response_model=list[EPFOPaymentRead])
async def list_epfo_payments(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view EPFO payment records")
    result = await session.execute(
        select(EPFOPaymentRecord).where(EPFOPaymentRecord.company_id == company.id)
        .order_by(EPFOPaymentRecord.paid_on.desc(), EPFOPaymentRecord.id.desc())
    )
    return list(result.scalars().all())


@router.post("/epfo-payments", response_model=EPFOPaymentRead, status_code=status.HTTP_201_CREATED)
async def create_epfo_payment(
    payload: EPFOPaymentCreate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can record EPFO payments")
    await _lock_company(session, company.id)
    existing = await session.execute(
        select(EPFOPaymentRecord.id).where(
            EPFOPaymentRecord.company_id == company.id,
            EPFOPaymentRecord.challan_reference == payload.challan_reference,
            EPFOPaymentRecord.status == "Recorded",
        ).limit(1).with_for_update()
    )
    if existing.scalar_one_or_none() is not None:
        raise ConflictError("An active payment record already uses this challan reference")
    payment = EPFOPaymentRecord(
        **payload.model_dump(), company_id=company.id, created_by_id=current_user.id,
    )
    session.add(payment)
    await session.flush()
    _log(session, current_user, company.id, "epfo_payment.recorded",
         f"Recorded EPFO payment for {payment.wage_month:%Y-%m}", "epfo_payment", payment.id)
    await session.commit()
    await session.refresh(payment)
    return payment


@router.post("/epfo-payments/{payment_id}/void", response_model=EPFOPaymentRead)
async def void_epfo_payment(
    payment_id: int, payload: EPFOPaymentVoid, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can void EPFO payment records")
    await _lock_company(session, company.id)
    result = await session.execute(
        select(EPFOPaymentRecord).where(
            EPFOPaymentRecord.id == payment_id, EPFOPaymentRecord.company_id == company.id,
        ).with_for_update()
    )
    payment = result.scalar_one_or_none()
    if payment is None:
        raise NotFoundError("EPFO payment record not found")
    if payment.status != "Recorded":
        raise ConflictError("EPFO payment record is already voided")
    payment.status = "Voided"
    payment.void_reason = payload.reason
    payment.voided_by_id = current_user.id
    payment.voided_at = datetime.now(timezone.utc).replace(tzinfo=None)
    _log(session, current_user, company.id, "epfo_payment.voided",
         f"Voided EPFO payment record #{payment.id}", "epfo_payment", payment.id)
    await session.commit()
    await session.refresh(payment)
    return payment


async def _with_employee_org_details(payslips, session, company_id: int):
    payslips = list(payslips)
    user_ids = {payslip.user_id for payslip in payslips}
    if not user_ids:
        return []

    result = await session.execute(
        select(EmployeeOrg)
        .options(
            selectinload(EmployeeOrg.department),
            selectinload(EmployeeOrg.designation),
        )
        .where(
            EmployeeOrg.company_id == company_id,
            EmployeeOrg.user_id.in_(user_ids),
        )
    )
    org_by_user_id = {org.user_id: org for org in result.scalars().all()}

    pf_rows = await session.execute(
        select(EmployeePFAccount).where(
            EmployeePFAccount.company_id == company_id,
            EmployeePFAccount.user_id.in_(user_ids),
        )
    )
    pf_by_user_id = {a.user_id: a for a in pf_rows.scalars().all()}

    enriched = []
    for payslip in payslips:
        response = PayslipRead.model_validate(payslip)
        pf = pf_by_user_id.get(payslip.user_id)
        if response.user and pf:
            response = response.model_copy(update={
                "user": response.user.model_copy(update={
                    "uan": pf.uan,
                    "pf_account_number": pf.pf_account_number,
                }),
            })
        org = org_by_user_id.get(payslip.user_id)
        if response.user and org:
            response = response.model_copy(update={
                "user": response.user.model_copy(update={
                    "department": org.department.name if org.department else None,
                    "designation": (
                        org.designation.title
                        if org.designation
                        else response.user.designation
                    ),
                }),
            })
        enriched.append(response)
    return enriched


async def _settings(session, company_id: int) -> PayrollSettings:
    res = await session.execute(
        select(PayrollSettings).where(PayrollSettings.company_id == company_id).limit(1)
    )
    s = res.scalar_one_or_none()
    if not s:
        s = PayrollSettings(company_id=company_id)
        session.add(s)
        await session.flush()
    return s


# ─────────────────────────── Settings ────────────────────────────
@router.get("/settings", response_model=PayrollSettingsRead)
async def get_settings(session: DbSession, _: CurrentUser, company: CurrentCompany):
    s = await _settings(session, company.id)
    await session.commit()
    await session.refresh(s)
    return s


@router.put("/settings", response_model=PayrollSettingsRead)
async def update_settings(
    payload: PayrollSettingsUpdate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can change payroll settings")
    s = await _settings(session, company.id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(s, k, v)
    _log(session, current_user, company.id, "settings.update", "Updated payroll settings")
    await session.commit()
    await session.refresh(s)
    return s


@router.get("/payslip-settings", response_model=PaySlipSettingRead)
async def get_payslip_settings(session: DbSession, _: CurrentUser, company: CurrentCompany):
    res = await session.execute(
        select(PaySlipSetting).where(PaySlipSetting.company_id == company.id).limit(1)
    )
    s = res.scalar_one_or_none()
    if not s:
        s = PaySlipSetting(company_id=company.id)
        session.add(s)
        await session.commit()
        await session.refresh(s)
    return s


@router.put("/payslip-settings", response_model=PaySlipSettingRead)
async def update_payslip_settings(
    payload: PaySlipSettingUpdate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can change payslip settings")
    res = await session.execute(
        select(PaySlipSetting).where(PaySlipSetting.company_id == company.id).limit(1)
    )
    s = res.scalar_one_or_none()
    if not s:
        s = PaySlipSetting(company_id=company.id)
        session.add(s)
        await session.flush()
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(s, k, v)
    await session.commit()
    await session.refresh(s)
    return s


# ─────────────────────────── Components ──────────────────────────
@router.get("/components", response_model=list[ComponentRead])
async def list_components(session: DbSession, _: CurrentUser, company: CurrentCompany):
    res = await session.execute(
        select(SalaryComponent)
        .where(SalaryComponent.company_id == company.id)
        .order_by(SalaryComponent.display_order, SalaryComponent.code)
    )
    return list(res.scalars().all())


@router.post("/components", response_model=ComponentRead, status_code=status.HTTP_201_CREATED)
async def create_component(
    payload: ComponentCreate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can manage components")
    existing = await session.execute(
        select(SalaryComponent).where(
            SalaryComponent.company_id == company.id,
            SalaryComponent.code == payload.code,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictError("Component code already exists")
    c = SalaryComponent(company_id=company.id, **payload.model_dump())
    session.add(c)
    await session.commit()
    await session.refresh(c)
    return c


@router.put("/components/{cid}", response_model=ComponentRead)
async def update_component(
    cid: int, payload: ComponentUpdate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can manage components")
    c = await session.get(SalaryComponent, cid)
    if not c or c.company_id != company.id:
        raise NotFoundError("Component not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(c, k, v)
    await session.commit()
    await session.refresh(c)
    return c


@router.delete("/components/{cid}")
async def delete_component(
    cid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can manage components")
    c = await session.get(SalaryComponent, cid)
    if not c or c.company_id != company.id:
        raise NotFoundError("Component not found")
    await session.delete(c)
    await session.commit()
    return {"success": True}


# ─────────────────────────── Batches ─────────────────────────────
def _batch_dict(b: PayrollBatch) -> dict:
    return {
        "id": b.id, "name": b.name, "description": b.description,
        "status": b.status, "created_at": b.created_at,
        "last_payroll_run_at": b.last_payroll_run_at,
        "member_count": len(b.members or []),
        "members": [
            {
                "id": m.id, "user_id": m.user_id,
                "name": m.user.name if m.user else None,
                "email": m.user.email if m.user else None,
                "monthly_basic": float(m.monthly_basic or 0),
                "monthly_hra": float(m.monthly_hra or 0),
                "monthly_allowances": float(m.monthly_allowances or 0),
                "joined_on": m.joined_on,
            }
            for m in (b.members or [])
        ],
    }


@router.get("/batches", response_model=list[BatchRead])
async def list_batches(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view pay groups")
    res = await session.execute(
        select(PayrollBatch).where(PayrollBatch.company_id == company.id).order_by(PayrollBatch.name)
    )
    return [_batch_dict(b) for b in res.scalars().all()]


@router.get("/batches/{bid}", response_model=BatchRead)
async def get_batch(bid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view pay groups")
    b = await session.get(PayrollBatch, bid)
    if not b or b.company_id != company.id:
        raise NotFoundError("Batch not found")
    return _batch_dict(b)


@router.post("/batches", response_model=BatchRead, status_code=status.HTTP_201_CREATED)
async def create_batch(
    payload: BatchCreate, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can create batches")
    dup = await session.execute(
        select(PayrollBatch).where(
            PayrollBatch.company_id == company.id, PayrollBatch.name == payload.name,
        )
    )
    if dup.scalar_one_or_none():
        raise ConflictError("Batch name already exists")
    b = PayrollBatch(
        company_id=company.id, name=payload.name.strip(),
        description=payload.description, status=payload.status or "Active",
        created_by_id=current_user.id,
    )
    session.add(b)
    await session.flush()
    for m in payload.members:
        session.add(PayrollBatchMember(
            company_id=company.id, batch_id=b.id, user_id=m.user_id,
            monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
            monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
        ))
    await session.commit()
    await session.refresh(b)
    return _batch_dict(b)


@router.put("/batches/{bid}", response_model=BatchRead)
async def update_batch(
    bid: int, payload: BatchUpdate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can update batches")
    b = await session.get(PayrollBatch, bid)
    if not b or b.company_id != company.id:
        raise NotFoundError("Batch not found")
    for f in ("name", "description", "status"):
        v = getattr(payload, f)
        if v is not None:
            setattr(b, f, v)
    if payload.members is not None:
        for m in list(b.members or []):
            await session.delete(m)
        await session.flush()
        for m in payload.members:
            session.add(PayrollBatchMember(
                company_id=company.id, batch_id=b.id, user_id=m.user_id,
                monthly_basic=m.monthly_basic, monthly_hra=m.monthly_hra,
                monthly_allowances=m.monthly_allowances, joined_on=m.joined_on,
            ))
    await session.commit()
    await session.refresh(b)
    return _batch_dict(b)


@router.delete("/batches/{bid}")
async def delete_batch(
    bid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can delete batches")
    b = await session.get(PayrollBatch, bid)
    if not b or b.company_id != company.id:
        raise NotFoundError("Batch not found")
    await session.delete(b)
    await session.commit()
    return {"success": True}


# ─────────────────────────── Employee Salary ─────────────────────
@router.get("/employee-salaries", response_model=list[EmployeeSalaryRead])
async def list_employee_salaries(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany, current_only: bool = True,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view employee salaries")
    stmt = select(EmployeeSalary).where(EmployeeSalary.company_id == company.id)
    if current_only:
        stmt = stmt.where(EmployeeSalary.is_current.is_(True))
    stmt = stmt.order_by(EmployeeSalary.user_id)
    res = await session.execute(stmt)
    out = []
    for row in res.scalars().all():
        out.append({
            "id": row.id, "user_id": row.user_id, "effective_from": row.effective_from,
            "ctc": float(row.ctc or 0), "monthly_gross": float(row.monthly_gross or 0),
            "basic": float(row.basic or 0), "hra": float(row.hra or 0),
            "is_current": row.is_current,
            "name": row.user.name if row.user else None,
            "employee_id": row.user.employee_id if row.user else None,
            "designation": row.user.designation if row.user else None,
            "components": json.loads(row.components_json or "[]"),
        })
    return out


@router.post("/employee-salaries", response_model=EmployeeSalaryRead, status_code=status.HTTP_201_CREATED)
async def upsert_employee_salary(
    payload: EmployeeSalaryUpsert, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can manage salaries")
    target = await session.get(User, payload.user_id)
    if not target or target.company_id != company.id:
        raise NotFoundError("Employee not found")

    # retire previous
    prev = await session.execute(
        select(EmployeeSalary).where(
            EmployeeSalary.company_id == company.id,
            EmployeeSalary.user_id == payload.user_id,
            EmployeeSalary.is_current.is_(True),
        )
    )
    for old in prev.scalars().all():
        old.is_current = False

    s = EmployeeSalary(
        company_id=company.id,
        user_id=payload.user_id,
        effective_from=payload.effective_from,
        ctc=payload.ctc, monthly_gross=payload.monthly_gross,
        basic=payload.basic, hra=payload.hra,
        components_json=json.dumps(payload.components),
        is_current=True,
    )
    session.add(s)
    await session.commit()
    await session.refresh(s)
    return {
        "id": s.id, "user_id": s.user_id, "effective_from": s.effective_from,
        "ctc": float(s.ctc), "monthly_gross": float(s.monthly_gross),
        "basic": float(s.basic), "hra": float(s.hra), "is_current": True,
        "name": target.name, "employee_id": target.employee_id,
        "designation": target.designation,
        "components": payload.components,
    }


# ─────────────────────────── Runs ────────────────────────────────
@router.get("/runs", response_model=list[RunRead])
async def list_runs(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view payroll runs")
    res = await session.execute(
        select(PayrollRun)
        .where(PayrollRun.company_id == company.id)
        .order_by(PayrollRun.started_at.desc())
        .limit(200)
    )
    return list(res.scalars().all())


@router.get("/runs/{rid}", response_model=RunRead)
async def get_run(rid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view payroll runs")
    r = await session.get(PayrollRun, rid)
    if not r or r.company_id != company.id:
        raise NotFoundError("Payroll run not found")
    return r


@router.get("/runs/{rid}/pf-allocations", response_model=list[PFRunAllocationRead])
async def list_run_pf_allocations(
    rid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view PF allocations")
    run = await session.get(PayrollRun, rid)
    if not run or run.company_id != company.id:
        raise NotFoundError("Payroll run not found")
    result = await session.execute(
        select(PFRunAllocation).where(
            PFRunAllocation.company_id == company.id, PFRunAllocation.payroll_run_id == rid,
        ).order_by(PFRunAllocation.user_id)
    )
    return list(result.scalars().all())


async def _effective_pf_policies(session, company_id, member_ids, period_start, period_end):
    rules = (await session.execute(
        select(PFStatutoryRule).where(
            PFStatutoryRule.company_id == company_id,
            PFStatutoryRule.effective_from <= period_end,
            PFStatutoryRule.effective_to >= period_start,
        )
    )).scalars().all()
    if len(rules) != 1 or rules[0].effective_from > period_start or rules[0].effective_to < period_end:
        raise ConflictError("Exactly one PF rule must cover the entire payroll period")
    rule = rules[0]
    memberships = (await session.execute(
        select(PFMembership).where(
            PFMembership.company_id == company_id, PFMembership.user_id.in_(member_ids),
            PFMembership.effective_from <= period_end, PFMembership.effective_to >= period_start,
        )
    )).scalars().all()
    by_user = {}
    for membership in memberships:
        by_user.setdefault(membership.user_id, []).append(membership)
    accounts = {
        account.user_id: account for account in (await session.execute(
            select(EmployeePFAccount).where(
                EmployeePFAccount.company_id == company_id,
                EmployeePFAccount.user_id.in_(member_ids),
            )
        )).scalars().all()
    }
    policies = {}
    for user_id in member_ids:
        matches = by_user.get(user_id, [])
        if len(matches) != 1 or matches[0].effective_from > period_start or matches[0].effective_to < period_end:
            raise ConflictError(f"Employee #{user_id} needs one PF membership covering the entire period")
        membership = matches[0]
        if membership.eps_applicable and not membership.pf_applicable:
            raise ConflictError(f"Employee #{user_id} has invalid PF/EPS membership")
        uan = accounts[user_id].uan if membership.pf_applicable and user_id in accounts else None
        if membership.pf_applicable and not (uan and uan.isascii() and uan.isdigit() and len(uan) == 12):
            raise ConflictError(f"Employee #{user_id} needs a valid 12-digit UAN")
        try:
            policy = PFPolicy(
                pf_applicable=membership.pf_applicable, eps_applicable=membership.eps_applicable,
                employee_rate=Decimal(rule.employee_rate), employer_rate=Decimal(rule.employer_rate),
                eps_rate=Decimal(rule.eps_rate), pf_wage_ceiling=Decimal(rule.pf_wage_ceiling),
                eps_wage_ceiling=Decimal(rule.eps_wage_ceiling), pf_on_actual_basic=rule.pf_on_actual_basic,
            )
        except ValueError as exc:
            raise ConflictError(f"Employee #{user_id}: {exc}") from exc
        policies[user_id] = (membership, uan, policy)
    return rule, policies


def _payroll_preview_fingerprint(run, slips, allocations):
    fields = (
        "user_id", "basic", "hra", "allowances", "bonus", "arrears", "actual_gross", "gross",
        "pf_employee", "pf_employer", "esi_employee", "esi_employer", "professional_tax", "income_tax",
        "loan_repayment", "other_deductions", "lop_days", "lop_amount", "paid_days", "total_working_days",
        "total_deductions", "net_amount", "earnings_json", "deductions_json",
    )
    allocation_fields = (
        "user_id", "rule_id", "membership_id", "uan", "pf_wages", "eps_wages",
        "employee_pf", "employer_epf", "employer_eps",
    )
    data = {
        "batch_id": run.batch_id, "period_start": str(run.pay_period_start),
        "period_end": str(run.pay_period_end), "payroll_type": run.payroll_type,
        "payslips": [
            {field: str(getattr(slip, field, None)) for field in fields}
            for slip in sorted(slips, key=lambda item: item.user_id)
        ],
        "pf_allocations": [
            {field: str(getattr(item, field, None)) for field in allocation_fields}
            for item in sorted(allocations, key=lambda item: item.user_id)
        ],
    }
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


async def _build_run(session, user, company, payload: RunPreviewIn, *, commit: bool):
    batch = await session.get(PayrollBatch, payload.batch_id)
    if not batch or batch.company_id != company.id:
        raise NotFoundError("Batch not found")

    if payload.pay_period_end < payload.pay_period_start:
        raise ConflictError("pay_period_end before pay_period_start")

    active_members = [member for member in batch.members or [] if member.is_active]
    if not active_members:
        raise ConflictError("The pay group has no active employees")

    if payload.use_effective_pf_rules:
        start, end = payload.pay_period_start, payload.pay_period_end
        if payload.payroll_type != "Monthly" or start.day != 1 or end != date(start.year, start.month, calendar.monthrange(start.year, start.month)[1]):
            raise ConflictError("Effective PF rules currently support full calendar-month payroll only")
        if any(member.joined_on and member.joined_on > start for member in active_members):
            raise ConflictError("Effective PF rules do not yet support mid-period pay-group joins")
        if len({member.user_id for member in active_members}) != len(active_members):
            raise ConflictError("The pay group contains duplicate employees")

    if commit:
        dup = await session.execute(
            select(PayrollRun).where(
                PayrollRun.company_id == company.id,
                PayrollRun.batch_id == batch.id,
                PayrollRun.pay_period_start == payload.pay_period_start,
                PayrollRun.pay_period_end == payload.pay_period_end,
                PayrollRun.status.in_(["Processing", "Review", "Completed", "Paid"]),
            )
        )
        if dup.scalars().first():
            raise ConflictError("A payroll run already exists for this batch and period")

    settings = await _settings(session, company.id)
    engine = PayrollEngine(session, company.id, settings)

    member_ids = [member.user_id for member in active_members]
    rule = None
    policies = {}
    if payload.use_effective_pf_rules:
        rule, policies = await _effective_pf_policies(
            session, company.id, member_ids, payload.pay_period_start, payload.pay_period_end,
        )
    adj_res = await session.execute(
        select(PayrollAdjustment).where(
            PayrollAdjustment.company_id == company.id,
            PayrollAdjustment.user_id.in_(member_ids),
            PayrollAdjustment.status == "pending",
            PayrollAdjustment.effective_date <= payload.pay_period_end,
        )
    )
    adjustments = list(adj_res.scalars().all())

    loan_res = await session.execute(
        select(LoanAdvance).where(
            LoanAdvance.company_id == company.id, LoanAdvance.status == "active",
        )
    )
    loans = list(loan_res.scalars().all())

    run = PayrollRun(
        company_id=company.id, batch_id=batch.id,
        pay_period_start=payload.pay_period_start,
        pay_period_end=payload.pay_period_end,
        payroll_type=payload.payroll_type or "Monthly",
        status="Draft" if not commit else "Processing",
        started_by_id=getattr(user, "id", None),
        notes=getattr(payload, "notes", None),
    )
    session.add(run)
    await session.flush()

    allocations = []
    for member in active_members:
        policy = policies[member.user_id][2] if rule else None
        try:
            slip = await engine.build_payslip(
                member=member,
                run_start=payload.pay_period_start,
                run_end=payload.pay_period_end,
                adjustments=adjustments,
                loans=loans,
                pf_policy=policy,
            )
            if rule and policy:
                membership, uan, _ = policies[member.user_id]
                wages, eps_wages, employee, epf, eps = policy.calculate(Decimal(slip.basic))
                allocation = PFRunAllocation(
                    company_id=company.id, payroll_run_id=run.id, user_id=member.user_id,
                    rule_id=rule.id, membership_id=membership.id, uan=uan,
                    pf_wages=wages, eps_wages=eps_wages, employee_pf=employee,
                    employer_epf=epf, employer_eps=eps,
                )
                session.add(allocation)
                allocations.append(allocation)
        except ValueError as exc:
            raise ConflictError(f"Employee #{member.user_id}: {exc}") from exc
        slip.payroll_run_id = run.id
        session.add(slip)

    await session.flush()
    await session.refresh(run, ["payslips"])
    compute_run_totals(run)

    if commit:
        if payload.use_effective_pf_rules and (
            getattr(payload, "preview_fingerprint", None) != _payroll_preview_fingerprint(run, run.payslips, allocations)
        ):
            raise ConflictError("Payroll changed since preview; preview it again before creating the run")
        for a in adjustments:
            a.status = "applied"
            a.applied_run_id = run.id
        batch.last_payroll_run_at = datetime.utcnow()
        run.status = "Review"
        _log(session, user, company.id, "run.create",
             f"Created payroll run #{run.id} — {run.total_employees} payslips",
             "PayrollRun", run.id)
        await session.commit()
        await session.refresh(run)

    return run, list(run.payslips), allocations


@router.post("/runs/preview")
async def preview_run(
    payload: RunPreviewIn, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can preview payroll")
    try:
        run, slips, allocations = await _build_run(session, current_user, company, payload, commit=False)
        with session.no_autoflush:
            name_result = await session.execute(
                select(User.id, User.name).where(
                    User.id.in_({slip.user_id for slip in slips})
                )
            )
        user_names = dict(name_result.all())
        return {
            "pay_period_start": run.pay_period_start,
            "pay_period_end": run.pay_period_end,
            "total_employees": run.total_employees,
            "total_gross": float(run.total_gross),
            "total_deductions": float(run.total_deductions),
            "total_net": float(run.total_net),
            "total_tds": float(run.total_tds),
            "total_pf": float(run.total_pf),
            "total_esi": float(run.total_esi),
            "total_pt": float(run.total_pt),
            "statutory_warning": (
                "PF uses saved rules and membership with basic wages only. EPS and PF amounts "
                "are estimates rounded to two decimals, not ECR amounts. Verify wage eligibility "
                "and statutory rounding before finalizing."
            ) if payload.use_effective_pf_rules else (
                "PF uses current company settings, not effective-dated rules or employee "
                "membership. EPS allocation is not calculated. Review the applicable "
                "ceiling and transition rules before finalizing."
            ),
            "payslips": [
                {
                    "user_id": s.user_id,
                    "name": user_names.get(s.user_id),
                    "gross": float(s.gross), "net": float(s.net_amount),
                    "deductions": float(s.total_deductions),
                }
                for s in slips
            ],
            "pf_allocations": [PFRunAllocationRead.model_validate(a).model_dump(mode="json") for a in allocations],
            "preview_fingerprint": _payroll_preview_fingerprint(run, slips, allocations) if payload.use_effective_pf_rules else None,
        }
    finally:
        await session.rollback()


@router.post("/runs", response_model=RunRead, status_code=status.HTTP_201_CREATED)
async def create_run(
    payload: RunCreateIn, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can start payroll")
    run, _, _ = await _build_run(session, current_user, company, payload, commit=True)
    return run


@router.post("/runs/{rid}/finalize", response_model=RunRead)
async def finalize_run(
    rid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can finalize payroll")
    r = await session.get(PayrollRun, rid)
    if not r or r.company_id != company.id:
        raise NotFoundError("Run not found")
    if r.status not in ("Review", "Processing", "Draft"):
        raise ConflictError(f"Cannot finalize a {r.status} run")
    r.status = "Completed"
    r.completed_at = datetime.utcnow()
    await session.refresh(r, ["payslips"])
    for p in r.payslips or []:
        p.status = "Finalized"
    compute_run_totals(r)
    _log(session, current_user, company.id, "run.finalize", f"Finalized run #{r.id}", "PayrollRun", r.id)
    await session.commit()
    await session.refresh(r)
    return r


@router.post("/runs/{rid}/void", response_model=RunRead)
async def void_run(
    rid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can void payroll")
    r = await session.get(PayrollRun, rid)
    if not r or r.company_id != company.id:
        raise NotFoundError("Run not found")
    if r.status in ("Completed", "Paid"):
        raise ConflictError("Cannot void a completed run")
    adjustments = (await session.execute(
        select(PayrollAdjustment).where(
            PayrollAdjustment.company_id == company.id,
            PayrollAdjustment.applied_run_id == r.id,
            PayrollAdjustment.status == "applied",
        )
    )).scalars().all()
    for adjustment in adjustments:
        adjustment.status = "pending"
        adjustment.applied_run_id = None
    r.status = "Voided"
    _log(session, current_user, company.id, "run.void", f"Voided run #{r.id}", "PayrollRun", r.id)
    await session.commit()
    await session.refresh(r)
    return r


@router.get("/runs/{rid}/payslips", response_model=list[PayslipRead])
async def list_run_payslips(
    rid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    stmt = select(Payslip).where(
        Payslip.payroll_run_id == rid, Payslip.company_id == company.id,
    )
    if not _is_hr(current_user):
        stmt = stmt.where(
            Payslip.user_id == current_user.id,
            Payslip.status.in_(("Finalized", "Paid")),
        )
    res = await session.execute(stmt)
    return await _with_employee_org_details(
        res.scalars().all(), session, company.id
    )


# ─────────────────────────── PF / UAN accounts ───────────────────
async def _pf_rows(session, company_id: int, user_ids: list[int] | None = None):
    users_stmt = select(User).where(User.company_id == company_id).order_by(User.name)
    if user_ids is not None:
        users_stmt = users_stmt.where(User.id.in_(user_ids))
    users = (await session.execute(users_stmt)).scalars().all()
    ids = [u.id for u in users]
    if not ids:
        return []

    accounts = {
        a.user_id: a for a in (await session.execute(
            select(EmployeePFAccount).where(
                EmployeePFAccount.company_id == company_id,
                EmployeePFAccount.user_id.in_(ids),
            )
        )).scalars().all()
    }
    totals = (await session.execute(
            select(
                Payslip.user_id,
                PayrollRun.pay_period_start,
                PayrollRun.pay_period_end,
                func.coalesce(func.sum(Payslip.pf_employee), 0).label("emp"),
                func.coalesce(func.sum(Payslip.pf_employer), 0).label("er"),
            )
            .join(PayrollRun, (PayrollRun.id == Payslip.payroll_run_id)
                  & (PayrollRun.company_id == Payslip.company_id))
            .where(
                Payslip.company_id == company_id,
                Payslip.user_id.in_(ids),
                Payslip.status.in_(("Finalized", "Paid")),
            )
            .group_by(Payslip.user_id, PayrollRun.pay_period_start, PayrollRun.pay_period_end)
        )).all()
    totals_by_user = {}
    for row in totals:
        totals_by_user.setdefault(row.user_id, []).append(row)

    rows = []
    for u in users:
        acc = accounts.get(u.id)
        opening = Decimal(acc.opening_balance or 0) if acc else Decimal("0")
        as_of = acc.opening_balance_as_of if acc else None
        emp = er = Decimal("0")
        warning = None
        if opening and not as_of:
            warning = "Opening balance needs an as-of date before the total can be calculated."
        for period in totals_by_user.get(u.id, []):
            if as_of and period.pay_period_start <= as_of < period.pay_period_end:
                warning = "The as-of date falls within a payroll period; choose a period end date."
                continue
            if as_of and period.pay_period_end <= as_of:
                continue
            emp += Decimal(period.emp)
            er += Decimal(period.er)
        rows.append(PFAccountRead(
            user_id=u.id, name=u.name, employee_id=u.employee_id,
            uan=acc.uan if acc else None,
            pf_account_number=acc.pf_account_number if acc else None,
            opening_balance=opening,
            opening_balance_as_of=as_of,
            employee_contribution=emp,
            employer_contribution=er,
            total_balance=None if warning else opening + emp + er,
            balance_warning=warning,
        ))
    return rows


@router.get("/pf-accounts", response_model=list[PFAccountRead])
async def list_pf_accounts(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR")
    return await _pf_rows(session, company.id)


@router.get("/pf-accounts/me", response_model=PFAccountRead | None)
async def my_pf_account(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    rows = await _pf_rows(session, company.id, [current_user.id])
    return rows[0] if rows else None


@router.put("/pf-accounts/{user_id}", response_model=PFAccountRead)
async def upsert_pf_account(
    user_id: int, payload: PFAccountUpsert,
    session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR")
    target = await session.get(User, user_id)
    if not target or target.company_id != company.id:
        raise NotFoundError("Employee not found")

    acc = (await session.execute(
        select(EmployeePFAccount).where(
            EmployeePFAccount.company_id == company.id,
            EmployeePFAccount.user_id == user_id,
        )
    )).scalar_one_or_none()
    if not acc:
        acc = EmployeePFAccount(company_id=company.id, user_id=user_id)
        session.add(acc)
    acc.uan = payload.uan
    acc.pf_account_number = payload.pf_account_number
    acc.opening_balance = Decimal(str(payload.opening_balance))
    acc.opening_balance_as_of = payload.opening_balance_as_of
    _log(session, current_user, company.id, "pf_account.saved",
         f"Updated PF/UAN details for {target.name}", "pf_account", user_id)
    await session.commit()
    return (await _pf_rows(session, company.id, [user_id]))[0]


# ─────────────────────────── Payslips ────────────────────────────
@router.get("/payslips", response_model=list[PayslipRead])
async def list_payslips(
    session: DbSession, current_user: CurrentUser, company: CurrentCompany,
    user_id: int | None = None, year: int | None = None,
):
    stmt = (
        select(Payslip).where(Payslip.company_id == company.id)
        .order_by(Payslip.created_at.desc()).limit(1000)
    )
    if not _is_hr(current_user):
        stmt = stmt.where(
            Payslip.user_id == current_user.id,
            Payslip.status.in_(("Finalized", "Paid")),
        )
    elif user_id:
        stmt = stmt.where(Payslip.user_id == user_id)
    if year:
        stmt = stmt.where(
            Payslip.created_at >= date(year, 1, 1),
            Payslip.created_at < date(year + 1, 1, 1),
        )
    res = await session.execute(stmt)
    return await _with_employee_org_details(
        res.scalars().all(), session, company.id
    )


@router.get("/payslips/{pid}", response_model=PayslipRead)
async def get_payslip(
    pid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    p = await session.get(Payslip, pid)
    if not p or p.company_id != company.id:
        raise NotFoundError("Payslip not found")
    if not _is_hr(current_user) and (
        p.user_id != current_user.id or p.status not in ("Finalized", "Paid")
    ):
        raise ForbiddenError("Not allowed")
    return (await _with_employee_org_details([p], session, company.id))[0]


@router.post("/payslips/{pid}/mark-paid", response_model=PayslipRead)
async def mark_paid(
    pid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
    reference: str | None = None,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR")
    p = await session.get(Payslip, pid)
    if not p or p.company_id != company.id:
        raise NotFoundError("Payslip not found")
    if p.status != "Finalized":
        raise ConflictError("Only finalized payslips can be marked as paid")
    p.status = "Paid"
    p.paid_at = datetime.utcnow()
    p.payment_reference = reference
    await session.commit()
    await session.refresh(p)
    return (await _with_employee_org_details([p], session, company.id))[0]


# ─────────────────────────── Adjustments ─────────────────────────
@router.get("/adjustments")
async def list_adjustments(session: DbSession, current_user: CurrentUser, company: CurrentCompany):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can view payroll adjustments")
    res = await session.execute(
        select(PayrollAdjustment)
        .where(PayrollAdjustment.company_id == company.id)
        .order_by(PayrollAdjustment.created_at.desc())
        .limit(500)
    )
    return [
        {
            "id": a.id, "user_id": a.user_id, "kind": a.kind,
            "amount": float(a.amount or 0), "note": a.note,
            "effective_date": a.effective_date, "status": a.status,
            "name": a.user.name if a.user else None,
        }
        for a in res.scalars().all()
    ]


@router.post("/adjustments", response_model=AdjustmentRead, status_code=status.HTTP_201_CREATED)
async def create_adjustment(
    payload: AdjustmentCreate, session: DbSession,
    current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR")
    target = await session.get(User, payload.user_id)
    if not target or target.company_id != company.id:
        raise NotFoundError("Employee not found")
    a = PayrollAdjustment(
        company_id=company.id, user_id=payload.user_id, kind=payload.kind,
        amount=payload.amount, note=payload.note,
        effective_date=payload.effective_date or date.today(),
        created_by_id=current_user.id, status="pending",
    )
    session.add(a)
    await session.commit()
    await session.refresh(a)
    return {
        "id": a.id, "user_id": a.user_id, "kind": a.kind,
        "amount": float(a.amount), "note": a.note,
        "effective_date": a.effective_date, "status": a.status,
        "name": target.name,
    }


@router.delete("/adjustments/{aid}")
async def cancel_adjustment(
    aid: int, session: DbSession, current_user: CurrentUser, company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR")
    a = await session.get(PayrollAdjustment, aid)
    if not a or a.company_id != company.id:
        raise NotFoundError("Adjustment not found")
    a.status = "cancelled"
    await session.commit()
    return {"success": True}


# ─────────────────────────── Dashboard ───────────────────────────
@router.get("/dashboard")
async def dashboard(session: DbSession, _: CurrentUser, company: CurrentCompany):
    res = await session.execute(
        select(Payslip)
        .where(Payslip.company_id == company.id)
        .order_by(Payslip.created_at.desc())
        .limit(1000)
    )
    slips = list(res.scalars().all())
    D = Decimal

    def s(fn):
        return float(sum((fn(x) for x in slips), start=D("0")))

    return {
        "payDetails": {
            "gross": s(lambda x: x.gross or 0),
            "netPay": s(lambda x: x.net_amount or 0),
            "tds": s(lambda x: (x.income_tax or 0) + (x.surcharge or 0) + (x.cess or 0)),
            "pt": s(lambda x: x.professional_tax or 0),
        },
        "pfEsi": {
            "epf": s(lambda x: x.pf_employee or 0),
            "eesi": s(lambda x: x.esi_employee or 0),
            "erPf": s(lambda x: x.pf_employer or 0),
            "erEsi": s(lambda x: x.esi_employer or 0),
        },
        "employeeDeduction": {
            "pf": s(lambda x: x.pf_employee or 0),
            "pt": s(lambda x: x.professional_tax or 0),
            "esi": s(lambda x: x.esi_employee or 0),
        },
        "employerDeduction": {
            "pf": s(lambda x: x.pf_employer or 0),
            "esi": s(lambda x: x.esi_employer or 0),
        },
    }


@router.get("/activities")
async def list_activities(
    session: DbSession, _: CurrentUser, company: CurrentCompany, limit: int = 50,
):
    res = await session.execute(
        select(PayrollActivity)
        .where(PayrollActivity.company_id == company.id)
        .order_by(PayrollActivity.created_at.desc())
        .limit(max(1, min(limit, 200)))
    )
    return [
        {
            "id": a.id, "action": a.action, "description": a.description,
            "createdAt": a.created_at,
            "user": (
                {"id": a.user.id, "name": a.user.name, "email": a.user.email}
                if a.user else None
            ),
        }
        for a in res.scalars().all()
    ]
