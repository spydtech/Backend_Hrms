# from fastapi import APIRouter, Query, status
# from app.api.deps import DbSession, PlatformServiceDep, SuperAdmin
# from app.models.billing import InvoiceStatus
# from app.schemas.common import SuccessResponse
# from app.schemas.platform import (
#     CompanyCreate, CompanyRead, CompanyUpdate, InvoiceRead, PaymentCreate, PaymentRead,
#     PlatformStats, PlanCreate, PlanRead, PlanUpdate, SubscriptionAssign, SubscriptionRead, SubscriptionUpdate
# )

# router = APIRouter(prefix="/platform", tags=["platform-super-admin"])

# @router.get("/companies", response_model=SuccessResponse[dict])
# async def list_companies(_: SuperAdmin, service: PlatformServiceDep, q: str | None = None, active: bool | None = None, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
#     rows, total = await service.list_companies(q, active, page, size)
#     return SuccessResponse(data={"items": [CompanyRead.model_validate(c).model_dump() for c in rows], "total": total, "page": page, "size": size})

# @router.post("/companies", response_model=SuccessResponse[CompanyRead], status_code=status.HTTP_201_CREATED)
# async def create_company(data: CompanyCreate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     company = await service.create_company(data.model_dump(), actor.id)
#     await session.commit()
#     await session.refresh(company)
#     return SuccessResponse(data=CompanyRead.model_validate(company), message="Company created")

# @router.get("/companies/{company_id}", response_model=SuccessResponse[dict])
# async def get_company(company_id: int, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     from app.models.company import Company
#     from app.exceptions import NotFoundError
#     company = await session.get(Company, company_id)
#     if not company: raise NotFoundError("Company not found")
#     data = {"company": CompanyRead.model_validate(company).model_dump()}
#     if company.subscription:
#         data["subscription"] = SubscriptionRead.model_validate(company.subscription).model_dump()
#     return SuccessResponse(data=data)

# @router.put("/companies/{company_id}", response_model=SuccessResponse[CompanyRead])
# async def update_company(company_id: int, data: CompanyUpdate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     company = await service.update_company(company_id, data.model_dump(exclude_unset=True), actor.id)
#     await session.commit()
#     await session.refresh(company)
#     return SuccessResponse(data=CompanyRead.model_validate(company), message="Company updated")

# @router.get("/plans", response_model=SuccessResponse[list[PlanRead]])
# async def list_plans(_: SuperAdmin, service: PlatformServiceDep):
#     return SuccessResponse(data=await service.list_plans())

# @router.post("/plans", response_model=SuccessResponse[PlanRead], status_code=status.HTTP_201_CREATED)
# async def create_plan(data: PlanCreate, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     plan = await service.create_plan(data.model_dump())
#     await session.commit()
#     await session.refresh(plan)
#     return SuccessResponse(data=PlanRead.model_validate(plan))

# @router.put("/plans/{plan_id}", response_model=SuccessResponse[PlanRead])
# async def update_plan(plan_id: int, data: PlanUpdate, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     plan = await service.update_plan(plan_id, data.model_dump(exclude_unset=True))
#     await session.commit()
#     await session.refresh(plan)
#     return SuccessResponse(data=PlanRead.model_validate(plan))

# @router.post("/companies/{company_id}/subscription", response_model=SuccessResponse[SubscriptionRead])
# async def assign_subscription(company_id: int, data: SubscriptionAssign, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     sub = await service.assign_subscription(company_id, data.model_dump(), actor.id)
#     await session.commit()
#     await session.refresh(sub)
#     return SuccessResponse(data=SubscriptionRead.model_validate(sub))

# @router.put("/companies/{company_id}/subscription", response_model=SuccessResponse[SubscriptionRead])
# async def update_subscription(company_id: int, data: SubscriptionUpdate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     sub = await service.update_subscription(company_id, data.model_dump(exclude_unset=True), actor.id)
#     await session.commit()
#     await session.refresh(sub)
#     return SuccessResponse(data=SubscriptionRead.model_validate(sub))

# @router.get("/invoices", response_model=SuccessResponse[dict])
# async def list_invoices(_: SuperAdmin, service: PlatformServiceDep, company_id: int | None = None, inv_status: InvoiceStatus | None = Query(None, alias="status"), page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
#     rows, total = await service.list_invoices(company_id, inv_status, page, size)
#     return SuccessResponse(data={"items": [InvoiceRead.model_validate(i).model_dump() for i in rows], "total": total, "page": page, "size": size})

# @router.post("/companies/{company_id}/invoices", response_model=SuccessResponse[InvoiceRead], status_code=status.HTTP_201_CREATED)
# async def generate_invoice(company_id: int, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     inv = await service.generate_invoice(company_id, actor.id)
#     await session.commit()
#     await session.refresh(inv)
#     return SuccessResponse(data=InvoiceRead.model_validate(inv))

# @router.post("/payments", response_model=SuccessResponse[PaymentRead], status_code=status.HTTP_201_CREATED)
# async def record_payment(data: PaymentCreate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     pay = await service.record_payment(data.model_dump(), actor.id)
#     await session.commit()
#     await session.refresh(pay)
#     return SuccessResponse(data=PaymentRead.model_validate(pay))

# @router.get("/payments", response_model=SuccessResponse[dict])
# async def list_payments(_: SuperAdmin, service: PlatformServiceDep, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
#     rows, total = await service.list_payments(page, size)
#     return SuccessResponse(data={"items": [PaymentRead.model_validate(p).model_dump() for p in rows], "total": total, "page": page, "size": size})

# @router.get("/stats", response_model=SuccessResponse[PlatformStats])
# async def get_stats(_: SuperAdmin, service: PlatformServiceDep):
#     return SuccessResponse(data=PlatformStats(**await service.stats()))





# from fastapi import APIRouter, Query, status
# from app.api.deps import DbSession, PlatformServiceDep, SuperAdmin
# from app.models.billing import InvoiceStatus
# from app.schemas.common import SuccessResponse
# from app.schemas.platform import (
#     CompanyCreate, CompanyRead, CompanyUpdate, InvoiceRead, PaymentCreate, PaymentRead,
#     PlatformStats, PlanCreate, PlanRead, PlanUpdate, SubscriptionAssign, SubscriptionRead, SubscriptionUpdate
# )

# router = APIRouter(prefix="/platform", tags=["platform-super-admin"])

# @router.get("/companies", response_model=SuccessResponse[dict])
# async def list_companies(_: SuperAdmin, service: PlatformServiceDep, q: str | None = None, active: bool | None = None, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
#     rows, total = await service.list_companies(q, active, page, size)
#     return SuccessResponse(data={"items": [CompanyRead.model_validate(c).model_dump() for c in rows], "total": total, "page": page, "size": size})

# @router.post("/companies", response_model=SuccessResponse[dict], status_code=status.HTTP_201_CREATED)
# async def create_company(data: CompanyCreate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     # ✅ Unpack the tuple
#     company, password_used = await service.create_company(data.model_dump(), actor.id)
#     await session.commit()
#     await session.refresh(company)
    
#     return SuccessResponse(
#         data={
#             "company": CompanyRead.model_validate(company).model_dump(),
#             "password": password_used  # ✅ Return the password to show in UI
#         }, 
#         message="Company created"
#     )

# @router.get("/companies/{company_id}", response_model=SuccessResponse[dict])
# async def get_company(company_id: int, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     from app.models.company import Company
#     from app.exceptions import NotFoundError
#     company = await session.get(Company, company_id)
#     if not company: raise NotFoundError("Company not found")
#     data = {"company": CompanyRead.model_validate(company).model_dump()}
#     if company.subscription:
#         data["subscription"] = SubscriptionRead.model_validate(company.subscription).model_dump()
#     return SuccessResponse(data=data)

# @router.put("/companies/{company_id}", response_model=SuccessResponse[CompanyRead])
# async def update_company(company_id: int, data: CompanyUpdate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     company = await service.update_company(company_id, data.model_dump(exclude_unset=True), actor.id)
#     await session.commit()
#     await session.refresh(company)
#     return SuccessResponse(data=CompanyRead.model_validate(company), message="Company updated")

# @router.get("/plans", response_model=SuccessResponse[list[PlanRead]])
# async def list_plans(_: SuperAdmin, service: PlatformServiceDep):
#     return SuccessResponse(data=await service.list_plans())

# @router.post("/plans", response_model=SuccessResponse[PlanRead], status_code=status.HTTP_201_CREATED)
# async def create_plan(data: PlanCreate, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     plan = await service.create_plan(data.model_dump())
#     await session.commit()
#     await session.refresh(plan)
#     return SuccessResponse(data=PlanRead.model_validate(plan))

# @router.put("/plans/{plan_id}", response_model=SuccessResponse[PlanRead])
# async def update_plan(plan_id: int, data: PlanUpdate, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     plan = await service.update_plan(plan_id, data.model_dump(exclude_unset=True))
#     await session.commit()
#     await session.refresh(plan)
#     return SuccessResponse(data=PlanRead.model_validate(plan))

# @router.post("/companies/{company_id}/subscription", response_model=SuccessResponse[SubscriptionRead])
# async def assign_subscription(company_id: int, data: SubscriptionAssign, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     sub = await service.assign_subscription(company_id, data.model_dump(), actor.id)
#     await session.commit()
#     await session.refresh(sub)
#     return SuccessResponse(data=SubscriptionRead.model_validate(sub))

# @router.put("/companies/{company_id}/subscription", response_model=SuccessResponse[SubscriptionRead])
# async def update_subscription(company_id: int, data: SubscriptionUpdate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     sub = await service.update_subscription(company_id, data.model_dump(exclude_unset=True), actor.id)
#     await session.commit()
#     await session.refresh(sub)
#     return SuccessResponse(data=SubscriptionRead.model_validate(sub))

# @router.get("/invoices", response_model=SuccessResponse[dict])
# async def list_invoices(_: SuperAdmin, service: PlatformServiceDep, company_id: int | None = None, inv_status: InvoiceStatus | None = Query(None, alias="status"), page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
#     rows, total = await service.list_invoices(company_id, inv_status, page, size)
#     return SuccessResponse(data={"items": [InvoiceRead.model_validate(i).model_dump() for i in rows], "total": total, "page": page, "size": size})

# @router.post("/companies/{company_id}/invoices", response_model=SuccessResponse[InvoiceRead], status_code=status.HTTP_201_CREATED)
# async def generate_invoice(company_id: int, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     inv = await service.generate_invoice(company_id, actor.id)
#     await session.commit()
#     await session.refresh(inv)
#     return SuccessResponse(data=InvoiceRead.model_validate(inv))

