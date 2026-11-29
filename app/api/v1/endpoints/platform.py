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

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import select

from app.api.deps import (
    CurrentCompany, CurrentUser, DbSession, PlatformServiceDep, SuperAdmin,
)
from app.exceptions import ForbiddenError, NotFoundError
from app.models.billing import CompanySubscription, SubscriptionPlan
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
from app.services.platform_service import PlatformService

router = APIRouter(prefix="/platform", tags=["Platform"])


class UpdateServicesRequest(BaseModel):
    selected_services: list[str]


# ─────────────────────────────────────────────────────────────
# Stats
# ─────────────────────────────────────────────────────────────
@router.get("/stats")
async def get_stats(_: SuperAdmin, svc: PlatformServiceDep):
    return await svc.stats()


# ─────────────────────────────────────────────────────────────
# Companies
# ─────────────────────────────────────────────────────────────
@router.get("/companies", response_model=CompanyListOut)
async def list_companies(
    _: SuperAdmin, svc: PlatformServiceDep,
    q: str | None = None, page: int = 1, size: int = 50,
):
    result = await svc.list_companies(q=q, page=page, size=size)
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
                "is_active": getattr(c, "is_active", True),
                "created_at": c.created_at.isoformat() if getattr(c, "created_at", None) else None,
            },
            "subscription": sub_dict,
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


@router.put("/companies/{company_id}")
async def update_company(
    company_id: int, payload: UpdateCompanyRequest,
    _: SuperAdmin, svc: PlatformServiceDep, session: DbSession,
):
    company = await svc.update_company(company_id, payload.model_dump(exclude_unset=True))
    await session.commit()
    return {"data": {"id": company.id, "name": company.name}}


@router.put("/companies/{company_id}/services")
async def update_company_services(
    company_id: int, payload: UpdateServicesRequest,
    _: SuperAdmin, session: DbSession,
):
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

    services = payload.selected_services
    if "core_hr" not in services:
        services.append("core_hr")
    sub.selected_services = services
    await session.commit()
    return {"success": True, "selected_services": sub.selected_services}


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
    company: CurrentCompany, current_user: CurrentUser, svc: PlatformServiceDep,
):
    sub = await svc.get_subscription(company.id)
    return {"data": sub}


@router.get("/plans")
async def list_plans(_: CurrentUser, svc: PlatformServiceDep):
    from app.models.billing import SubscriptionPlan as SP
    rows = (await svc.session.execute(select(SP).where(SP.is_active == True))).scalars().all()
    return [
        {
            "id": p.id, "name": p.name, "code": p.code,
            "per_employee_price": float(p.per_employee_price),
            "included_employees": p.included_employees,
            "interval": p.interval.value if hasattr(p.interval, "value") else p.interval,
            "currency": p.currency,
            "features": p.features,
            "service_prices": p.service_prices,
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
        plan=plan, company_id=company_id, selected_services=payload.selected_services,
    )
    return quote.to_dict()