# @router.post("/payments", response_model=SuccessResponse[PaymentRead], status_code=status.HTTP_201_CREATED)
# async def record_payment(data: PaymentCreate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     pay = await service.record_payment(data.model_dump(), actor.id)
#     await session.commit()
#     await session.refresh(pay)
#     return SuccessResponse(data=PaymentRead.model_validate(pay))

# @router.get("/payments", response_model=SuccessResponse[dict])
# async def list_payments(_: SuperAdmin, service: PlatformServiceDep, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
#     rows, total = await service.list_payments(page, size)
#     return SuccessResponse(data={"items": [PaymentRead.model_validate(p).model_dump() for p in rows], "total": total, "page": page, "size": size})

# @router.get("/stats", response_model=SuccessResponse[PlatformStats])
# async def get_stats(_: SuperAdmin, service: PlatformServiceDep):
#     return SuccessResponse(data=PlatformStats(**await service.stats()))







# from fastapi import APIRouter, Query, status
# from app.api.deps import DbSession, PlatformServiceDep, SuperAdmin
# from app.models.billing import InvoiceStatus
# from app.schemas.common import SuccessResponse
# from app.schemas.platform import (
#     CompanyCreate, CompanyRead, CompanyUpdate, InvoiceRead, PaymentCreate, PaymentRead,
#     PlatformStats, PlanCreate, PlanRead, PlanUpdate, SubscriptionAssign, SubscriptionRead, SubscriptionUpdate
# )

# router = APIRouter(prefix="/platform", tags=["platform-super-admin"])

# @router.get("/companies", response_model=SuccessResponse[dict])
# async def list_companies(_: SuperAdmin, service: PlatformServiceDep, q: str | None = None, active: bool | None = None, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
#     rows, total = await service.list_companies(q, active, page, size)
#     return SuccessResponse(data={"items": [CompanyRead.model_validate(c).model_dump() for c in rows], "total": total, "page": page, "size": size})

# @router.post("/companies", response_model=SuccessResponse[dict], status_code=status.HTTP_201_CREATED)
# async def create_company(data: CompanyCreate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     # ✅ Returns company + credentials dict
#     company, credentials = await service.create_company(data.model_dump(), actor.id)
#     await session.commit()
#     await session.refresh(company)
    
#     return SuccessResponse(
#         data={
#             "company": CompanyRead.model_validate(company).model_dump(),
#             "credentials": credentials  
#         }, 
#         message="Company created"
#     )

# @router.get("/companies/{company_id}", response_model=SuccessResponse[dict])
# async def get_company(company_id: int, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     from app.models.company import Company
#     from app.exceptions import NotFoundError
#     company = await session.get(Company, company_id)
#     if not company: raise NotFoundError("Company not found")
#     data = {"company": CompanyRead.model_validate(company).model_dump()}
#     if company.subscription:
#         data["subscription"] = SubscriptionRead.model_validate(company.subscription).model_dump()
#     return SuccessResponse(data=data)

# @router.put("/companies/{company_id}", response_model=SuccessResponse[CompanyRead])
# async def update_company(company_id: int, data: CompanyUpdate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     company = await service.update_company(company_id, data.model_dump(exclude_unset=True), actor.id)
#     await session.commit()
#     await session.refresh(company)
#     return SuccessResponse(data=CompanyRead.model_validate(company), message="Company updated")

# @router.get("/plans", response_model=SuccessResponse[list[PlanRead]])
# async def list_plans(_: SuperAdmin, service: PlatformServiceDep):
#     return SuccessResponse(data=await service.list_plans())

# @router.post("/plans", response_model=SuccessResponse[PlanRead], status_code=status.HTTP_201_CREATED)
# async def create_plan(data: PlanCreate, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     plan = await service.create_plan(data.model_dump())
#     await session.commit()
#     await session.refresh(plan)
#     return SuccessResponse(data=PlanRead.model_validate(plan))

# @router.put("/plans/{plan_id}", response_model=SuccessResponse[PlanRead])
# async def update_plan(plan_id: int, data: PlanUpdate, _: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     plan = await service.update_plan(plan_id, data.model_dump(exclude_unset=True))
#     await session.commit()
#     await session.refresh(plan)
#     return SuccessResponse(data=PlanRead.model_validate(plan))

# @router.post("/companies/{company_id}/subscription", response_model=SuccessResponse[SubscriptionRead])
# async def assign_subscription(company_id: int, data: SubscriptionAssign, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     sub = await service.assign_subscription(company_id, data.model_dump(), actor.id)
#     await session.commit()
#     await session.refresh(sub)
#     return SuccessResponse(data=SubscriptionRead.model_validate(sub))

# @router.put("/companies/{company_id}/subscription", response_model=SuccessResponse[SubscriptionRead])
# async def update_subscription(company_id: int, data: SubscriptionUpdate, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     sub = await service.update_subscription(company_id, data.model_dump(exclude_unset=True), actor.id)
#     await session.commit()
#     await session.refresh(sub)
#     return SuccessResponse(data=SubscriptionRead.model_validate(sub))

# # @router.get("/invoices", response_model=SuccessResponse[dict])
# # async def list_invoices(_: SuperAdmin, service: PlatformServiceDep, company_id: int | None = None, inv_status: InvoiceStatus | None = Query(None, alias="status"), page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
# #     rows, total = await service.list_invoices(company_id, inv_status, page, size)
# #     return SuccessResponse(data={"items": [InvoiceRead.model_validate(i).model_dump() for i in rows], "total": total, "page": page, "size": size})

# @router.post("/companies/{company_id}/invoices", response_model=SuccessResponse[InvoiceRead], status_code=status.HTTP_201_CREATED)
# async def generate_invoice(company_id: int, actor: SuperAdmin, service: PlatformServiceDep, session: DbSession):
#     inv = await service.generate_invoice(company_id, actor.id)
#     await session.commit()
#     await session.refresh(inv)
#     return SuccessResponse(data=InvoiceRead.model_validate(inv))

# @router.get("/payments")
# async def list_payments(
#     session: DbSession, _: SuperAdmin,
#     page: int = 1, size: int = 50,
# ):
#     rows = (
#         await session.execute(
#             select(Payment).order_by(Payment.created_at.desc())
#             .offset((page - 1) * size).limit(size)
#         )
#     ).scalars().all()
#     return {
#         "items": [
#             {
#                 "id": p.id,
#                 "company_id": p.company_id,
#                 "invoice_id": p.invoice_id,
#                 "amount": float(p.amount),
#                 "currency": p.currency,
#                 "method": p.method,
#                 "status": p.status.value if hasattr(p.status, "value") else p.status,
#                 "reference": p.reference,
#                 "created_at": p.created_at,
#             }
#             for p in rows
#         ]
#     }


# @router.get("/invoices")
# async def list_invoices(
#     session: DbSession, _: SuperAdmin,
#     company_id: int | None = Query(None),
#     status: str | None = Query(None),
#     page: int = 1, size: int = 50,
# ):
#     stmt = select(Invoice)
#     if company_id:
#         stmt = stmt.where(Invoice.company_id == company_id)
#     if status:
#         stmt = stmt.where(Invoice.status == status)
#     stmt = stmt.order_by(Invoice.created_at.desc()).offset((page - 1) * size).limit(size)
#     rows = (await session.execute(stmt)).scalars().all()
#     return {
#         "items": [
#             {
#                 "id": i.id,
#                 "number": i.number,
#                 "company_id": i.company_id,
#                 "status": i.status.value if hasattr(i.status, "value") else i.status,
#                 "currency": i.currency,
#                 "total": float(i.total),
#                 "amount_paid": float(i.amount_paid),
#                 "issued_at": i.issued_at,
#                 "due_at": i.due_at,
#             }
#             for i in rows
#         ]
#     }
# @router.get("/payments", response_model=SuccessResponse[dict])
# async def list_payments(_: SuperAdmin, service: PlatformServiceDep, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
#     rows, total = await service.list_payments(page, size)
#     return SuccessResponse(data={"items": [PaymentRead.model_validate(p).model_dump() for p in rows], "total": total, "page": page, "size": size})

# @router.get("/stats", response_model=SuccessResponse[PlatformStats])
# async def get_stats(_: SuperAdmin, service: PlatformServiceDep):
#     return SuccessResponse(data=PlatformStats(**await service.stats()))



# # app/api/v1/endpoints/platform.py
# from __future__ import annotations

# from fastapi import APIRouter

# from app.api.deps import (
#     CurrentCompany,
#     CurrentUser,
#     DbSession,
#     PlatformServiceDep,
#     SuperAdmin,
# )
# from app.exceptions import ForbiddenError
# from app.schemas.platform import (
#     AssignSubscriptionRequest,
#     CompanyListOut,
#     CompanyWithSubscriptionOut,
#     CreateCompanyRequest,
#     RecordPaymentRequest,
#     UpdateCompanyRequest,
#     UpdateSubscriptionRequest,
# )

# router = APIRouter(prefix="/platform", tags=["Platform"])


# @router.get("/stats")
# async def get_stats(_: SuperAdmin, svc: PlatformServiceDep):
#     return await svc.stats()


# @router.get("/companies", response_model=CompanyListOut)
# async def list_companies(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     q: str | None = None,
#     page: int = 1,
#     size: int = 50,
# ):
#     result = await svc.list_companies(q=q, page=page, size=size)
#     return {
#         "items": result["items"],
#         "page": result["page"],
#         "size": result["size"],
#         "total": result.get("total", 0),
#     }


# @router.post("/companies")
# async def create_company(
#     payload: CreateCompanyRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     result = await svc.create_company(payload.model_dump(exclude_unset=True))
#     await session.commit()
#     return {
#         "data": {
#             "company": result["company"],
#             "credentials": result["credentials"],
#         }
#     }


# @router.get("/companies/{company_id}", response_model=dict)
# async def get_company(company_id: int, _: SuperAdmin, svc: PlatformServiceDep):
#     result = await svc.get_company(company_id)
#     return {
#         "data": {
#             "company": CompanyWithSubscriptionOut.model_validate(
#                 result["company"]
#             ).model_dump(mode="json"),
#             "subscription": (
#                 CompanyWithSubscriptionOut.model_validate(
#                     result["company"]
#                 ).subscription.model_dump(mode="json")
#                 if result.get("subscription")
#                 else None
#             ),
#         }
#     }


# @router.put("/companies/{company_id}")
# async def update_company(
#     company_id: int,
#     payload: UpdateCompanyRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     company = await svc.update_company(company_id, payload.model_dump(exclude_unset=True))
#     await session.commit()
#     return {"data": company}


# @router.post("/companies/{company_id}/subscription")
# async def assign_subscription(
#     company_id: int,
#     payload: AssignSubscriptionRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     if not payload.trial:
#         raise ForbiddenError(
#             "Paid subscriptions cannot be activated by super admin. "
#             "The Company Admin must complete Razorpay payment via /payments/verify. "
#             "Use trial=True to start a free trial."
#         )
#     sub = await svc.assign_subscription(company_id, payload.plan_id, trial=True)
#     await session.commit()
#     return {"data": sub}


# @router.put("/companies/{company_id}/subscription")
# async def update_subscription(
#     company_id: int,
#     payload: UpdateSubscriptionRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     if payload.cancel_at_period_end:
#         sub = await svc.cancel_subscription(company_id)
#     else:
#         raise ForbiddenError(
#             "Direct plan changes are disabled. "
#             "Company Admin must pay via Razorpay to change plans."
#         )
#     await session.commit()
#     return {"data": sub}


# @router.get("/my-subscription")
# async def my_subscription(
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     svc: PlatformServiceDep,
# ):
#     sub = await svc.get_subscription(company.id)
#     return {"data": sub}


# @router.get("/plans")
# async def list_plans(_: CurrentUser, svc: PlatformServiceDep):
#     return await svc.list_plans()


# @router.post("/plans")
# async def create_plan(
#     payload: dict, _: SuperAdmin, svc: PlatformServiceDep, session: DbSession
# ):
#     plan = await svc.create_plan(payload)
#     await session.commit()
#     return {"data": plan}


# @router.put("/plans/{plan_id}")
# async def update_plan(
#     plan_id: int,
#     payload: dict,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     plan = await svc.update_plan(plan_id, payload)
#     await session.commit()
#     return {"data": plan}


# @router.get("/invoices")
# async def list_invoices(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     company_id: int | None = None,
# ):
#     return {"data": await svc.list_invoices(company_id)}


# @router.post("/companies/{company_id}/invoices")
# async def generate_invoice(
#     company_id: int,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     inv = await svc.generate_invoice(company_id)
#     await session.commit()
#     return {"data": inv}


# @router.get("/payments")
# async def list_payments(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     company_id: int | None = None,
# ):
#     return {"data": await svc.list_payments(company_id)}


# @router.post("/payments")
# async def record_payment(
#     payload: RecordPaymentRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     payment = await svc.record_payment(
#         company_id=payload.company_id,
#         invoice_id=payload.invoice_id,
#         amount=payload.amount,
#         method=payload.method,
#         reference=payload.reference,
#         metadata=payload.metadata,
#     )
#     await session.commit()
#     return {"data": payment}







# # app/api/v1/endpoints/platform.py
# from __future__ import annotations

# from fastapi import APIRouter
# from pydantic import BaseModel, Field
# from sqlalchemy import select

# from app.api.deps import (
#     CurrentCompany,
#     CurrentUser,
#     DbSession,
#     PlatformServiceDep,
#     SuperAdmin,
# )
# from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
# from app.models.billing import CompanySubscription, SubscriptionPlan
# from app.models.company import Company
# from app.schemas.platform import (
#     AssignSubscriptionRequest,
#     CompanyListOut,
#     CompanyWithSubscriptionOut,
#     CreateCompanyRequest,
#     RecordPaymentRequest,
#     UpdateCompanyRequest,
#     UpdateSubscriptionRequest,
# )
# from app.services.billing_calculator import BillingCalculator
# from app.services.invoice_service import InvoiceService

# # ✅ THIS is what was missing — the router must be defined
# #    BEFORE any @router.xxx decorator is used.
# router = APIRouter(prefix="/platform", tags=["Platform"])


# # ─────────────────────────────────────────────────────────────
# # Stats
# # ─────────────────────────────────────────────────────────────
# @router.get("/stats")
# async def get_stats(_: SuperAdmin, svc: PlatformServiceDep):
#     return await svc.stats()


# # ─────────────────────────────────────────────────────────────
# # Companies
# # ─────────────────────────────────────────────────────────────
# @router.get("/companies", response_model=CompanyListOut)
# async def list_companies(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     q: str | None = None,
#     page: int = 1,
#     size: int = 50,
# ):
#     result = await svc.list_companies(q=q, page=page, size=size)
#     return {
#         "items": result["items"],
#         "page": result["page"],
#         "size": result["size"],
#         "total": result.get("total", 0),
#     }


# @router.post("/companies")
# async def create_company(
#     payload: CreateCompanyRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     result = await svc.create_company(payload.model_dump(exclude_unset=True))
#     await session.commit()
#     return {
#         "data": {
#             "company": result["company"],
#             "credentials": result["credentials"],
#         }
#     }


# @router.get("/companies/{company_id}", response_model=dict)
# async def get_company(company_id: int, _: SuperAdmin, svc: PlatformServiceDep):
#     result = await svc.get_company(company_id)
#     return {
#         "data": {
#             "company": CompanyWithSubscriptionOut.model_validate(
#                 result["company"]
#             ).model_dump(mode="json"),
#             "subscription": (
#                 CompanyWithSubscriptionOut.model_validate(
#                     result["company"]
#                 ).subscription.model_dump(mode="json")
#                 if result.get("subscription")
#                 else None
#             ),
#         }
#     }


# @router.put("/companies/{company_id}")
# async def update_company(
#     company_id: int,
#     payload: UpdateCompanyRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     company = await svc.update_company(
#         company_id, payload.model_dump(exclude_unset=True)
#     )
#     await session.commit()
#     return {"data": company}


# # ─────────────────────────────────────────────────────────────
# # Subscriptions
# # ─────────────────────────────────────────────────────────────
# @router.post("/companies/{company_id}/subscription")
# async def assign_subscription(
#     company_id: int,
#     payload: AssignSubscriptionRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     if not payload.trial:
#         raise ForbiddenError(
#             "Paid subscriptions cannot be activated by super admin. "
#             "The Company Admin must complete Razorpay payment via /payments/verify. "
#             "Use trial=True to start a free trial."
#         )
#     sub = await svc.assign_subscription(company_id, payload.plan_id, trial=True)
#     await session.commit()
#     return {"data": sub}


# @router.put("/companies/{company_id}/subscription")
# async def update_subscription(
#     company_id: int,
#     payload: UpdateSubscriptionRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     if payload.cancel_at_period_end:
#         sub = await svc.cancel_subscription(company_id)
#     else:
#         raise ForbiddenError(
#             "Direct plan changes are disabled. "
#             "Company Admin must pay via Razorpay to change plans."
#         )
#     await session.commit()
#     return {"data": sub}


# @router.get("/my-subscription")
# async def my_subscription(
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     svc: PlatformServiceDep,
# ):
#     sub = await svc.get_subscription(company.id)
#     return {"data": sub}


# # ─────────────────────────────────────────────────────────────
# # Plans
# # ─────────────────────────────────────────────────────────────
# @router.get("/plans")
# async def list_plans(_: CurrentUser, svc: PlatformServiceDep):
#     return await svc.list_plans()


# @router.post("/plans")
# async def create_plan(
#     payload: dict,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     plan = await svc.create_plan(payload)
#     await session.commit()
#     return {"data": plan}


# @router.put("/plans/{plan_id}")
# async def update_plan(
#     plan_id: int,
#     payload: dict,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     plan = await svc.update_plan(plan_id, payload)
#     await session.commit()
#     return {"data": plan}


# # ─────────────────────────────────────────────────────────────
# # Invoices
# # ─────────────────────────────────────────────────────────────
# @router.get("/invoices")
# async def list_invoices(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     company_id: int | None = None,
# ):
#     return {"data": await svc.list_invoices(company_id)}


# @router.post("/companies/{company_id}/invoices")
# async def generate_invoice(
#     company_id: int,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     inv = await svc.generate_invoice(company_id)
#     await session.commit()
#     return {"data": inv}


# # ─────────────────────────────────────────────────────────────
# # Payments
# # ─────────────────────────────────────────────────────────────
# @router.get("/payments")
# async def list_payments(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     company_id: int | None = None,
# ):
#     return {"data": await svc.list_payments(company_id)}


# @router.post("/payments")
# async def record_payment(
#     payload: RecordPaymentRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     payment = await svc.record_payment(
#         company_id=payload.company_id,
#         invoice_id=payload.invoice_id,
#         amount=payload.amount,
#         method=payload.method,
#         reference=payload.reference,
#         metadata=payload.metadata,
#     )
#     await session.commit()
#     return {"data": payment}


# # ─────────────────────────────────────────────────────────────
# # ✅ NEW: Billing preview & invoice generation (per-user + add-ons)
# # ─────────────────────────────────────────────────────────────
# class GenerateInvoiceRequest(BaseModel):
#     selected_services: list[str] = Field(default_factory=list)
#     employee_count: int | None = None


# class PreviewSubscriptionRequest(BaseModel):
#     company_id: int
#     plan_id: int
#     selected_services: list[str] = Field(default_factory=list)
#     employee_count: int | None = None


# @router.post("/companies/{company_id}/billing-preview")
# async def preview_company_billing(
#     company_id: int,
#     payload: GenerateInvoiceRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     """Super admin can preview what a company WOULD be billed."""
#     company = await session.get(Company, company_id)
#     if not company:
#         raise NotFoundError("Company not found")

#     sub = (
#         await session.execute(
#             select(CompanySubscription)
#             .where(CompanySubscription.company_id == company_id)
#             .order_by(CompanySubscription.id.desc())
#             .limit(1)
#         )
#     ).scalar_one_or_none()
#     if not sub:
#         raise BadRequestError("Company has no subscription")

#     plan = await session.get(SubscriptionPlan, sub.plan_id)
#     if not plan:
#         raise NotFoundError("Plan missing")

#     quote = await BillingCalculator(session).quote(
#         plan=plan,
#         company_id=company_id,
#         extra_employee_count=payload.employee_count,
#         selected_services=payload.selected_services or sub.selected_services or [],
#     )
#     return {"data": quote.to_dict()}


# @router.post("/companies/{company_id}/invoices/generate")
# async def generate_company_invoice(
#     company_id: int,
#     payload: GenerateInvoiceRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     """Manually generate a fresh invoice for a company (e.g. monthly billing run)."""
#     company = await session.get(Company, company_id)
#     if not company:
#         raise NotFoundError("Company not found")

#     sub = (
#         await session.execute(
#             select(CompanySubscription)
#             .where(CompanySubscription.company_id == company_id)
#             .order_by(CompanySubscription.id.desc())
#             .limit(1)
#         )
#     ).scalar_one_or_none()
#     if not sub:
#         raise BadRequestError("Company has no subscription to invoice")

#     plan = await session.get(SubscriptionPlan, sub.plan_id)
#     if not plan:
#         raise NotFoundError("Plan missing")

#     invoice = await InvoiceService(session).create_for_subscription(
#         company_id=company_id,
#         plan=plan,
#         subscription=sub,
#         selected_services=payload.selected_services or sub.selected_services or [],
#         employee_count=payload.employee_count,
#         due_in_days=7,
#     )
#     await session.commit()
#     return {
#         "data": {
#             "id": invoice.id,
#             "number": invoice.number,
#             "total": float(invoice.total),
#             "line_items": invoice.line_items,
#         }
#     }





# # app/api/v1/endpoints/platform.py
# from __future__ import annotations

# from fastapi import APIRouter
# from sqlalchemy import select

# from app.api.deps import (
#     CurrentCompany,
#     CurrentUser,
#     DbSession,
#     PlatformServiceDep,
#     SuperAdmin,
# )
# from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
# from app.models.billing import CompanySubscription, SubscriptionPlan
# from app.models.company import Company
# from app.schemas.platform import (
#     AssignSubscriptionRequest,
#     BillingQuoteOut,
#     CompanyListOut,
#     CompanyOwnerResponse,
#     CompanyOwnerUserOut,
#     CompanyWithSubscriptionOut,
#     CreateCompanyRequest,
#     GenerateInvoiceRequest,
#     PreviewBillingRequest,
#     RecordPaymentRequest,
#     UpdateCompanyRequest,
#     UpdateSubscriptionRequest,
# )
# from app.services.billing_calculator import BillingCalculator
# from app.services.invoice_service import InvoiceService

# router = APIRouter(prefix="/platform", tags=["Platform"])


# # ─────────────────────────────────────────────────────────────
# # Stats
# # ─────────────────────────────────────────────────────────────
# @router.get("/stats")
# async def get_stats(_: SuperAdmin, svc: PlatformServiceDep):
#     return await svc.stats()


# # ─────────────────────────────────────────────────────────────
# # Companies
# # ─────────────────────────────────────────────────────────────
# @router.get("/companies", response_model=CompanyListOut)
# async def list_companies(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     q: str | None = None,
#     page: int = 1,
#     size: int = 50,
# ):
#     result = await svc.list_companies(q=q, page=page, size=size)
#     return {
#         "items": result["items"],
#         "page": result["page"],
#         "size": result["size"],
#         "total": result.get("total", 0),
#     }


# @router.post("/companies")
# async def create_company(
#     payload: CreateCompanyRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     result = await svc.create_company(payload.model_dump(exclude_unset=False))
#     await session.commit()
#     return {
#         "data": {
#             "company": {
#                 "id": result["company"].id,
#                 "name": result["company"].name,
#                 "slug": result["company"].slug,
#             },
#             "credentials": result["credentials"],
#         }
#     }


# @router.get("/companies/{company_id}", response_model=dict)
# async def get_company(company_id: int, _: SuperAdmin, svc: PlatformServiceDep):
#     result = await svc.get_company(company_id)
#     owner_result = await svc.get_company_owner(company_id)

#     company_out = CompanyWithSubscriptionOut.model_validate(result["company"])
#     company_out.subscription = (
#         result["subscription"] if result.get("subscription") else None
#     )
#     company_out.owner = owner_result.get("owner")

#     return {
#         "data": {
#             "company": company_out.model_dump(mode="json"),
#             "subscription": (
#                 company_out.subscription.model_dump(mode="json")
#                 if company_out.subscription
#                 else None
#             ),
#             "owner": (
#                 CompanyOwnerUserOut.model_validate(owner_result["owner"]).model_dump(
#                     mode="json"
#                 )
#                 if owner_result.get("owner")
#                 else None
#             ),
#         }
#     }


# @router.get(
#     "/companies/{company_id}/owner",
#     response_model=CompanyOwnerResponse,
# )
# async def get_company_owner(
#     company_id: int,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
# ):
#     result = await svc.get_company_owner(company_id)
#     company_out = CompanyWithSubscriptionOut.model_validate(result["company"])
#     return {
#         "company": company_out,
#         "owner": result.get("owner"),
#     }


# @router.put("/companies/{company_id}")
# async def update_company(
#     company_id: int,
#     payload: UpdateCompanyRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     company = await svc.update_company(
#         company_id, payload.model_dump(exclude_unset=True)
#     )
#     await session.commit()
#     return {"data": {"id": company.id, "name": company.name}}


# # ─────────────────────────────────────────────────────────────
# # Subscriptions (NO TRIALS)
# # ─────────────────────────────────────────────────────────────
# @router.post("/companies/{company_id}/subscription")
# async def assign_subscription(
#     company_id: int,
#     payload: AssignSubscriptionRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     raise ForbiddenError(
#         "Subscriptions cannot be assigned directly. "
#         "Super admin must generate an invoice and record payment, "
#         "or the Company Admin must pay via Razorpay."
#     )


# @router.put("/companies/{company_id}/subscription")
# async def update_subscription(
#     company_id: int,
#     payload: UpdateSubscriptionRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     if not payload.cancel_at_period_end:
#         raise ForbiddenError(
#             "Direct plan changes are disabled. "
#             "Generate a new invoice + record payment to change plans."
#         )
#     sub = await svc.cancel_subscription(company_id)
#     await session.commit()
#     return {"data": {"id": sub.id, "cancel_at_period_end": True}}


# @router.get("/my-subscription")
# async def my_subscription(
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     svc: PlatformServiceDep,
# ):
#     sub = await svc.get_subscription(company.id)
#     return {"data": sub}


# # ─────────────────────────────────────────────────────────────
# # Plans
# # ─────────────────────────────────────────────────────────────
# @router.get("/plans")
# async def list_plans(_: CurrentUser, svc: PlatformServiceDep):
#     return await svc.list_plans()


# @router.post("/plans")
# async def create_plan(
#     payload: dict,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     plan = await svc.create_plan(payload)
#     await session.commit()
#     return {"data": {"id": plan.id, "name": plan.name}}


# @router.put("/plans/{plan_id}")
# async def update_plan(
#     plan_id: int,
#     payload: dict,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     plan = await svc.update_plan(plan_id, payload)
#     await session.commit()
#     return {"data": {"id": plan.id, "is_active": plan.is_active}}


# # ─────────────────────────────────────────────────────────────
# # Invoices
# # ─────────────────────────────────────────────────────────────
# @router.get("/invoices")
# async def list_invoices(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     company_id: int | None = None,
# ):
#     return {"data": await svc.list_invoices(company_id)}


# @router.post("/companies/{company_id}/invoices")
# async def generate_invoice(
#     company_id: int,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     inv = await svc.generate_invoice(company_id)
#     await session.commit()
#     return {"data": inv}


# @router.post("/companies/{company_id}/invoices/generate")
# async def generate_company_invoice(
#     company_id: int,
#     payload: GenerateInvoiceRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     inv = await svc.generate_invoice(company_id)
#     await session.commit()
#     return {"data": inv}


# # ─────────────────────────────────────────────────────────────
# # Payments
# # ─────────────────────────────────────────────────────────────
# @router.get("/payments")
# async def list_payments(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     company_id: int | None = None,
# ):
#     return {"data": await svc.list_payments(company_id)}


# @router.post("/payments")
# async def record_payment(
#     payload: RecordPaymentRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     payment = await svc.record_payment(
#         company_id=payload.company_id,
#         invoice_id=payload.invoice_id,
#         amount=payload.amount,
#         method=payload.method,
#         reference=payload.reference,
#         metadata=payload.metadata,
#     )
#     await session.commit()
#     return {"data": payment}


# # ─────────────────────────────────────────────────────────────
# # Billing preview (per-user pricing)
# # ─────────────────────────────────────────────────────────────
# @router.post(
#     "/companies/{company_id}/billing-preview",
#     response_model=BillingQuoteOut,
# )
# async def preview_company_billing(
#     company_id: int,
#     payload: PreviewBillingRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
# ):
#     quote = await svc.preview_billing(
#         company_id=company_id,
#         plan_id=payload.plan_id,
#         employee_count=payload.employee_count,
#         selected_services=payload.selected_services,
#     )
#     return quote





# # app/api/v1/endpoints/platform.py
# from __future__ import annotations

# from fastapi import APIRouter
# from pydantic import BaseModel
# from sqlalchemy import select

# from app.api.deps import (
#     CurrentCompany,
#     CurrentUser,
#     DbSession,
#     PlatformServiceDep,
#     SuperAdmin,
# )
# from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
# from app.models.billing import CompanySubscription, SubscriptionPlan
# from app.models.company import Company
# from app.schemas.platform import (
#     AssignSubscriptionRequest,
#     BillingQuoteOut,
#     CompanyListOut,
#     CompanyOwnerResponse,
#     CompanyOwnerUserOut,
#     CompanyWithSubscriptionOut,
#     CreateCompanyRequest,
#     GenerateInvoiceRequest,
#     PreviewBillingRequest,
#     RecordPaymentRequest,
#     UpdateCompanyRequest,
#     UpdateSubscriptionRequest,
# )
# from app.services.platform_service import PlatformService

# router = APIRouter(prefix="/platform", tags=["Platform"])

# class UpdateServicesRequest(BaseModel):
#     selected_services: list[str]


# # ─────────────────────────────────────────────────────────────
# # Stats
# # ─────────────────────────────────────────────────────────────
# @router.get("/stats")
# async def get_stats(_: SuperAdmin, svc: PlatformServiceDep):
#     return await svc.stats()


# # ─────────────────────────────────────────────────────────────
# # Companies
# # ─────────────────────────────────────────────────────────────
# @router.get("/companies", response_model=CompanyListOut)
# async def list_companies(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     q: str | None = None,
#     page: int = 1,
#     size: int = 50,
# ):
#     result = await svc.list_companies(q=q, page=page, size=size)
#     return {
#         "items": result["items"],
#         "page": result["page"],
#         "size": result["size"],
#         "total": result.get("total", 0),
#     }


# @router.post("/companies")
# async def create_company(
#     payload: CreateCompanyRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     result = await svc.create_company(payload.model_dump(exclude_unset=False))
#     await session.commit()
#     return {
#         "data": {
#             "company": {
#                 "id": result["company"].id,
#                 "name": result["company"].name,
#                 "slug": result["company"].slug,
#             },
#             "credentials": result["credentials"],
#         }
#     }


# @router.get("/companies/{company_id}", response_model=dict)
# async def get_company(company_id: int, _: SuperAdmin, svc: PlatformServiceDep):
#     result = await svc.get_company(company_id)
#     owner_result = await svc.get_company_owner(company_id)

#     # ✅ FIX: Safely serialize everything manually to avoid Pydantic validation 500 errors
#     c = result["company"]
#     sub = result.get("subscription")
#     owner = owner_result.get("owner")

#     company_dict = {
#         "id": c.id,
#         "name": c.name,
#         "slug": c.slug,
#         "domain": getattr(c, "domain", None),
#         "billing_email": getattr(c, "billing_email", None),
#         "billing_phone": getattr(c, "billing_phone", None),
#         "timezone": getattr(c, "timezone", "Asia/Kolkata"),
#         "currency": getattr(c, "currency", "INR"),
#         "is_active": getattr(c, "is_active", True),
#         "created_at": c.created_at.isoformat() if getattr(c, "created_at", None) else None,
#     }

#     sub_dict = None
#     if sub:
#         plan = await svc.session.get(SubscriptionPlan, sub.plan_id)
#         sub_dict = {
#             "id": sub.id,
#             "plan_id": sub.plan_id,
#             "status": sub.status.value if hasattr(sub.status, "value") else sub.status,
#             "current_period_start": sub.current_period_start.isoformat() if sub.current_period_start else None,
#             "current_period_end": sub.current_period_end.isoformat() if sub.current_period_end else None,
#             "billed_seats": sub.billed_seats,
#             "selected_services": sub.selected_services or [],
#             "cancel_at_period_end": sub.cancel_at_period_end,
#             "plan": {
#                 "id": plan.id,
#                 "name": plan.name,
#                 "per_employee_price": float(plan.per_employee_price),
#                 "interval": plan.interval.value if hasattr(plan.interval, "value") else plan.interval,
#             } if plan else None
#         }

#     owner_dict = None
#     if owner:
#         owner_dict = {
#             "id": owner.id,
#             "name": owner.name,
#             "email": owner.email,
#             "role": owner.role.value if hasattr(owner.role, "value") else owner.role,
#             "is_active": owner.is_active,
#             "employee_id": owner.employee_id,
#         }

#     return {
#         "data": {
#             "company": company_dict,
#             "subscription": sub_dict,
#             "owner": owner_dict,
#         }
#     }


# @router.get(
#     "/companies/{company_id}/owner",
#     response_model=CompanyOwnerResponse,
# )
# async def get_company_owner(
#     company_id: int,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
# ):
#     result = await svc.get_company_owner(company_id)
    
#     c = result["company"]
#     owner = result.get("owner")

#     company_dict = {
#         "id": c.id,
#         "name": c.name,
#         "slug": c.slug,
#         "domain": getattr(c, "domain", None),
#         "billing_email": getattr(c, "billing_email", None),
#         "billing_phone": getattr(c, "billing_phone", None),
#         "timezone": getattr(c, "timezone", "Asia/Kolkata"),
#         "currency": getattr(c, "currency", "INR"),
#         "is_active": getattr(c, "is_active", True),
#         "created_at": c.created_at.isoformat() if getattr(c, "created_at", None) else None,
#     }

#     owner_dict = None
#     if owner:
#         owner_dict = {
#             "id": owner.id,
#             "name": owner.name,
#             "email": owner.email,
#             "role": owner.role.value if hasattr(owner.role, "value") else owner.role,
#             "is_active": owner.is_active,
#             "employee_id": owner.employee_id,
#         }

#     return {
#         "company": company_dict,
#         "owner": owner_dict,
#     }


# @router.put("/companies/{company_id}")
# async def update_company(
#     company_id: int,
#     payload: UpdateCompanyRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     company = await svc.update_company(
#         company_id, payload.model_dump(exclude_unset=True)
#     )
#     await session.commit()
#     return {"data": {"id": company.id, "name": company.name}}


# @router.put("/companies/{company_id}/services")
# async def update_company_services(
#     company_id: int,
#     payload: UpdateServicesRequest,
#     _: SuperAdmin,
#     session: DbSession,
# ):
#     sub_res = await session.execute(
#         select(CompanySubscription)
#         .where(CompanySubscription.company_id == company_id)
#         .order_by(CompanySubscription.id.desc())
#         .limit(1)
#     )
#     subscription = sub_res.scalar_one_or_none()
    
#     if not subscription:
#         raise NotFoundError("Company does not have an active subscription")

#     services = payload.selected_services
#     if "core_hr" not in services:
#         services.append("core_hr")

#     subscription.selected_services = services
#     await session.commit()
    
#     return {"success": True, "selected_services": subscription.selected_services}


# # ─────────────────────────────────────────────────────────────
# # Subscriptions (NO TRIALS)
# # ─────────────────────────────────────────────────────────────
# @router.post("/companies/{company_id}/subscription")
# async def assign_subscription(
#     company_id: int,
#     payload: AssignSubscriptionRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     raise ForbiddenError(
#         "Subscriptions cannot be assigned directly. "
#         "Super admin must generate an invoice and record payment, "
#         "or the Company Admin must pay via Razorpay."
#     )


# @router.put("/companies/{company_id}/subscription")
# async def update_subscription(
#     company_id: int,
#     payload: UpdateSubscriptionRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     if not payload.cancel_at_period_end:
#         raise ForbiddenError(
#             "Direct plan changes are disabled. "
#             "Generate a new invoice + record payment to change plans."
#         )
#     sub = await svc.cancel_subscription(company_id)
#     await session.commit()
#     return {"data": {"id": sub.id, "cancel_at_period_end": True}}


# @router.get("/my-subscription")
# async def my_subscription(
#     company: CurrentCompany,
#     current_user: CurrentUser,
#     svc: PlatformServiceDep,
# ):
#     sub = await svc.get_subscription(company.id)
#     return {"data": sub}


# # ─────────────────────────────────────────────────────────────
# # Plans
# # ─────────────────────────────────────────────────────────────
# @router.get("/plans")
# async def list_plans(_: CurrentUser, svc: PlatformServiceDep):
#     return await svc.list_plans()


# @router.post("/plans")
# async def create_plan(
#     payload: dict,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     plan = await svc.create_plan(payload)
#     await session.commit()
#     return {"data": {"id": plan.id, "name": plan.name}}


# @router.put("/plans/{plan_id}")
# async def update_plan(
#     plan_id: int,
#     payload: dict,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     plan = await svc.update_plan(plan_id, payload)
#     await session.commit()
#     return {"data": {"id": plan.id, "is_active": plan.is_active}}


# # ─────────────────────────────────────────────────────────────
# # Invoices
# # ─────────────────────────────────────────────────────────────
# @router.get("/invoices")
# async def list_invoices(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     company_id: int | None = None,
# ):
#     return {"data": await svc.list_invoices(company_id)}


# @router.post("/companies/{company_id}/invoices")
# async def generate_invoice(
#     company_id: int,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     inv = await svc.generate_invoice(company_id)
#     await session.commit()
#     return {"data": inv}


# @router.post("/companies/{company_id}/invoices/generate")
# async def generate_company_invoice(
#     company_id: int,
#     payload: GenerateInvoiceRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     inv = await svc.generate_invoice(company_id)
#     await session.commit()
#     return {"data": inv}


# # ─────────────────────────────────────────────────────────────
# # Payments
# # ─────────────────────────────────────────────────────────────
# @router.get("/payments")
# async def list_payments(
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     company_id: int | None = None,
# ):
#     return {"data": await svc.list_payments(company_id)}


# @router.post("/payments")
# async def record_payment(
#     payload: RecordPaymentRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
#     session: DbSession,
# ):
#     payment = await svc.record_payment(
#         company_id=payload.company_id,
#         invoice_id=payload.invoice_id,
#         amount=payload.amount,
#         method=payload.method,
#         reference=payload.reference,
#         metadata=payload.metadata,
#     )
#     await session.commit()
#     return {"data": payment}


# # ─────────────────────────────────────────────────────────────
# # Billing preview (per-user pricing)
# # ─────────────────────────────────────────────────────────────
# @router.post(
#     "/companies/{company_id}/billing-preview",
#     response_model=BillingQuoteOut,
# )
# async def preview_company_billing(
#     company_id: int,
#     payload: PreviewBillingRequest,
#     _: SuperAdmin,
#     svc: PlatformServiceDep,
# ):
#     quote = await svc.preview_billing(
#         company_id=company_id,
#         plan_id=payload.plan_id,
#         employee_count=payload.employee_count,
#         selected_services=payload.selected_services,
#     )
#     return quote



# app/api/v1/endpoints/platform.py
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from secrets import compare_digest
from typing import Literal

from fastapi import APIRouter, File, Header, Query, Request, UploadFile
from pydantic import BaseModel, ConfigDict, Field, field_validator
from urllib.parse import urlsplit
from sqlalchemy import select

from app.api.deps import (
    BillingCompany, CurrentUser, DbSession, PlatformServiceDep, SuperAdmin,
)
from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.models.billing import (
    BillingInterval, CompanySubscription, InvoiceStatus, SubscriptionPlan,
)
from app.models.company import Company
from app.models.company_module_access import CompanyModuleAccess
from app.schemas.platform import (
    BillingQuoteOut,
    CompanyListOut,
    CompanyOwnerResponse,
    CreateCompanyRequest,
    GenerateInvoiceRequest,
    PreviewBillingRequest,
    RecordPaymentRequest,
    UpdateCompanyRequest,
    UpdateSubscriptionRequest,
)
from app.models.user import User, UserRole
from app.core.config import settings
from app.services.platform_service import PlatformService
from app.services.payment_service import PaymentService
from app.services.billing_invoice_delivery import deliver_issued_invoice

router = APIRouter(prefix="/platform", tags=["Platform"])


class UpdateServicesRequest(BaseModel):
    selected_services: list[
        Literal["core_hr", "payroll", "hiring", "projects", "attendance", "social"]
    ]


class ModuleAccessRequest(BaseModel):
    service_code: Literal["payroll", "hiring", "projects", "attendance", "social"]
    reason: str | None = Field(default=None, max_length=1000)


class ModuleAccessReview(BaseModel):
    decision: Literal["approve", "reject"]
    review_note: str | None = Field(default=None, max_length=1000)


def _module_access_to_dict(access: CompanyModuleAccess) -> dict:
    return {
        "id": access.id,
        "company_id": access.company_id,
        "service_code": access.service_code,
        "status": access.status,
        "reason": access.request_reason,
        "requested_by": access.requested_by,
        "requested_at": access.requested_at,
        "review_note": access.review_note,
        "reviewed_by": access.reviewed_by,
        "reviewed_at": access.reviewed_at,
    }


def _require_company_admin(user) -> None:
    if user.role not in {
        UserRole.company_admin,
        UserRole.admin,
        UserRole.hr_admin,
    }:
        raise ForbiddenError("Only company administrators can request modules")


class OfferFields(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("starts_at", "ends_at", mode="after", check_fields=False)
    @classmethod
    def normalize_time(cls, value):
        if value is not None and value.utcoffset() is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

    @field_validator("destination_url", check_fields=False)
    @classmethod
    def validate_destination(cls, value):
        if value is None:
            return value
        try:
            url = urlsplit(value)
            if (url.scheme != "https" or not url.hostname or url.username or url.password
                    or url.port is not None or any(c.isspace() or ord(c) < 32 for c in value)):
                raise ValueError("invalid URL")
        except ValueError:
            raise ValueError("Destination must be an HTTPS URL without credentials or a custom port")
        return value


class PlatformOfferCreate(OfferFields):
    category: Literal["promotion", "insurance", "benefit", "advertisement"]
    title: str = Field(min_length=2, max_length=150)
    summary: str = Field(min_length=2, max_length=255)
    description: str | None = None
    destination_url: str | None = Field(default=None, min_length=1, max_length=500)
    price_per_employee: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2, allow_inf_nan=False)
    currency: str = Field(
        default="INR", min_length=3, max_length=3, pattern=r"^[A-Za-z]{3}$"
    )
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    is_active: bool = True


class PlatformOfferUpdate(OfferFields):
    category: Literal["promotion", "insurance", "benefit", "advertisement"] | None = None
    title: str | None = Field(default=None, min_length=2, max_length=150)
    summary: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    destination_url: str | None = Field(default=None, min_length=1, max_length=500)
    price_per_employee: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2, allow_inf_nan=False)
    currency: str | None = Field(
        default=None, min_length=3, max_length=3, pattern=r"^[A-Za-z]{3}$"
    )
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    is_active: bool | None = None


class OfferResponseRequest(BaseModel):
    status: Literal["interested", "dismissed"]


SocialPlatform = Literal["linkedin", "twitter", "facebook"]


class _SocialTime(BaseModel):
    @field_validator("scheduled_at", mode="after", check_fields=False)
    @classmethod
    def normalize_time(cls, value):
        if value is not None and value.utcoffset() is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value


class SocialPostCreate(_SocialTime):
    model_config = ConfigDict(str_strip_whitespace=True)
    content: str = Field(min_length=2, max_length=3000)
    platforms: list[SocialPlatform] = Field(min_length=1)
    action: Literal["draft", "schedule", "now"] = "draft"
    scheduled_at: datetime | None = None
    title: str | None = Field(default=None, max_length=150)
    hashtags: list[str] = Field(default_factory=list, max_length=10)
    link_url: str | None = Field(default=None, max_length=1000)
    media_url: str | None = Field(default=None, max_length=2000)
    media_alt: str | None = Field(default=None, max_length=300)


class SocialPostUpdate(_SocialTime):
    model_config = ConfigDict(str_strip_whitespace=True)
    content: str | None = Field(default=None, min_length=2, max_length=3000)
    platforms: list[SocialPlatform] | None = Field(default=None, min_length=1)
    scheduled_at: datetime | None = None
    title: str | None = Field(default=None, max_length=150)
    hashtags: list[str] | None = Field(default=None, max_length=10)
    link_url: str | None = Field(default=None, max_length=1000)
    media_url: str | None = Field(default=None, max_length=2000)
    media_alt: str | None = Field(default=None, max_length=300)


class SocialSettingsUpdate(BaseModel):
    auto_enabled: bool | None = None
    interval_hours: int | None = Field(default=None, ge=1, le=720)
    platforms: list[SocialPlatform] | None = Field(default=None, min_length=1)


class PlatformPlanCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=2, max_length=50, pattern=r"^[a-z0-9_-]+$")
    description: str | None = None
    price: Decimal = Field(default=Decimal("0"), ge=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    interval: BillingInterval = BillingInterval.monthly
    per_user_pricing: bool = False
    included_employees: int = Field(default=0, ge=0)
    per_employee_price: Decimal = Field(default=Decimal("0"), ge=0)
    max_employees: int = Field(default=25, ge=1)
    max_admins: int = Field(default=2, ge=1)
    trial_days: int = Field(default=0, ge=0, le=365)
    service_prices: dict = Field(default_factory=dict)
    features: dict = Field(default_factory=dict)


class PlatformPlanUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None
    price: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    interval: BillingInterval | None = None
    per_user_pricing: bool | None = None
    included_employees: int | None = Field(default=None, ge=0)
    per_employee_price: Decimal | None = Field(default=None, ge=0)
    max_employees: int | None = Field(default=None, ge=1)
    max_admins: int | None = Field(default=None, ge=1)
    trial_days: int | None = Field(default=None, ge=0, le=365)
    service_prices: dict | None = None
    features: dict | None = None
    is_active: bool | None = None


class RecordManualPayment(BaseModel):
    invoice_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0)
    method: Literal["bank_transfer", "cash", "manual", "cheque", "upi"]
    reference: str = Field(min_length=1, max_length=100)


class SuspensionReason(BaseModel):
    reason: str | None = Field(default=None, max_length=500)


# ─────────────────────────────────────────────────────────────
# Stats
# ─────────────────────────────────────────────────────────────
@router.get("/stats")
async def get_stats(_: SuperAdmin, svc: PlatformServiceDep):
    return await svc.stats()


@router.get("/invoices")
async def list_invoices(
    _: SuperAdmin,
    svc: PlatformServiceDep,
    company_id: int | None = None,
    status: InvoiceStatus | None = Query(default=None),
):
    return {"data": {"items": await svc.list_invoices(company_id, status)}}


@router.get("/payments")
async def list_payments(
    _: SuperAdmin,
    svc: PlatformServiceDep,
    company_id: int | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
):
    return {"data": {"items": await svc.list_payments(company_id, limit=limit)}}


@router.post("/payments", status_code=201)
async def record_manual_payment(
    payload: RecordManualPayment,
    actor: SuperAdmin,
    session: DbSession,
):
    payment = await PaymentService(session).record_manual_payment(
        invoice_id=payload.invoice_id,
        amount=payload.amount,
        method=payload.method,
        reference=payload.reference,
        actor_id=actor.id,
    )
    await session.commit()
    return {
        "data": {
            "id": payment.id,
            "company_id": payment.company_id,
            "invoice_id": payment.invoice_id,
            "amount": float(payment.amount),
            "currency": payment.currency,
            "method": payment.method,
            "status": payment.status.value,
            "reference": payment.reference,
            "paid_at": payment.paid_at,
        }
    }


@router.post("/companies/{company_id}/invoices", status_code=201)
async def generate_company_invoice(
    company_id: int, _: SuperAdmin, svc: PlatformServiceDep, session: DbSession,
):
    invoice = await svc.generate_invoice(company_id)
    company = await session.get(Company, company_id)
    await session.commit()
    invoice_email = await deliver_issued_invoice(invoice, company)
    return {
        "data": {
            "id": invoice.id,
            "number": invoice.number,
            "company_id": invoice.company_id,
            "subscription_id": invoice.subscription_id,
            "status": invoice.status.value,
            "currency": invoice.currency,
            "total": float(invoice.total),
            "amount_paid": float(invoice.amount_paid),
            "due_at": invoice.due_at,
            "invoice_email": invoice_email,
        }
    }


@router.post("/plans", status_code=201)
async def create_plan(
    payload: PlatformPlanCreate, _: SuperAdmin, session: DbSession,
):
    duplicate = (await session.execute(
        select(SubscriptionPlan.id).where(SubscriptionPlan.code == payload.code)
    )).scalar_one_or_none()
    if duplicate:
        from app.exceptions import BadRequestError
        raise BadRequestError("A plan with this code already exists")
    plan = SubscriptionPlan(**payload.model_dump())
    session.add(plan)
    await session.commit()
    return {"data": _plan_data(plan)}


@router.put("/plans/{plan_id}")
async def update_plan(
    plan_id: int, payload: PlatformPlanUpdate,
    _: SuperAdmin, session: DbSession,
):
    plan = await session.get(SubscriptionPlan, plan_id)
    if not plan:
        raise NotFoundError("Plan not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(plan, key, value)
    await session.commit()
    return {"data": _plan_data(plan)}


def _plan_data(plan: SubscriptionPlan) -> dict:
    return {
        "id": plan.id,
        "name": plan.name,
        "code": plan.code,
        "description": plan.description,
        "price": float(plan.price),
        "currency": plan.currency,
        "interval": plan.interval.value,
        "per_user_pricing": plan.per_user_pricing,
        "included_employees": plan.included_employees,
        "per_employee_price": float(plan.per_employee_price),
        "max_employees": plan.max_employees,
        "max_admins": plan.max_admins,
        "trial_days": plan.trial_days,
        "service_prices": plan.service_prices or {},
        "features": plan.features or {},
        "is_active": plan.is_active,
    }


# ─────────────────────────────────────────────────────────────
# Companies
# ─────────────────────────────────────────────────────────────
@router.get("/companies", response_model=CompanyListOut)
async def list_companies(
    _: SuperAdmin, svc: PlatformServiceDep,
    q: str | None = None, page: int = 1, size: int = 50, active: bool | None = None,
):
    result = await svc.list_companies(q=q, page=page, size=size, active=active)
    return {
        "items": result["items"],
        "page": result["page"],
        "size": result["size"],
        "total": result.get("total", 0),
    }


@router.post("/companies")
async def create_company(
    payload: CreateCompanyRequest, _: SuperAdmin,
    svc: PlatformServiceDep, session: DbSession,
):
    result = await svc.create_company(payload.model_dump(exclude_unset=False))
    await session.commit()
    return {
        "data": {
            "company": {
                "id": result["company"].id,
                "name": result["company"].name,
                "slug": result["company"].slug,
            },
            "credentials": result["credentials"],
        }
    }


@router.get("/companies/{company_id}", response_model=dict)
async def get_company(company_id: int, _: SuperAdmin, svc: PlatformServiceDep):
    result = await svc.get_company(company_id)
    owner_result = await svc.get_company_owner(company_id)
    c = result["company"]
    sub = result.get("subscription")
    owner = owner_result.get("owner")

    sub_dict = None
    if sub:
        plan = await svc.session.get(SubscriptionPlan, sub.plan_id)
        sub_dict = {
            "id": sub.id,
            "plan_id": sub.plan_id,
            "status": sub.status.value if hasattr(sub.status, "value") else sub.status,
            "current_period_start": sub.current_period_start.isoformat() if sub.current_period_start else None,
            "current_period_end": sub.current_period_end.isoformat() if sub.current_period_end else None,
            "next_renewal_at": sub.next_renewal_at.isoformat() if sub.next_renewal_at else None,
            "auto_renew": sub.auto_renew,
            "billed_seats": sub.billed_seats,
            "selected_services": sub.selected_services or [],
            "cancel_at_period_end": sub.cancel_at_period_end,
            "plan": {
                "id": plan.id, "name": plan.name,
                "per_employee_price": float(plan.per_employee_price),
                "interval": plan.interval.value if hasattr(plan.interval, "value") else plan.interval,
            } if plan else None,
        }

    return {
        "data": {
            "company": {
                "id": c.id, "name": c.name, "slug": c.slug,
                "domain": c.domain,
                "billing_email": c.billing_email,
                "billing_phone": c.billing_phone,
                "timezone": c.timezone,
                "currency": c.currency,
                "is_active": getattr(c, "is_active", True),
                "created_at": c.created_at.isoformat() if getattr(c, "created_at", None) else None,
            },
            "subscription": sub_dict,
            "usage": result["usage"],
            "owner": {
                "id": owner.id, "name": owner.name, "email": owner.email,
                "role": owner.role.value if hasattr(owner.role, "value") else owner.role,
                "is_active": owner.is_active, "employee_id": owner.employee_id,
            } if owner else None,
        }
    }


@router.get("/companies/{company_id}/owner", response_model=CompanyOwnerResponse)
async def get_company_owner(company_id: int, _: SuperAdmin, svc: PlatformServiceDep):
    result = await svc.get_company_owner(company_id)
    c = result["company"]
    owner = result.get("owner")
    return {
        "company": {"id": c.id, "name": c.name, "slug": c.slug, "is_active": getattr(c, "is_active", True)},
        "owner": {
            "id": owner.id, "name": owner.name, "email": owner.email,
            "role": owner.role.value if hasattr(owner.role, "value") else owner.role,
            "is_active": owner.is_active, "employee_id": owner.employee_id,
        } if owner else None,
    }


class CompanyAdminPassword(BaseModel):
    newPassword: str = Field(min_length=8, max_length=72)


@router.post("/companies/{company_id}/owner/password")
async def reset_company_admin_password(
    company_id: int, payload: CompanyAdminPassword, _: SuperAdmin, svc: PlatformServiceDep, session: DbSession,
):
    from app.core.security import hash_password

    if len(payload.newPassword.encode()) > 72:
        raise BadRequestError("Password must be at most 72 bytes")
    result = await svc.get_company_owner(company_id)
    owner = result.get("owner")
    if not owner:
        raise NotFoundError("Company administrator not found")
    owner.hashed_password = hash_password(payload.newPassword)
    await session.commit()
    return {"data": {"updated": True}}


@router.put("/companies/{company_id}")
async def update_company(
    company_id: int, payload: UpdateCompanyRequest,
    _: SuperAdmin, svc: PlatformServiceDep, session: DbSession,
):
    company = await svc.update_company(company_id, payload.model_dump(exclude_unset=True))
    await session.commit()
    return {"data": {"id": company.id, "name": company.name}}


@router.get("/payment-due")
async def list_payment_due_companies(_: SuperAdmin, session: DbSession):
    """Companies with unpaid/overdue invoices, past-due subscriptions, or suspended access."""
    from app.services.tenant_access import company_billing_state

    companies = (await session.execute(select(Company).order_by(Company.id))).scalars().all()
    items = []
    for company in companies:
        state = await company_billing_state(session, company)
        if state["payment_due"]:
            items.append({"company_id": company.id, "name": company.name,
                          "billing_email": company.billing_email,
                          "is_active": company.is_active, **state})
    return {"data": {"items": items, "total": len(items)}}


async def _set_company_suspension(
    company_id: int, suspend: bool, session: DbSession, actor: User,
) -> dict:
    from app.services.google_mailer import send_billing_notice

    company = await session.get(Company, company_id)
    if not company:
        raise NotFoundError("Company not found")
    company.is_active = not suspend
    await session.commit()
    event = "suspended by platform owner" if suspend else "reactivated by platform owner"
    for address in settings.owner_notification_emails:
        await send_billing_notice(
            address, f"[Account] {company.name}: {event}",
            f"Company {company.name} (ID {company.id}) was {event} by {actor.email}.",
        )
    return {"data": {"id": company.id, "name": company.name, "is_active": company.is_active}}


@router.post("/companies/{company_id}/suspend")
async def suspend_company(company_id: int, actor: SuperAdmin, session: DbSession):
    return await _set_company_suspension(company_id, True, session, actor)


@router.post("/companies/{company_id}/activate")
async def activate_company(company_id: int, actor: SuperAdmin, session: DbSession):
    return await _set_company_suspension(company_id, False, session, actor)


@router.put("/companies/{company_id}/services")
async def update_company_services(
    company_id: int, payload: UpdateServicesRequest,
    actor: SuperAdmin, session: DbSession,
):
    company = await session.get(Company, company_id)
    if not company:
        raise NotFoundError("Company not found")

    sub = (
        await session.execute(
            select(CompanySubscription)
            .where(CompanySubscription.company_id == company_id)
            .order_by(CompanySubscription.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if not sub:
        raise NotFoundError("Company does not have an active subscription")

    before = set(sub.selected_services or [])
    services = list(dict.fromkeys(payload.selected_services))
    if "core_hr" not in services:
        services.insert(0, "core_hr")
    sub.selected_services = services
    now = datetime.utcnow()

    for service_code in ("payroll", "hiring", "projects", "attendance", "social"):
        if (service_code in before) == (service_code in services):
            continue

        access = (
            await session.execute(
                select(CompanyModuleAccess).where(
                    CompanyModuleAccess.company_id == company_id,
                    CompanyModuleAccess.service_code == service_code,
                )
            )
        ).scalar_one_or_none()
        if not access:
            access = CompanyModuleAccess(
                company_id=company_id,
                service_code=service_code,
                requested_at=now,
            )
            session.add(access)

        access.status = "approved" if service_code in services else "suspended"
        access.reviewed_by = actor.id
        access.reviewed_at = now
        access.review_note = (
            "Enabled by Super Admin."
            if service_code in services
            else "Disabled by Super Admin."
        )

    await session.commit()
    return {"success": True, "selected_services": sub.selected_services}


@router.get("/my-module-access")
async def list_my_module_access(
    company: BillingCompany, current_user: CurrentUser, session: DbSession,
):
    _require_company_admin(current_user)
    rows = (
        await session.execute(
            select(CompanyModuleAccess)
            .where(CompanyModuleAccess.company_id == company.id)
            .order_by(CompanyModuleAccess.requested_at.desc())
        )
    ).scalars().all()
    return {"data": [_module_access_to_dict(row) for row in rows]}


@router.post("/my-module-access", status_code=201)
async def request_module_access(
    payload: ModuleAccessRequest,
    company: BillingCompany,
    current_user: CurrentUser,
    session: DbSession,
):
    _require_company_admin(current_user)
    sub = (
        await session.execute(
            select(CompanySubscription)
            .where(CompanySubscription.company_id == company.id)
            .order_by(CompanySubscription.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if not sub or sub.status not in {"active", "trialing"}:
        raise BadRequestError("An active subscription is required to request a module")
    if payload.service_code in (sub.selected_services or []):
        raise BadRequestError("This module is already active for your company")

    access = (
        await session.execute(
            select(CompanyModuleAccess)
            .where(
                CompanyModuleAccess.company_id == company.id,
                CompanyModuleAccess.service_code == payload.service_code,
            )
            .with_for_update()
        )
    ).scalar_one_or_none()
    if access and access.status == "pending":
        raise BadRequestError("A request for this module is already pending")

    now = datetime.utcnow()
    if not access:
        access = CompanyModuleAccess(
            company_id=company.id,
            service_code=payload.service_code,
            requested_at=now,
        )
        session.add(access)
    access.status = "pending"
    access.request_reason = payload.reason
    access.requested_by = current_user.id
    access.requested_at = now
    access.review_note = None
    access.reviewed_by = None
    access.reviewed_at = None

    await session.flush()
    result = _module_access_to_dict(access)
    await session.commit()
    return {"data": result}


@router.get("/companies/{company_id}/module-access")
async def list_company_module_access(
    company_id: int, _: SuperAdmin, session: DbSession,
):
    if not await session.get(Company, company_id):
        raise NotFoundError("Company not found")
    rows = (
        await session.execute(
            select(CompanyModuleAccess)
            .where(CompanyModuleAccess.company_id == company_id)
            .order_by(CompanyModuleAccess.requested_at.desc())
        )
    ).scalars().all()
    return {"data": [_module_access_to_dict(row) for row in rows]}


@router.post("/companies/{company_id}/module-access/{access_id}/review")
async def review_company_module_access(
    company_id: int,
    access_id: int,
    payload: ModuleAccessReview,
    actor: SuperAdmin,
    session: DbSession,
):
    access = (
        await session.execute(
            select(CompanyModuleAccess)
            .where(
                CompanyModuleAccess.id == access_id,
                CompanyModuleAccess.company_id == company_id,
            )
            .with_for_update()
        )
    ).scalar_one_or_none()
    if not access:
        raise NotFoundError("Module request not found")
    if access.status != "pending":
        raise BadRequestError("Only pending module requests can be reviewed")

    if payload.decision == "approve":
        sub = (
            await session.execute(
                select(CompanySubscription)
                .where(CompanySubscription.company_id == company_id)
                .order_by(CompanySubscription.id.desc())
                .limit(1)
                .with_for_update()
            )
        ).scalar_one_or_none()
        if not sub or sub.status not in {"active", "trialing"}:
            raise BadRequestError("An active subscription is required to enable this module")
        services = list(sub.selected_services or [])
        if "core_hr" not in services:
            services.insert(0, "core_hr")
        if access.service_code not in services:
            services.append(access.service_code)
        sub.selected_services = services
        access.status = "approved"
    else:
        access.status = "rejected"

    access.reviewed_by = actor.id
    access.reviewed_at = datetime.utcnow()
    access.review_note = payload.review_note
    await session.commit()
    return {"data": _module_access_to_dict(access)}


@router.post("/companies/{company_id}/subscription")
async def assign_subscription(
    company_id: int, _: SuperAdmin, svc: PlatformServiceDep, session: DbSession,
):
    raise ForbiddenError(
        "Subscriptions cannot be assigned directly. "
        "Generate an invoice and record payment, or use /payments/verify."
    )


@router.put("/companies/{company_id}/subscription")
async def update_subscription(
    company_id: int, payload: UpdateSubscriptionRequest,
    _: SuperAdmin, svc: PlatformServiceDep, session: DbSession,
):
    if not payload.cancel_at_period_end:
        raise ForbiddenError("Direct plan changes are disabled.")
    sub = await svc.cancel_subscription(company_id)
    await session.commit()
    return {"data": {"id": sub.id, "cancel_at_period_end": True}}


@router.get("/my-subscription")
async def my_subscription(
    company: BillingCompany, current_user: CurrentUser, svc: PlatformServiceDep,
):
    sub = await svc.get_subscription(company.id)
    return {
        "data": sub,
        "company": {
            "id": company.id,
            "name": company.name,
            "billing_email": company.billing_email,
            "billing_phone": company.billing_phone,
            "is_active": company.is_active,
        },
    }


@router.get("/plans")
async def list_plans(current_user: CurrentUser, svc: PlatformServiceDep):
    from app.models.billing import SubscriptionPlan as SP
    stmt = select(SP).order_by(SP.price.asc())
    if current_user.role.value != "SUPER_ADMIN":
        stmt = stmt.where(SP.is_active.is_(True))
    rows = (await svc.session.execute(stmt)).scalars().all()
    return [
        {
            "id": p.id, "name": p.name, "code": p.code,
            "price": float(p.price),
            "per_employee_price": float(p.per_employee_price),
            "per_user_pricing": p.per_user_pricing,
            "included_employees": p.included_employees,
            "max_employees": p.max_employees,
            "max_admins": p.max_admins,
            "trial_days": p.trial_days,
            "interval": p.interval.value if hasattr(p.interval, "value") else p.interval,
            "currency": p.currency,
            "features": p.features,
            "service_prices": p.service_prices,
            "is_active": p.is_active,
        }
        for p in rows
    ]


@router.post(
    "/companies/{company_id}/billing-preview",
    response_model=BillingQuoteOut,
)
async def preview_company_billing(
    company_id: int, payload: PreviewBillingRequest,
    _: SuperAdmin, svc: PlatformServiceDep,
):
    from app.services.billing_calculator import BillingCalculator
    plan = await svc.session.get(SubscriptionPlan, payload.plan_id)
    if not plan:
        raise NotFoundError("Plan not found")
    quote = await BillingCalculator(svc.session).quote(
        plan=plan,
        company_id=company_id,
        selected_services=payload.selected_services,
        employee_count=payload.employee_count,
    )
    return quote.to_dict()


@router.get("/offers")
async def list_platform_offers(_: SuperAdmin, svc: PlatformServiceDep):
    return {"data": await svc.list_offers()}


@router.post("/offers", status_code=201)
async def create_platform_offer(
    payload: PlatformOfferCreate,
    actor: SuperAdmin,
    svc: PlatformServiceDep,
    session: DbSession,
):
    offer = await svc.create_offer(payload.model_dump(), actor.id)
    await session.commit()
    return {"data": offer}


@router.patch("/offers/{offer_id}")
async def update_platform_offer(
    offer_id: int,
    payload: PlatformOfferUpdate,
    _: SuperAdmin,
    svc: PlatformServiceDep,
    session: DbSession,
):
    offer = await svc.update_offer(
        offer_id, payload.model_dump(exclude_unset=True)
    )
    await session.commit()
    return {"data": offer}


@router.get("/offers/{offer_id}/responses")
async def list_offer_responses(offer_id: int, _: SuperAdmin, svc: PlatformServiceDep):
    return {"data": await svc.list_offer_responses(offer_id)}


@router.get("/social/overview")
async def social_overview(_: SuperAdmin, session: DbSession):
    from app.services import platform_social_service as social

    return {"data": {
        "channels": social.channel_status(),
        "settings": await social.read_settings(session),
        "posts": await social.list_posts(session),
        "funnel": await social.marketing_funnel(session),
    }}


@router.post("/social/linkedin/verify")
async def verify_linkedin(_: SuperAdmin):
    from app.services.social_publisher import verify_linkedin_connection

    return {"data": await verify_linkedin_connection()}


@router.post("/social/media")
async def upload_social_media(request: Request, _: SuperAdmin, file: UploadFile = File(...)):
    from pathlib import Path
    from uuid import uuid4
    from app.services.platform_social_service import social_media_url

    allowed = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
    extension = allowed.get(file.content_type)
    if not extension:
        raise BadRequestError("Upload a JPEG, PNG or WebP image")
    content = await file.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024:
        raise BadRequestError("Images must be at most 5 MB")
    if not content:
        raise BadRequestError("The image is empty")
    valid = (
        extension == ".jpg" and content.startswith(b"\xff\xd8\xff")
        or extension == ".png" and content.startswith(b"\x89PNG\r\n\x1a\n")
        or extension == ".webp" and content.startswith(b"RIFF") and content[8:12] == b"WEBP"
    )
    if not valid:
        raise BadRequestError("The uploaded file does not match its image type")
    folder = Path("uploads/social")
    folder.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    (folder / filename).write_bytes(content)
    return {"data": {"url": social_media_url(str(request.base_url), filename)}}


@router.post("/social/automation/tick")
async def social_automation_tick(session: DbSession, authorization: str | None = Header(default=None)):
    from app.services import platform_social_service as social

    expected = settings.N8N_SOCIAL_WEBHOOK_TOKEN
    if not expected or not authorization or not compare_digest(
        authorization.encode(), f"Bearer {expected}".encode(),
    ):
        raise ForbiddenError("Invalid social automation token")
    published = await social.publish_due(session)
    promotion = await social.run_auto_promotion(session)
    await session.commit()
    return {"data": {"scheduled_processed": published, "promotion_id": promotion["id"] if promotion else None}}


@router.post("/social/automation/validate")
async def validate_social_webhook(
    request: Request,
    timestamp: str | None = Header(default=None, alias="X-RubicHR-Timestamp"),
    nonce: str | None = Header(default=None, alias="X-RubicHR-Nonce"),
    signature: str | None = Header(default=None, alias="X-RubicHR-Signature"),
):
    from app.services.social_publisher import validate_social_webhook

    return {"valid": validate_social_webhook(await request.body(), timestamp, nonce, signature)}


@router.post("/social/n8n/probe")
async def probe_social_webhook(_: SuperAdmin):
    from app.services.social_publisher import probe_n8n_webhook

    return {"data": await probe_n8n_webhook()}


class SocialCallback(BaseModel):
    status: Literal["published", "failed", "rejected"]
    message: str | None = Field(default=None, max_length=300)


@router.post("/social/automation/callback/{post_id}")
async def social_automation_callback(
    post_id: int, payload: SocialCallback,
    authorization: str | None = Header(default=None),
):
    from app.db.session import SessionLocal, retry_closed_transport
    from app.services import platform_social_service as social
    from app.services.social_publisher import valid_social_callback

    token = authorization.removeprefix("Bearer ") if authorization else None
    if not valid_social_callback(post_id, token):
        raise ForbiddenError("Invalid social callback token")
    async def save():
        async with SessionLocal() as session:
            post = await social.complete_n8n_post(session, post_id, payload.status, payload.message)
            await session.commit()
        return {"data": post}

    return await retry_closed_transport(save)


@router.post("/social/posts", status_code=201)
async def create_social_post(payload: SocialPostCreate, actor: SuperAdmin, session: DbSession):
    from app.services import platform_social_service as social

    post = await social.create_post(session, payload.model_dump(), actor.id)
    await session.commit()
    return {"data": post}


@router.patch("/social/posts/{post_id}")
async def update_social_post(
    post_id: int, payload: SocialPostUpdate, _: SuperAdmin, session: DbSession,
):
    from app.services import platform_social_service as social

    post = await social.update_post(session, post_id, payload.model_dump(exclude_unset=True))
    await session.commit()
    return {"data": post}


@router.delete("/social/posts/{post_id}")
async def delete_social_post(post_id: int, _: SuperAdmin, session: DbSession):
    from app.services import platform_social_service as social

    await social.delete_post(session, post_id)
    await session.commit()
    return {"data": {"deleted": True}}


@router.post("/social/posts/{post_id}/publish")
async def publish_social_post(post_id: int, _: SuperAdmin, session: DbSession):
    from app.services import platform_social_service as social

    post = await social.publish_by_id(session, post_id)
    await session.commit()
    return {"data": post}


@router.put("/social/settings")
async def update_social_settings(payload: SocialSettingsUpdate, _: SuperAdmin, session: DbSession):
    from app.services import platform_social_service as social

    data = await social.update_settings(session, payload.model_dump(exclude_unset=True))
    await session.commit()
    return {"data": data}


@router.post("/social/generate")
async def generate_social_copy(_: SuperAdmin, session: DbSession):
    from app.services import platform_social_service as social

    content = await social.generate_promo(session, advance=True)
    await session.commit()
    return {"data": {"content": content}}


@router.post("/social/auto-run")
async def run_social_auto_promotion(_: SuperAdmin, session: DbSession):
    from app.services import platform_social_service as social

    post = await social.run_auto_promotion(session, force=True)
    await session.commit()
    return {"data": post}


@router.get("/my-offers")
async def list_company_offers(
    company: BillingCompany, current_user: CurrentUser, svc: PlatformServiceDep,
):
    from app.models.user import UserRole

    if current_user.role not in {
        UserRole.company_admin, UserRole.admin, UserRole.hr_admin,
    }:
        raise ForbiddenError("Only company administrators can view platform offers")
    return {"data": await svc.list_company_offers(company.id)}


@router.post("/my-offers/{offer_id}/response")
async def respond_to_platform_offer(
    offer_id: int,
    payload: OfferResponseRequest,
    company: BillingCompany,
    current_user: CurrentUser,
    svc: PlatformServiceDep,
    session: DbSession,
):
    from app.models.user import UserRole

    if current_user.role not in {
        UserRole.company_admin, UserRole.admin, UserRole.hr_admin,
    }:
        raise ForbiddenError("Only company administrators can respond to platform offers")
    response = await svc.respond_to_offer(
        company.id, offer_id, current_user.id, payload.status
    )
    await session.commit()
    return {"data": response}