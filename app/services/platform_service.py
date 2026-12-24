# import re
# import secrets
# from datetime import date, datetime, timedelta

# from sqlalchemy import func, select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.core.security import hash_password
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.audit import ActivityLog
# from app.models.billing import (
#     CompanySubscription, Invoice, InvoiceStatus, Payment, PaymentStatus, 
#     SubscriptionPlan, SubscriptionStatus
# )
# from app.models.company import Company
# from app.models.user import User, UserRole


# class PlatformService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     async def list_companies(
#         self, q: str | None = None, active: bool | None = None, page: int = 1, size: int = 20
#     ) -> tuple[list[Company], int]:
#         stmt = select(Company)
#         if q:
#             like = f"%{q.strip()}%"
#             stmt = stmt.where(
#                 Company.name.ilike(like) | 
#                 Company.slug.ilike(like) | 
#                 Company.domain.ilike(like)
#             )
#         if active is not None:
#             stmt = stmt.where(Company.is_active == active)
            
#         count_stmt = select(func.count()).select_from(stmt.subquery())
#         total = (await self.session.execute(count_stmt)).scalar_one()
        
#         stmt = stmt.order_by(Company.created_at.desc()).offset((page - 1) * size).limit(size)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return list(rows), total

#     async def create_company(self, data: dict, actor_id: int) -> tuple[Company, str | None]:
#         # 1. Sanitize and validate slug
#         slug = data["slug"].strip().lower()
#         data["slug"] = slug 
#         domain = data.get("domain")
        
#         exists = (await self.session.execute(
#             select(Company.id).where(Company.slug == slug)
#         )).scalar_one_or_none()
#         if exists:
#             raise BadRequestError("Company slug already in use")
            
#         if domain:
#             domain_exists = (await self.session.execute(
#                 select(Company.id).where(Company.domain == domain)
#             )).scalar_one_or_none()
#             if domain_exists:
#                 raise BadRequestError("Company domain already in use")

#         # 2. Pop non-model fields
#         plan_id = data.pop("plan_id", None)
#         owner_name = data.pop("owner_name", None)
#         owner_email = data.pop("owner_email", None)
#         owner_password = data.pop("owner_password", None)

#         # 3. Create Company
#         company = Company(**{k: v for k, v in data.items() if v is not None})
#         self.session.add(company)
#         await self.session.flush()

#         password_used = None

#         # 4. Create Owner (HR Admin)
#         if owner_email:
#             pw = owner_password or secrets.token_urlsafe(12)
#             password_used = pw
            
#             user = User(
#                 name=owner_name or "Company Admin",
#                 email=owner_email.lower(),
#                 hashed_password=hash_password(pw),
#                 role=UserRole.hr_admin,
#                 company_id=company.id,
#                 is_active=True,
#             )
#             self.session.add(user)
#             await self.session.flush() # ✅ Flush to get the user ID
            
#             # ✅ Generate the Employee ID for the HR Admin
#             user.employee_id = f"HR{user.id:05d}"

#         # 5. Create Active Subscription
#         if plan_id:
#             plan = await self.session.get(SubscriptionPlan, plan_id)
#             if plan and plan.is_active:
#                 today = date.today()
#                 delta = timedelta(days=365) if plan.interval.value == "yearly" else timedelta(days=30)
                
#                 sub = CompanySubscription(
#                     company_id=company.id,
#                     plan_id=plan.id,
#                     status=SubscriptionStatus.active,
#                     current_period_start=today,
#                     current_period_end=today + delta,
#                 )
#                 self.session.add(sub)

#         await self._audit(actor_id, company.id, "company", "create", "Company", company.id,
#                           {"after": {"name": company.name, "slug": company.slug, "domain": domain}})
        
#         return company, password_used

#     async def update_company(self, company_id: int, data: dict, actor_id: int) -> Company:
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
            
#         before = {k: getattr(company, k) for k in data if hasattr(company, k)}
#         for k, v in data.items():
#             if v is not None and hasattr(company, k):
#                 setattr(company, k, v)
#         after = {k: getattr(company, k) for k in data if hasattr(company, k)}
        
#         await self._audit(actor_id, company.id, "company", "update", "Company", company.id, {"before": before, "after": after})
#         return company

#     async def list_plans(self, active_only: bool = False) -> list[SubscriptionPlan]:
#         stmt = select(SubscriptionPlan)
#         if active_only:
#             stmt = stmt.where(SubscriptionPlan.is_active.is_(True))
#         return list((await self.session.execute(stmt.order_by(SubscriptionPlan.price))).scalars().all())

#     async def create_plan(self, data: dict) -> SubscriptionPlan:
#         code = data["code"].strip().lower()
#         exists = (await self.session.execute(select(SubscriptionPlan.id).where(SubscriptionPlan.code == code))).scalar_one_or_none()
#         if exists:
#             raise BadRequestError("Plan code already exists")
#         plan = SubscriptionPlan(code=code, **{k: v for k, v in data.items() if k != "code"})
#         self.session.add(plan)
#         await self.session.flush()
#         return plan

#     async def update_plan(self, plan_id: int, data: dict) -> SubscriptionPlan:
#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan:
#             raise NotFoundError("Plan not found")
#         for k, v in data.items():
#             if v is not None and hasattr(plan, k):
#                 setattr(plan, k, v)
#         return plan

#     async def assign_subscription(self, company_id: int, data: dict, actor_id: int) -> CompanySubscription:
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
#         plan = await self.session.get(SubscriptionPlan, data["plan_id"])
#         if not plan or not plan.is_active:
#             raise BadRequestError("Plan not found or inactive")

#         sub = (await self.session.execute(select(CompanySubscription).where(CompanySubscription.company_id == company_id))).scalar_one_or_none()
#         today = date.today()
#         trial = data.get("trial", True) and plan.trial_days > 0
#         trial_days = data.get("trial_days") or plan.trial_days
#         status = SubscriptionStatus.trialing if trial else SubscriptionStatus.active
#         period_start = data.get("current_period_start") or today
#         delta = timedelta(days=trial_days) if trial else (timedelta(days=365) if plan.interval.value == "yearly" else timedelta(days=30))
#         period_end = data.get("current_period_end") or (period_start + delta)

#         if sub:
#             sub.plan_id = plan.id
#             sub.status = status
#             sub.current_period_start = period_start
#             sub.current_period_end = period_end
#             sub.trial_ends_at = (period_start + timedelta(days=trial_days)) if trial else None
#             sub.cancel_at_period_end = False
#         else:
#             sub = CompanySubscription(
#                 company_id=company_id, 
#                 plan_id=plan.id, 
#                 status=status, 
#                 current_period_start=period_start, 
#                 current_period_end=period_end, 
#                 trial_ends_at=(period_start + timedelta(days=trial_days)) if trial else None
#             )
#             self.session.add(sub)
#             await self.session.flush()

#         await self._audit(actor_id, company_id, "subscription", "assign", "CompanySubscription", sub.id, {"plan": plan.code, "status": status.value})
#         return sub

#     async def generate_invoice(self, company_id: int, actor_id: int) -> Invoice:
#         sub = (await self.session.execute(select(CompanySubscription).where(CompanySubscription.company_id == company_id))).scalar_one_or_none()
#         if not sub:
#             raise BadRequestError("Company has no subscription")
#         plan = await self.session.get(SubscriptionPlan, sub.plan_id)
#         if not plan:
#             raise BadRequestError("Plan missing")

#         period_start, period_end = sub.current_period_start, sub.current_period_end
#         desc = f"{plan.name} plan · {period_start.isoformat()} → {period_end.isoformat()}"
#         line_items = [{"description": desc, "quantity": 1, "unit_price": float(plan.price), "amount": float(plan.price)}]
#         subtotal = float(plan.price)
#         tax = round(subtotal * 0.18, 2)
#         total = subtotal + tax

#         number = await self._next_invoice_number()
#         invoice = Invoice(
#             number=number, company_id=company_id, subscription_id=sub.id, 
#             status=InvoiceStatus.open, currency=plan.currency, subtotal=subtotal, 
#             tax=tax, total=total, amount_paid=0, line_items=line_items, 
#             due_at=period_start + timedelta(days=7)
#         )
#         self.session.add(invoice)
#         await self.session.flush()
#         await self._audit(actor_id, company_id, "billing", "invoice.create", "Invoice", invoice.id, {"number": number, "total": total})
#         return invoice

#     async def record_payment(self, data: dict, actor_id: int) -> Payment:
#         invoice = await self.session.get(Invoice, data["invoice_id"])
#         if not invoice:
#             raise NotFoundError("Invoice not found")
#         if invoice.status == InvoiceStatus.void:
#             raise BadRequestError("Invoice is void")

#         payment = Payment(
#             invoice_id=invoice.id, company_id=invoice.company_id, 
#             amount=data["amount"], currency=invoice.currency, 
#             method=data.get("method", "manual"), status=PaymentStatus.succeeded, 
#             reference=data.get("reference"), notes=data.get("notes")
#         )
#         self.session.add(payment)

#         invoice.amount_paid = float(invoice.amount_paid) + float(data["amount"])
#         if invoice.amount_paid >= invoice.total:
#             invoice.status = InvoiceStatus.paid
#             invoice.paid_at = datetime.utcnow()
#         await self.session.flush()

#         await self._audit(actor_id, invoice.company_id, "billing", "payment.record", "Payment", payment.id, {"invoice": invoice.number, "amount": float(data["amount"])})
#         return payment

#     async def list_invoices(self, company_id: int | None = None, status: InvoiceStatus | None = None, page: int = 1, size: int = 20) -> tuple[list[Invoice], int]:
#         stmt = select(Invoice)
#         if company_id: stmt = stmt.where(Invoice.company_id == company_id)
#         if status: stmt = stmt.where(Invoice.status == status)
#         total = (await self.session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
#         stmt = stmt.order_by(Invoice.issued_at.desc()).offset((page - 1) * size).limit(size)
#         return list((await self.session.execute(stmt)).scalars().all()), total

#     async def list_payments(self, page: int = 1, size: int = 20) -> tuple[list[Payment], int]:
#         total = (await self.session.execute(select(func.count()).select_from(Payment))).scalar_one()
#         stmt = select(Payment).order_by(Payment.created_at.desc()).offset((page - 1) * size).limit(size)
#         return list((await self.session.execute(stmt)).scalars().all()), total

#     async def stats(self) -> dict:
#         total_c = (await self.session.execute(select(func.count()).select_from(Company))).scalar_one()
#         active_c = (await self.session.execute(select(func.count()).select_from(Company).where(Company.is_active.is_(True)))).scalar_one()
#         trialing = (await self.session.execute(select(func.count()).select_from(CompanySubscription).where(CompanySubscription.status == SubscriptionStatus.trialing))).scalar_one()
#         past_due = (await self.session.execute(select(func.count()).select_from(CompanySubscription).where(CompanySubscription.status == SubscriptionStatus.past_due))).scalar_one()
        
#         rows = (await self.session.execute(
#             select(SubscriptionPlan.price, SubscriptionPlan.interval)
#             .join(CompanySubscription, CompanySubscription.plan_id == SubscriptionPlan.id)
#             .where(CompanySubscription.status == SubscriptionStatus.active)
#         )).all()
#         mrr = sum(float(price) if interval.value == "monthly" else float(price) / 12 for price, interval in rows)
        
#         inv_stats = (await self.session.execute(select(func.sum(Invoice.total), func.sum(Invoice.amount_paid)))).one()
#         total_invoiced, total_paid = float(inv_stats[0] or 0), float(inv_stats[1] or 0)
        
#         return {
#             "total_companies": total_c, "active_companies": active_c, 
#             "trialing": trialing, "past_due": past_due, 
#             "mrr": round(mrr, 2), "arr": round(mrr * 12, 2), 
#             "total_invoiced": round(total_invoiced, 2), "total_paid": round(total_paid, 2), 
#             "outstanding": round(max(total_invoiced - total_paid, 0), 2)
#         }

#     async def _next_invoice_number(self) -> str:
#         year = datetime.utcnow().year
#         prefix = f"INV-{year}-"
#         last = (await self.session.execute(
#             select(Invoice.number)
#             .where(Invoice.number.like(f"{prefix}%"))
#             .order_by(Invoice.id.desc())
#             .limit(1)
#         )).scalar_one_or_none()
#         seq = 1
#         if last:
#             m = re.search(r"(\d+)$", last)
#             if m: seq = int(m.group(1)) + 1
#         return f"{prefix}{seq:05d}"

#     async def _audit(self, actor_id: int | None, company_id: int | None, module: str, action: str, entity: str, entity_id: int | None, diff: dict) -> None:
#         self.session.add(ActivityLog(
#             company_id=company_id, actor_id=actor_id, module=module, 
#             action=action, entity=entity, entity_id=entity_id, diff=diff
#         ))







# import re
# import secrets
# from datetime import date, datetime, timedelta

# from sqlalchemy import func, select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.core.security import hash_password
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.audit import ActivityLog
# from app.models.billing import (
#     CompanySubscription, Invoice, InvoiceStatus, Payment, PaymentStatus, 
#     SubscriptionPlan, SubscriptionStatus
# )
# from app.models.company import Company
# from app.models.user import User, UserRole


# class PlatformService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     async def _count_users(self, company_id: int, role: UserRole) -> int:
#         stmt = select(func.count()).select_from(User).where(User.company_id == company_id, User.role == role)
#         return (await self.session.execute(stmt)).scalar_one()

#     async def list_companies(
#         self, q: str | None = None, active: bool | None = None, page: int = 1, size: int = 20
#     ) -> tuple[list[Company], int]:
#         stmt = select(Company)
#         if q:
#             like = f"%{q.strip()}%"
#             stmt = stmt.where(
#                 Company.name.ilike(like) | 
#                 Company.slug.ilike(like) | 
#                 Company.domain.ilike(like)
#             )
#         if active is not None:
#             stmt = stmt.where(Company.is_active == active)
            
#         count_stmt = select(func.count()).select_from(stmt.subquery())
#         total = (await self.session.execute(count_stmt)).scalar_one()
        
#         stmt = stmt.order_by(Company.created_at.desc()).offset((page - 1) * size).limit(size)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return list(rows), total

#     async def create_company(self, data: dict, actor_id: int) -> tuple[Company, dict]:
#         # 1. Sanitize and validate slug
#         slug = data["slug"].strip().lower()
#         data["slug"] = slug 
#         domain = data.get("domain")
        
#         exists = (await self.session.execute(select(Company.id).where(Company.slug == slug))).scalar_one_or_none()
#         if exists:
#             raise BadRequestError("Company slug already in use")
            
#         if domain:
#             domain_exists = (await self.session.execute(select(Company.id).where(Company.domain == domain))).scalar_one_or_none()
#             if domain_exists:
#                 raise BadRequestError("Company domain already in use")

#         # 2. Pop user fields
#         plan_id = data.pop("plan_id", None)
        
#         owner_name = data.pop("owner_name", None)
#         owner_email = data.pop("owner_email", None)
#         owner_password = data.pop("owner_password", None)
        
#         hr_name = data.pop("hr_name", None)
#         hr_email = data.pop("hr_email", None)
#         hr_password = data.pop("hr_password", None)

#         # 3. Create Company
#         company = Company(**{k: v for k, v in data.items() if v is not None})
#         self.session.add(company)
#         await self.session.flush()

#         credentials = {}

#         # 4. Create Company Admin (Admin Role)
#         if owner_email:
#             pw = owner_password or secrets.token_urlsafe(12)
#             credentials["admin"] = {"email": owner_email, "password": pw}
            
#             user = User(
#                 name=owner_name or "Company Admin",
#                 email=owner_email.lower(),
#                 hashed_password=hash_password(pw),
#                 role=UserRole.admin, # ✅ Admin Role
#                 company_id=company.id,
#                 is_active=True,
#             )
#             self.session.add(user)
#             await self.session.flush() 
            
#             # ✅ Generate ADM00001 ID
#             count = await self._count_users(company.id, UserRole.admin)
#             user.employee_id = f"ADM{count + 1:05d}"

#         # 5. Create HR Admin (HR Role)
#         if hr_email:
#             pw = hr_password or secrets.token_urlsafe(12)
#             credentials["hr"] = {"email": hr_email, "password": pw}
            
#             user = User(
#                 name=hr_name or "HR Admin",
#                 email=hr_email.lower(),
#                 hashed_password=hash_password(pw),
#                 role=UserRole.hr_admin, # ✅ HR Admin Role
#                 company_id=company.id,
#                 is_active=True,
#             )
#             self.session.add(user)
#             await self.session.flush()
            
#             # ✅ Generate HR00001 ID
#             count = await self._count_users(company.id, UserRole.hr_admin)
#             user.employee_id = f"HR{count + 1:05d}"

#         # 6. Create Active Subscription (if plan provided)
#         if plan_id:
#             plan = await self.session.get(SubscriptionPlan, plan_id)
#             if plan and plan.is_active:
#                 today = date.today()
#                 delta = timedelta(days=365) if plan.interval.value == "yearly" else timedelta(days=30)
                
#                 sub = CompanySubscription(
#                     company_id=company.id,
#                     plan_id=plan.id,
#                     status=SubscriptionStatus.active,
#                     current_period_start=today,
#                     current_period_end=today + delta,
#                 )
#                 self.session.add(sub)

#         await self._audit(actor_id, company.id, "company", "create", "Company", company.id,
#                           {"after": {"name": company.name, "slug": company.slug, "domain": domain}})
        
#         return company, credentials

#     async def update_company(self, company_id: int, data: dict, actor_id: int) -> Company:
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
            
#         before = {k: getattr(company, k) for k in data if hasattr(company, k)}
#         for k, v in data.items():
#             if v is not None and hasattr(company, k):
#                 setattr(company, k, v)
#         after = {k: getattr(company, k) for k in data if hasattr(company, k)}
        
#         await self._audit(actor_id, company.id, "company", "update", "Company", company.id, {"before": before, "after": after})
#         return company

#     async def list_plans(self, active_only: bool = False) -> list[SubscriptionPlan]:
#         stmt = select(SubscriptionPlan)
#         if active_only:
#             stmt = stmt.where(SubscriptionPlan.is_active.is_(True))
#         return list((await self.session.execute(stmt.order_by(SubscriptionPlan.price))).scalars().all())

#     async def create_plan(self, data: dict) -> SubscriptionPlan:
#         code = data["code"].strip().lower()
#         exists = (await self.session.execute(select(SubscriptionPlan.id).where(SubscriptionPlan.code == code))).scalar_one_or_none()
#         if exists:
#             raise BadRequestError("Plan code already exists")
#         plan = SubscriptionPlan(code=code, **{k: v for k, v in data.items() if k != "code"})
#         self.session.add(plan)
#         await self.session.flush()
#         return plan

#     async def update_plan(self, plan_id: int, data: dict) -> SubscriptionPlan:
#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan:
#             raise NotFoundError("Plan not found")
#         for k, v in data.items():
#             if v is not None and hasattr(plan, k):
#                 setattr(plan, k, v)
#         return plan

#     async def assign_subscription(self, company_id: int, data: dict, actor_id: int) -> CompanySubscription:
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
#         plan = await self.session.get(SubscriptionPlan, data["plan_id"])
#         if not plan or not plan.is_active:
#             raise BadRequestError("Plan not found or inactive")

#         sub = (await self.session.execute(select(CompanySubscription).where(CompanySubscription.company_id == company_id))).scalar_one_or_none()
#         today = date.today()
#         trial = data.get("trial", True) and plan.trial_days > 0
#         trial_days = data.get("trial_days") or plan.trial_days
#         status = SubscriptionStatus.trialing if trial else SubscriptionStatus.active
#         period_start = data.get("current_period_start") or today
#         delta = timedelta(days=trial_days) if trial else (timedelta(days=365) if plan.interval.value == "yearly" else timedelta(days=30))
#         period_end = data.get("current_period_end") or (period_start + delta)

#         if sub:
#             sub.plan_id = plan.id
#             sub.status = status
#             sub.current_period_start = period_start
#             sub.current_period_end = period_end
#             sub.trial_ends_at = (period_start + timedelta(days=trial_days)) if trial else None
#             sub.cancel_at_period_end = False
#         else:
#             sub = CompanySubscription(
#                 company_id=company_id, 
#                 plan_id=plan.id, 
#                 status=status, 
#                 current_period_start=period_start, 
#                 current_period_end=period_end, 
#                 trial_ends_at=(period_start + timedelta(days=trial_days)) if trial else None
#             )
#             self.session.add(sub)
#             await self.session.flush()

#         await self._audit(actor_id, company_id, "subscription", "assign", "CompanySubscription", sub.id, {"plan": plan.code, "status": status.value})
#         return sub

#     async def generate_invoice(self, company_id: int, actor_id: int) -> Invoice:
#         sub = (await self.session.execute(select(CompanySubscription).where(CompanySubscription.company_id == company_id))).scalar_one_or_none()
#         if not sub:
#             raise BadRequestError("Company has no subscription")
#         plan = await self.session.get(SubscriptionPlan, sub.plan_id)
#         if not plan:
#             raise BadRequestError("Plan missing")

#         period_start, period_end = sub.current_period_start, sub.current_period_end
#         desc = f"{plan.name} plan · {period_start.isoformat()} → {period_end.isoformat()}"
#         line_items = [{"description": desc, "quantity": 1, "unit_price": float(plan.price), "amount": float(plan.price)}]
#         subtotal = float(plan.price)
#         tax = round(subtotal * 0.18, 2)
#         total = subtotal + tax

#         number = await self._next_invoice_number()
#         invoice = Invoice(
#             number=number, company_id=company_id, subscription_id=sub.id, 
#             status=InvoiceStatus.open, currency=plan.currency, subtotal=subtotal, 
#             tax=tax, total=total, amount_paid=0, line_items=line_items, 
#             due_at=period_start + timedelta(days=7)
#         )
#         self.session.add(invoice)
#         await self.session.flush()
#         await self._audit(actor_id, company_id, "billing", "invoice.create", "Invoice", invoice.id, {"number": number, "total": total})
#         return invoice

#     async def record_payment(self, data: dict, actor_id: int) -> Payment:
#         invoice = await self.session.get(Invoice, data["invoice_id"])
#         if not invoice:
#             raise NotFoundError("Invoice not found")
#         if invoice.status == InvoiceStatus.void:
#             raise BadRequestError("Invoice is void")

#         payment = Payment(
#             invoice_id=invoice.id, company_id=invoice.company_id, 
#             amount=data["amount"], currency=invoice.currency, 
#             method=data.get("method", "manual"), status=PaymentStatus.succeeded, 
#             reference=data.get("reference"), notes=data.get("notes")
#         )
#         self.session.add(payment)

#         invoice.amount_paid = float(invoice.amount_paid) + float(data["amount"])
#         if invoice.amount_paid >= invoice.total:
#             invoice.status = InvoiceStatus.paid
#             invoice.paid_at = datetime.utcnow()
#         await self.session.flush()

#         await self._audit(actor_id, invoice.company_id, "billing", "payment.record", "Payment", payment.id, {"invoice": invoice.number, "amount": float(data["amount"])})
#         return payment

#     async def list_invoices(self, company_id: int | None = None, status: InvoiceStatus | None = None, page: int = 1, size: int = 20) -> tuple[list[Invoice], int]:
#         stmt = select(Invoice)
#         if company_id: stmt = stmt.where(Invoice.company_id == company_id)
#         if status: stmt = stmt.where(Invoice.status == status)
#         total = (await self.session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
#         stmt = stmt.order_by(Invoice.issued_at.desc()).offset((page - 1) * size).limit(size)
#         return list((await self.session.execute(stmt)).scalars().all()), total

#     async def list_payments(self, page: int = 1, size: int = 20) -> tuple[list[Payment], int]:
#         total = (await self.session.execute(select(func.count()).select_from(Payment))).scalar_one()
#         stmt = select(Payment).order_by(Payment.created_at.desc()).offset((page - 1) * size).limit(size)
#         return list((await self.session.execute(stmt)).scalars().all()), total

#     async def stats(self) -> dict:
#         total_c = (await self.session.execute(select(func.count()).select_from(Company))).scalar_one()
#         active_c = (await self.session.execute(select(func.count()).select_from(Company).where(Company.is_active.is_(True)))).scalar_one()
#         trialing = (await self.session.execute(select(func.count()).select_from(CompanySubscription).where(CompanySubscription.status == SubscriptionStatus.trialing))).scalar_one()
#         past_due = (await self.session.execute(select(func.count()).select_from(CompanySubscription).where(CompanySubscription.status == SubscriptionStatus.past_due))).scalar_one()
        
#         rows = (await self.session.execute(
#             select(SubscriptionPlan.price, SubscriptionPlan.interval)
#             .join(CompanySubscription, CompanySubscription.plan_id == SubscriptionPlan.id)
#             .where(CompanySubscription.status == SubscriptionStatus.active)
#         )).all()
#         mrr = sum(float(price) if interval.value == "monthly" else float(price) / 12 for price, interval in rows)
        
#         inv_stats = (await self.session.execute(select(func.sum(Invoice.total), func.sum(Invoice.amount_paid)))).one()
#         total_invoiced, total_paid = float(inv_stats[0] or 0), float(inv_stats[1] or 0)
        
#         return {
#             "total_companies": total_c, "active_companies": active_c, 
#             "trialing": trialing, "past_due": past_due, 
#             "mrr": round(mrr, 2), "arr": round(mrr * 12, 2), 
#             "total_invoiced": round(total_invoiced, 2), "total_paid": round(total_paid, 2), 
#             "outstanding": round(max(total_invoiced - total_paid, 0), 2)
#         }

#     async def _next_invoice_number(self) -> str:
#         year = datetime.utcnow().year
#         prefix = f"INV-{year}-"
#         last = (await self.session.execute(
#             select(Invoice.number)
#             .where(Invoice.number.like(f"{prefix}%"))
#             .order_by(Invoice.id.desc())
#             .limit(1)
#         )).scalar_one_or_none()
#         seq = 1
#         if last:
#             m = re.search(r"(\d+)$", last)
#             if m: seq = int(m.group(1)) + 1
#         return f"{prefix}{seq:05d}"

#     async def _audit(self, actor_id: int | None, company_id: int | None, module: str, action: str, entity: str, entity_id: int | None, diff: dict) -> None:
#         self.session.add(ActivityLog(
#             company_id=company_id, actor_id=actor_id, module=module, 
#             action=action, entity=entity, entity_id=entity_id, diff=diff
#         ))



# # app/services/platform_service.py
# from datetime import datetime, timedelta
# from sqlalchemy import func, select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.core.security import hash_password
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import (
#     BillingInterval, Invoice, InvoiceStatus, Subscription, SubscriptionPlan,
#     SubscriptionStatus,
# )
# from app.models.company import Company
# from app.models.user import User, UserRole


# class PlatformService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     # ── helpers ─────────────────────────────────────────────
#     async def _next_invoice_number(self) -> str:
#         year = datetime.utcnow().year
#         count = (
#             await self.session.execute(
#                 select(func.count(Invoice.id)).where(
#                     func.year(Invoice.created_at) == year
#                 )
#             )
#         ).scalar_one()
#         return f"INV-{year}-{count + 1:05d}"

#     # ── company creation ───────────────────────────────────
#     async def create_company(self, payload, actor_id: int | None = None) -> dict:
#         # 1) slug / domain uniqueness
#         existing = (
#             await self.session.execute(
#                 select(Company.id).where(
#                     (Company.slug == payload.slug)
#                     | (Company.domain == payload.domain if payload.domain else False)
#                 )
#             )
#         ).first()
#         if existing:
#             raise BadRequestError("Company slug or domain already exists")

#         company = Company(
#             name=payload.name,
#             slug=payload.slug,
#             domain=payload.domain,
#             billing_email=payload.billing_email,
#             billing_phone=getattr(payload, "billing_phone", None),
#             timezone=getattr(payload, "timezone", "Asia/Kolkata"),
#             currency=getattr(payload, "currency", "INR"),
#             is_active=True,
#         )
#         self.session.add(company)
#         await self.session.flush()

#         created_users: list[dict] = []

#         # 2) Company admin
#         admin_pwd = payload.owner_password or self._generate_password()
#         admin = User(
#             name=payload.owner_name or "Company Admin",
#             email=payload.owner_email,
#             hashed_password=hash_password(admin_pwd),
#             role=UserRole.admin,
#             company_id=company.id,
#             is_active=True,
#         )
#         self.session.add(admin)
#         await self.session.flush()
#         admin.employee_id = f"ADM{admin.id:05d}"
#         created_users.append(
#             {"role": "admin", "email": admin.email, "password": admin_pwd, "name": admin.name}
#         )

#         # 3) HR admin (optional)
#         if getattr(payload, "hr_email", None):
#             hr_pwd = payload.hr_password or self._generate_password()
#             hr = User(
#                 name=payload.hr_name or "HR Admin",
#                 email=payload.hr_email,
#                 hashed_password=hash_password(hr_pwd),
#                 role=UserRole.hr_admin,
#                 company_id=company.id,
#                 is_active=True,
#             )
#             self.session.add(hr)
#             await self.session.flush()
#             hr.employee_id = f"HR{hr.id:05d}"
#             created_users.append(
#                 {"role": "hr", "email": hr.email, "password": hr_pwd, "name": hr.name}
#             )

#         # 4) Plan — create PENDING subscription + OPEN invoice (NOT active)
#         subscription = None
#         invoice = None
#         if payload.plan_id:
#             plan = await self.session.get(SubscriptionPlan, payload.plan_id)
#             if not plan or not plan.is_active:
#                 raise BadRequestError("Invalid or inactive plan")

#             now = datetime.utcnow()
#             trial_days = plan.trial_days or 0
#             period_end = now + timedelta(days=trial_days or 30)

#             subscription = Subscription(
#                 company_id=company.id,
#                 plan_id=plan.id,
#                 status=SubscriptionStatus.trialing if trial_days else SubscriptionStatus.past_due,
#                 current_period_start=now,
#                 current_period_end=period_end,
#                 trial_ends_at=(now + timedelta(days=trial_days)) if trial_days else None,
#             )
#             self.session.add(subscription)
#             await self.session.flush()

#             invoice = Invoice(
#                 company_id=company.id,
#                 subscription_id=subscription.id,
#                 number=await self._next_invoice_number(),
#                 status=InvoiceStatus.open,
#                 currency=plan.currency,
#                 subtotal=plan.price,
#                 total=plan.price,
#                 amount_paid=0,
#                 issued_at=now,
#                 due_at=period_end,
#             )
#             self.session.add(invoice)

#         # 5) Seed default roles / leave types for this company
#         from app.core.seed import seed_roles_for_company, seed_leave_types_for_company
#         await seed_roles_for_company(self.session, company.id)
#         await seed_leave_types_for_company(self.session, company.id)

#         await self.session.commit()
#         await self.session.refresh(company)

#         return {
#             "company": company,
#             "subscription": subscription,
#             "invoice": invoice,
#             "credentials": {"admin": created_users[0], **({"hr": created_users[1]} if len(created_users) > 1 else {})},
#         }

#     @staticmethod
#     def _generate_password(length: int = 10) -> str:
#         import secrets, string
#         alphabet = string.ascii_letters + string.digits
#         return "".join(secrets.choice(alphabet) for _ in range(length))





# # app/services/platform_service.py
# from __future__ import annotations

# import logging
# import secrets
# import string
# from datetime import datetime, timedelta

# from sqlalchemy import select, func
# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy.orm import selectinload

# from app.core.security import hash_password
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import (
#     BillingInterval,
#     Invoice,
#     Payment,
#     SubscriptionPlan,
#     CompanySubscription,
# )
# from app.models.company import Company
# from app.models.user import User, UserRole

# logger = logging.getLogger(__name__)


# def _gen_password(n: int = 10) -> str:
#     alphabet = string.ascii_letters + string.digits + "!@#$"
#     return "".join(secrets.choice(alphabet) for _ in range(n))


# def _interval_delta(plan: SubscriptionPlan) -> timedelta:
#     if plan.interval == BillingInterval.yearly:
#         return timedelta(days=365)
#     if getattr(BillingInterval, "quarterly", None) and plan.interval == BillingInterval.quarterly:
#         return timedelta(days=90)
#     return timedelta(days=30)


# class PlatformService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     # ────────────────────────────────────────────────────────
#     # Companies
#     # ────────────────────────────────────────────────────────
#     async def create_company(self, payload: dict) -> dict:
#         for field in ("slug", "domain"):
#             value = payload.get(field)
#             if not value:
#                 continue
#             exists = (
#                 await self.session.execute(
#                     select(Company.id).where(getattr(Company, field) == value)
#                 )
#             ).scalar_one_or_none()
#             if exists:
#                 raise BadRequestError(f"Company {field} already in use: {value}")

#         company = Company(
#             name=payload["name"],
#             slug=payload["slug"],
#             domain=payload.get("domain"),
#             billing_email=payload.get("billing_email"),
#             billing_phone=payload.get("billing_phone"),
#             timezone=payload.get("timezone", "Asia/Kolkata"),
#             currency=payload.get("currency", "INR"),
#             is_active=True,
#         )
#         self.session.add(company)
#         await self.session.flush()

#         from app.core.seed import seed_leave_types_for_company, seed_roles_for_company

#         await seed_leave_types_for_company(self.session, company.id)
#         await seed_roles_for_company(self.session, company.id)

#         credentials: dict = {}

#         owner_email = payload.get("owner_email")
#         if owner_email:
#             owner_password = payload.get("owner_password") or _gen_password()
#             admin = User(
#                 name=payload.get("owner_name") or f"{company.name} Admin",
#                 email=owner_email,
#                 hashed_password=hash_password(owner_password),
#                 role=UserRole.admin,
#                 is_active=True,
#                 company_id=company.id,
#             )
#             self.session.add(admin)
#             await self.session.flush()
#             admin.employee_id = f"ADM{admin.id:05d}"
#             credentials["admin"] = {"email": owner_email, "password": owner_password}

#         hr_email = payload.get("hr_email")
#         if hr_email:
#             hr_password = payload.get("hr_password") or _gen_password()
#             hr = User(
#                 name=payload.get("hr_name") or f"{company.name} HR",
#                 email=hr_email,
#                 hashed_password=hash_password(hr_password),
#                 role=UserRole.hr_admin,
#                 is_active=True,
#                 company_id=company.id,
#             )
#             self.session.add(hr)
#             await self.session.flush()
#             hr.employee_id = f"HR{hr.id:05d}"
#             credentials["hr"] = {"email": hr_email, "password": hr_password}

#         plan_id = payload.get("plan_id")
#         if plan_id:
#             try:
#                 await self.assign_subscription(
#                     company_id=company.id, plan_id=plan_id, trial=True
#                 )
#             except Exception as exc:
#                 logger.warning("Trial subscription failed for %s: %s", company.id, exc)

#         await self.session.flush()
#         return {"company": company, "credentials": credentials}

#     async def update_company(self, company_id: int, payload: dict) -> Company:
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
#         for field, value in payload.items():
#             if value is not None and hasattr(company, field):
#                 setattr(company, field, value)
#         await self.session.flush()
#         return company

#     async def get_company(self, company_id: int) -> dict:
#         company = (
#             await self.session.execute(
#                 select(Company)
#                 .options(
#                     selectinload(Company.subscription).selectinload(
#                         CompanySubscription.plan
#                     )
#                 )
#                 .where(Company.id == company_id)
#             )
#         ).scalar_one_or_none()
#         if not company:
#             raise NotFoundError("Company not found")

#         sub = company.subscription
#         if sub and not sub.plan:
#             sub.plan = await self.session.get(SubscriptionPlan, sub.plan_id)

#         return {"company": company, "subscription": sub}

#     async def list_companies(self, q: str | None = None, page: int = 1, size: int = 50):
#         stmt = (
#             select(Company)
#             .options(
#                 selectinload(Company.subscription).selectinload(
#                     CompanySubscription.plan
#                 )
#             )
#             .order_by(Company.id.desc())
#         )
#         if q:
#             like = f"%{q}%"
#             stmt = stmt.where(
#                 (Company.name.like(like))
#                 | (Company.slug.like(like))
#                 | (Company.domain.like(like))
#             )

#         count_stmt = select(func.count()).select_from(Company)
#         if q:
#             like = f"%{q}%"
#             count_stmt = count_stmt.where(
#                 (Company.name.like(like))
#                 | (Company.slug.like(like))
#                 | (Company.domain.like(like))
#             )
#         total = (await self.session.execute(count_stmt)).scalar_one()

#         stmt = stmt.offset((page - 1) * size).limit(size)
#         rows = (await self.session.execute(stmt)).scalars().all()

#         # Fallback: attach subscriptions manually if the relationship missed any
#         company_ids = [c.id for c in rows]
#         if company_ids:
#             manual_subs = (
#                 (
#                     await self.session.execute(
#                         select(CompanySubscription)
#                         .options(selectinload(CompanySubscription.plan))
#                         .where(CompanySubscription.company_id.in_(company_ids))
#                         .order_by(CompanySubscription.id.desc())
#                     )
#                 )
#                 .scalars()
#                 .all()
#             )
#             sub_by_company: dict[int, CompanySubscription] = {}
#             for s in manual_subs:
#                 if s.company_id not in sub_by_company:
#                     sub_by_company[s.company_id] = s
#             for c in rows:
#                 if getattr(c, "subscription", None) is None:
#                     try:
#                         c.subscription = sub_by_company.get(c.id)
#                     except Exception:
#                         pass

#         return {"items": rows, "page": page, "size": size, "total": total}

#     # ────────────────────────────────────────────────────────
#     # Subscriptions
#     # ────────────────────────────────────────────────────────
#     async def get_subscription(self, company_id: int) -> CompanySubscription | None:
#         return (
#             await self.session.execute(
#                 select(CompanySubscription)
#                 .options(selectinload(CompanySubscription.plan))
#                 .where(CompanySubscription.company_id == company_id)
#                 .order_by(CompanySubscription.id.desc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()

#     async def assign_subscription(
#         self,
#         company_id: int,
#         plan_id: int,
#         *,
#         trial: bool = False,
#         paid: bool = False,
#         razorpay_payment_id: str | None = None,
#         razorpay_order_id: str | None = None,
#     ) -> CompanySubscription:
#         if not trial and not paid:
#             raise BadRequestError(
#                 "Paid plans require a completed Razorpay payment. "
#                 "Use the /payments/verify endpoint."
#             )
#         if paid and not razorpay_payment_id:
#             raise BadRequestError("Paid activation requires razorpay_payment_id.")

#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan or not plan.is_active:
#             raise NotFoundError("Plan not found or inactive")

#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")

#         sub = await self.get_subscription(company_id)
#         now = datetime.utcnow()

#         if sub is None:
#             sub = CompanySubscription(company_id=company_id)
#             self.session.add(sub)

#         sub.plan_id = plan_id
#         sub.status = "trialing" if trial else "active"
#         sub.trial_ends_at = (
#             now + timedelta(days=plan.trial_days or 14) if trial else None
#         )
#         sub.current_period_start = now
#         sub.current_period_end = now + _interval_delta(plan)
#         sub.cancel_at_period_end = False

#         if razorpay_payment_id:
#             try:
#                 sub.last_payment_id = razorpay_payment_id
#                 sub.last_order_id = razorpay_order_id
#             except Exception:
#                 pass

#         await self.session.flush()
#         return sub

#     async def cancel_subscription(self, company_id: int) -> CompanySubscription:
#         sub = await self.get_subscription(company_id)
#         if not sub:
#             raise NotFoundError("No subscription to cancel")
#         sub.cancel_at_period_end = True
#         await self.session.flush()
#         return sub

#     # ────────────────────────────────────────────────────────
#     # Invoices
#     # ────────────────────────────────────────────────────────
#     async def generate_invoice(self, company_id: int) -> Invoice:
#         sub = await self.get_subscription(company_id)
#         if not sub:
#             raise BadRequestError("Company has no active subscription")

#         plan = await self.session.get(SubscriptionPlan, sub.plan_id)
#         if not plan:
#             raise NotFoundError("Plan missing")

#         last = (
#             await self.session.execute(
#                 select(Invoice).order_by(Invoice.id.desc()).limit(1)
#             )
#         ).scalar_one_or_none()
#         seq = (last.id if last else 0) + 1
#         number = f"INV-{datetime.utcnow():%Y%m}-{seq:05d}"

#         invoice = Invoice(
#             company_id=company_id,
#             subscription_id=sub.id,
#             number=number,
#             currency=plan.currency or "INR",
#             subtotal=plan.price,
#             tax=0,
#             total=plan.price,
#             amount_paid=0,
#             status="open",
#             issued_at=datetime.utcnow(),
#         )
#         self.session.add(invoice)
#         await self.session.flush()
#         return invoice

#     async def list_invoices(self, company_id: int | None = None):
#         stmt = select(Invoice).order_by(Invoice.id.desc())
#         if company_id:
#             stmt = stmt.where(Invoice.company_id == company_id)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return {"items": rows}

#     # ────────────────────────────────────────────────────────
#     # Payments
#     # ────────────────────────────────────────────────────────
#     async def record_payment(
#         self,
#         *,
#         company_id: int,
#         invoice_id: int | None,
#         amount: float,
#         method: str,
#         reference: str | None,
#         metadata: dict | None = None,
#     ) -> Payment:
#         if amount <= 0:
#             raise BadRequestError("Amount must be > 0")

#         if invoice_id:
#             invoice = await self.session.get(Invoice, invoice_id)
#             if not invoice:
#                 raise NotFoundError("Invoice not found")
#             invoice.amount_paid = float(invoice.amount_paid or 0) + amount
#             if invoice.amount_paid >= invoice.total:
#                 invoice.status = "paid"
#                 invoice.paid_at = datetime.utcnow()
#             elif invoice.amount_paid > 0:
#                 invoice.status = "partial"

#         payment = Payment(
#             company_id=company_id,
#             invoice_id=invoice_id,
#             amount=amount,
#             currency="INR",
#             method=method,
#             reference=reference,
#             status="succeeded",
#             meta=metadata or {},
#             paid_at=datetime.utcnow(),
#         )
#         self.session.add(payment)
#         await self.session.flush()
#         return payment

#     async def list_payments(self, company_id: int | None = None):
#         stmt = select(Payment).order_by(Payment.id.desc())
#         if company_id:
#             stmt = stmt.where(Payment.company_id == company_id)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return {"items": rows}

#     # ────────────────────────────────────────────────────────
#     # Plans
#     # ────────────────────────────────────────────────────────
#     async def list_plans(self):
#         rows = (
#             await self.session.execute(
#                 select(SubscriptionPlan)
#                 .where(SubscriptionPlan.is_active.is_(True))
#                 .order_by(SubscriptionPlan.price.asc())
#             )
#         ).scalars().all()
#         return {"items": rows}

#     async def create_plan(self, payload: dict) -> SubscriptionPlan:
#         plan = SubscriptionPlan(**payload)
#         self.session.add(plan)
#         await self.session.flush()
#         return plan

#     async def update_plan(self, plan_id: int, payload: dict) -> SubscriptionPlan:
#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan:
#             raise NotFoundError("Plan not found")
#         for k, v in payload.items():
#             if v is not None and hasattr(plan, k):
#                 setattr(plan, k, v)
#         await self.session.flush()
#         return plan

#     # ────────────────────────────────────────────────────────
#     # Stats
#     # ────────────────────────────────────────────────────────
#     async def stats(self) -> dict:
#         companies = (
#             await self.session.execute(select(func.count(Company.id)))
#         ).scalar_one()
#         active_subs = (
#             await self.session.execute(
#                 select(func.count(CompanySubscription.id)).where(
#                     CompanySubscription.status == "active"
#                 )
#             )
#         ).scalar_one()
#         trials = (
#             await self.session.execute(
#                 select(func.count(CompanySubscription.id)).where(
#                     CompanySubscription.status == "trialing"
#                 )
#             )
#         ).scalar_one()
#         mrr = (
#             await self.session.execute(
#                 select(func.coalesce(func.sum(SubscriptionPlan.price), 0))
#                 .join(
#                     CompanySubscription,
#                     CompanySubscription.plan_id == SubscriptionPlan.id,
#                 )
#                 .where(CompanySubscription.status == "active")
#             )
#         ).scalar_one()
#         return {
#             "companies": companies,
#             "active_subscriptions": active_subs,
#             "trialing_subscriptions": trials,
#             "mrr": float(mrr or 0),
#         }




# # app/services/platform_service.py
# from __future__ import annotations

# import logging
# import secrets
# import string
# from datetime import datetime, timedelta
# from decimal import Decimal

# from sqlalchemy import select, func
# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy.orm import selectinload

# from app.core.security import hash_password
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import (
#     BillingInterval,
#     CompanySubscription,
#     Invoice,
#     InvoiceStatus,
#     Payment,
#     PaymentStatus,
#     SubscriptionPlan,
#     SubscriptionStatus,
# )
# from app.models.company import Company
# from app.models.user import User, UserRole
# from app.services.invoice_service import InvoiceService

# logger = logging.getLogger(__name__)


# def _gen_password(n: int = 10) -> str:
#     alphabet = string.ascii_letters + string.digits + "!@#$"
#     return "".join(secrets.choice(alphabet) for _ in range(n))


# def _interval_delta(plan: SubscriptionPlan) -> timedelta:
#     if plan.interval == BillingInterval.yearly:
#         return timedelta(days=365)
#     if plan.interval == BillingInterval.quarterly:
#         return timedelta(days=90)
#     return timedelta(days=30)


# class PlatformService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     # ────────────────────────────────────────────────────────
#     # Companies
#     # ────────────────────────────────────────────────────────
#     async def create_company(self, payload: dict) -> dict:
#         # 1. Uniqueness checks
#         for field in ("slug", "domain"):
#             value = payload.get(field)
#             if not value:
#                 continue
#             exists = (
#                 await self.session.execute(
#                     select(Company.id).where(getattr(Company, field) == value)
#                 )
#             ).scalar_one_or_none()
#             if exists:
#                 raise BadRequestError(f"Company {field} already in use: {value}")

#         # 2. Create company
#         company = Company(
#             name=payload["name"],
#             slug=payload["slug"],
#             domain=payload.get("domain"),
#             billing_email=payload.get("billing_email"),
#             billing_phone=payload.get("billing_phone"),
#             timezone=payload.get("timezone", "Asia/Kolkata"),
#             currency=payload.get("currency", "INR"),
#             is_active=True,
#         )
#         self.session.add(company)
#         await self.session.flush()

#         # 3. Seed roles & leave types for this company
#         from app.core.seed import seed_leave_types_for_company, seed_roles_for_company

#         await seed_leave_types_for_company(self.session, company.id)
#         await seed_roles_for_company(self.session, company.id)

#         # 4. Create owner (Admin)
#         credentials: dict = {}
#         owner_email = payload.get("owner_email")
#         if owner_email:
#             owner_password = payload.get("owner_password") or _gen_password()
#             admin = User(
#                 name=payload.get("owner_name") or f"{company.name} Admin",
#                 email=owner_email,
#                 hashed_password=hash_password(owner_password),
#                 role=UserRole.admin,
#                 is_active=True,
#                 company_id=company.id,
#             )
#             self.session.add(admin)
#             await self.session.flush()
#             admin.employee_id = f"ADM{admin.id:05d}"
#             credentials["admin"] = {"email": owner_email, "password": owner_password}

#         # 5. Create HR (optional)
#         hr_email = payload.get("hr_email")
#         if hr_email:
#             hr_password = payload.get("hr_password") or _gen_password()
#             hr = User(
#                 name=payload.get("hr_name") or f"{company.name} HR",
#                 email=hr_email,
#                 hashed_password=hash_password(hr_password),
#                 role=UserRole.hr_admin,
#                 is_active=True,
#                 company_id=company.id,
#             )
#             self.session.add(hr)
#             await self.session.flush()
#             hr.employee_id = f"HR{hr.id:05d}"
#             credentials["hr"] = {"email": hr_email, "password": hr_password}

#         # 6. Create trial subscription + invoice (if plan_id given)
#         subscription = None
#         invoice = None
#         plan_id = payload.get("plan_id")
#         if plan_id:
#             plan = await self.session.get(SubscriptionPlan, plan_id)
#             if not plan or not plan.is_active:
#                 raise BadRequestError("Invalid or inactive plan")

#             now = datetime.utcnow()
#             trial_days = plan.trial_days or 0
#             trial = trial_days > 0
#             period_end = now + (timedelta(days=trial_days) if trial else _interval_delta(plan))

#             subscription = CompanySubscription(
#                 company_id=company.id,
#                 plan_id=plan.id,
#                 status=SubscriptionStatus.trialing if trial else SubscriptionStatus.active,
#                 current_period_start=now,
#                 current_period_end=period_end,
#                 trial_ends_at=(now + timedelta(days=trial_days)) if trial else None,
#                 selected_services=payload.get("selected_services") or [],
#             )
#             self.session.add(subscription)
#             await self.session.flush()

#             invoice = await InvoiceService(self.session).create_for_subscription(
#                 company_id=company.id,
#                 plan=plan,
#                 subscription=subscription,
#                 selected_services=payload.get("selected_services") or [],
#                 due_in_days=7 if not trial else 0,
#                 notes="Trial invoice — auto-charge on trial end" if trial else None,
#             )

#         await self.session.flush()
#         return {
#             "company": company,
#             "credentials": credentials,
#             "subscription": subscription,
#             "invoice": invoice,
#         }

#     async def update_company(self, company_id: int, payload: dict) -> Company:
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
#         for field, value in payload.items():
#             if value is not None and hasattr(company, field):
#                 setattr(company, field, value)
#         await self.session.flush()
#         return company

#     async def get_company(self, company_id: int) -> dict:
#         company = (
#             await self.session.execute(
#                 select(Company)
#                 .options(
#                     selectinload(Company.subscription).selectinload(
#                         CompanySubscription.plan
#                     )
#                 )
#                 .where(Company.id == company_id)
#             )
#         ).scalar_one_or_none()
#         if not company:
#             raise NotFoundError("Company not found")

#         sub = company.subscription
#         if sub and not sub.plan:
#             sub.plan = await self.session.get(SubscriptionPlan, sub.plan_id)

#         return {"company": company, "subscription": sub}

#     async def list_companies(self, q: str | None = None, page: int = 1, size: int = 50):
#         stmt = (
#             select(Company)
#             .options(
#                 selectinload(Company.subscription).selectinload(
#                     CompanySubscription.plan
#                 )
#             )
#             .order_by(Company.id.desc())
#         )
#         count_stmt = select(func.count()).select_from(Company)
#         if q:
#             like = f"%{q}%"
#             stmt = stmt.where(
#                 (Company.name.like(like))
#                 | (Company.slug.like(like))
#                 | (Company.domain.like(like))
#             )
#             count_stmt = count_stmt.where(
#                 (Company.name.like(like))
#                 | (Company.slug.like(like))
#                 | (Company.domain.like(like))
#             )
#         total = (await self.session.execute(count_stmt)).scalar_one()

#         stmt = stmt.offset((page - 1) * size).limit(size)
#         rows = (await self.session.execute(stmt)).scalars().all()

#         return {"items": rows, "page": page, "size": size, "total": total}

#     # ────────────────────────────────────────────────────────
#     # Subscriptions
#     # ────────────────────────────────────────────────────────
#     async def get_subscription(self, company_id: int) -> CompanySubscription | None:
#         return (
#             await self.session.execute(
#                 select(CompanySubscription)
#                 .options(selectinload(CompanySubscription.plan))
#                 .where(CompanySubscription.company_id == company_id)
#                 .order_by(CompanySubscription.id.desc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()

#     async def assign_subscription(
#         self,
#         company_id: int,
#         plan_id: int,
#         *,
#         trial: bool = False,
#         paid: bool = False,
#         razorpay_payment_id: str | None = None,
#         razorpay_order_id: str | None = None,
#     ) -> CompanySubscription:
#         if not trial and not paid:
#             raise BadRequestError(
#                 "Paid plans require a completed Razorpay payment. "
#                 "Use the /payments/verify endpoint."
#             )
#         if paid and not razorpay_payment_id:
#             raise BadRequestError("Paid activation requires razorpay_payment_id.")

#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan or not plan.is_active:
#             raise NotFoundError("Plan not found or inactive")

#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")

#         sub = await self.get_subscription(company_id)
#         now = datetime.utcnow()

#         if sub is None:
#             sub = CompanySubscription(company_id=company_id)
#             self.session.add(sub)

#         sub.plan_id = plan_id
#         sub.status = SubscriptionStatus.trialing if trial else SubscriptionStatus.active
#         sub.trial_ends_at = (
#             now + timedelta(days=plan.trial_days or 14) if trial else None
#         )
#         sub.current_period_start = now
#         sub.current_period_end = now + _interval_delta(plan)
#         sub.cancel_at_period_end = False

#         if razorpay_payment_id:
#             sub.last_payment_id = razorpay_payment_id
#             sub.last_order_id = razorpay_order_id

#         await self.session.flush()
#         return sub

#     async def cancel_subscription(self, company_id: int) -> CompanySubscription:
#         sub = await self.get_subscription(company_id)
#         if not sub:
#             raise NotFoundError("No subscription to cancel")
#         sub.cancel_at_period_end = True
#         await self.session.flush()
#         return sub

#     # ────────────────────────────────────────────────────────
#     # Invoices
#     # ────────────────────────────────────────────────────────
#     async def generate_invoice(self, company_id: int) -> Invoice:
#         sub = await self.get_subscription(company_id)
#         if not sub:
#             raise BadRequestError("Company has no active subscription")

#         plan = await self.session.get(SubscriptionPlan, sub.plan_id)
#         if not plan:
#             raise NotFoundError("Plan missing")

#         invoice = await InvoiceService(self.session).create_for_subscription(
#             company_id=company_id,
#             plan=plan,
#             subscription=sub,
#             selected_services=sub.selected_services or [],
#             due_in_days=7,
#         )
#         return invoice

#     async def list_invoices(self, company_id: int | None = None):
#         stmt = select(Invoice).order_by(Invoice.id.desc())
#         if company_id:
#             stmt = stmt.where(Invoice.company_id == company_id)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return {"items": rows}

#     # ────────────────────────────────────────────────────────
#     # Payments
#     # ────────────────────────────────────────────────────────
#     async def record_payment(
#         self,
#         *,
#         company_id: int,
#         invoice_id: int | None,
#         amount: float,
#         method: str = "manual",
#         reference: str | None = None,
#         metadata: dict | None = None,
#     ) -> Payment:
#         if amount <= 0:
#             raise BadRequestError("Amount must be > 0")

#         if invoice_id:
#             invoice = await self.session.get(Invoice, invoice_id)
#             if not invoice:
#                 raise NotFoundError("Invoice not found")
#             invoice.amount_paid = Decimal(invoice.amount_paid or 0) + Decimal(str(amount))
#             if invoice.amount_paid >= invoice.total:
#                 invoice.status = InvoiceStatus.paid
#                 invoice.paid_at = datetime.utcnow()
#             elif invoice.amount_paid > 0:
#                 invoice.status = InvoiceStatus.partial

#         payment = Payment(
#             company_id=company_id,
#             invoice_id=invoice_id,
#             amount=Decimal(str(amount)),
#             currency="INR",
#             method=method,
#             reference=reference,
#             status=PaymentStatus.succeeded,
#             meta=metadata or {},
#             paid_at=datetime.utcnow(),
#         )
#         self.session.add(payment)
#         await self.session.flush()
#         return payment

#     async def list_payments(self, company_id: int | None = None):
#         stmt = select(Payment).order_by(Payment.id.desc())
#         if company_id:
#             stmt = stmt.where(Payment.company_id == company_id)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return {"items": rows}

#     # ────────────────────────────────────────────────────────
#     # Plans
#     # ────────────────────────────────────────────────────────
#     async def list_plans(self):
#         rows = (
#             await self.session.execute(
#                 select(SubscriptionPlan)
#                 .where(SubscriptionPlan.is_active.is_(True))
#                 .order_by(SubscriptionPlan.price.asc())
#             )
#         ).scalars().all()
#         return {"items": rows}

#     async def create_plan(self, payload: dict) -> SubscriptionPlan:
#         plan = SubscriptionPlan(**payload)
#         self.session.add(plan)
#         await self.session.flush()
#         return plan

#     async def update_plan(self, plan_id: int, payload: dict) -> SubscriptionPlan:
#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan:
#             raise NotFoundError("Plan not found")
#         for k, v in payload.items():
#             if v is not None and hasattr(plan, k):
#                 setattr(plan, k, v)
#         await self.session.flush()
#         return plan

#     # ────────────────────────────────────────────────────────
#     # Stats
#     # ────────────────────────────────────────────────────────
#     async def stats(self) -> dict:
#         companies = (await self.session.execute(select(func.count(Company.id)))).scalar_one()
#         active_subs = (
#             await self.session.execute(
#                 select(func.count(CompanySubscription.id)).where(
#                     CompanySubscription.status == SubscriptionStatus.active
#                 )
#             )
#         ).scalar_one()
#         trials = (
#             await self.session.execute(
#                 select(func.count(CompanySubscription.id)).where(
#                     CompanySubscription.status == SubscriptionStatus.trialing
#                 )
#             )
#         ).scalar_one()
#         mrr = (
#             await self.session.execute(
#                 select(func.coalesce(func.sum(SubscriptionPlan.price), 0))
#                 .join(CompanySubscription, CompanySubscription.plan_id == SubscriptionPlan.id)
#                 .where(CompanySubscription.status == SubscriptionStatus.active)
#             )
#         ).scalar_one()
#         return {
#             "companies": companies,
#             "active_subscriptions": active_subs,
#             "trialing_subscriptions": trials,
#             "mrr": float(mrr or 0),
#         }







# # app/services/platform_service.py
# from __future__ import annotations

# import secrets
# import string
# from datetime import datetime, timedelta
# from typing import Any

# from sqlalchemy import func, select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.core.security import hash_password
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import (
#     BillingInterval,
#     CompanySubscription,
#     Invoice,
#     Payment,
#     SubscriptionPlan,
# )
# from app.models.company import Company
# from app.models.user import User, UserRole
# from app.services.billing_calculator import BillingCalculator
# from app.services.invoice_service import InvoiceService


# OWNER_ROLES = ("COMPANY_ADMIN", "ADMIN", "OWNER")


# def _gen_password(length: int = 12) -> str:
#     alphabet = string.ascii_letters + string.digits + "!@#$%"
#     return "".join(secrets.choice(alphabet) for _ in range(length))


# class PlatformService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     # ─────────────────────────────────────────────────────
#     # Stats
#     # ─────────────────────────────────────────────────────
#     async def stats(self) -> dict:
#         total_companies = (
#             await self.session.execute(select(func.count(Company.id)))
#         ).scalar_one()
#         active_companies = (
#             await self.session.execute(
#                 select(func.count(Company.id)).where(Company.is_active.is_(True))
#             )
#         ).scalar_one()
#         active_subs = (
#             await self.session.execute(
#                 select(func.count(CompanySubscription.id)).where(
#                     CompanySubscription.status == "active"
#                 )
#             )
#         ).scalar_one()
#         return {
#             "companies": {"total": total_companies, "active": active_companies},
#             "subscriptions": {"active": active_subs},
#         }

#     # ─────────────────────────────────────────────────────
#     # Companies
#     # ─────────────────────────────────────────────────────
#     async def list_companies(
#         self, q: str | None = None, page: int = 1, size: int = 50
#     ) -> dict:
#         stmt = select(Company).order_by(Company.created_at.desc())
#         if q:
#             like = f"%{q}%"
#             stmt = stmt.where(
#                 (Company.name.ilike(like))
#                 | (Company.slug.ilike(like))
#                 | (Company.domain.ilike(like))
#             )
#         total = (
#             await self.session.execute(
#                 select(func.count()).select_from(stmt.subquery())
#             )
#         ).scalar_one()
#         stmt = stmt.offset((page - 1) * size).limit(size)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return {"items": rows, "page": page, "size": size, "total": total}

#     async def get_company(self, company_id: int) -> dict:
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
#         sub = (
#             await self.session.execute(
#                 select(CompanySubscription)
#                 .where(CompanySubscription.company_id == company_id)
#                 .order_by(CompanySubscription.id.desc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()
#         return {"company": company, "subscription": sub}

#     async def get_company_owner(self, company_id: int) -> dict:
#         """Company + its owner user (first active owner-level role)."""
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")

#         owner = (
#             await self.session.execute(
#                 select(User)
#                 .where(
#                     User.company_id == company_id,
#                     User.role.in_(OWNER_ROLES),
#                     User.is_active.is_(True),
#                 )
#                 .order_by(User.id.asc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()

#         return {"company": company, "owner": owner}
    
#     async def create_company(self, payload: dict) -> dict:
#         # Validate required fields
#         if not payload.get("owner_email") or not payload.get("owner_name"):
#             raise BadRequestError(
#                 "owner_name and owner_email are required"
#             )

#         if not payload.get("plan_id"):
#             raise BadRequestError("plan_id is required")

#         # Validate plan
#         plan = await self.session.get(
#             SubscriptionPlan, int(payload["plan_id"])
#         )

#         if not plan or not plan.is_active:
#             raise NotFoundError("Plan not found or inactive")

#         # Normalize emails
#         owner_email = payload["owner_email"].strip().lower()
#         hr_email = (
#             payload.get("hr_email").strip().lower()
#             if payload.get("hr_email")
#             else None
#         )

#         # Check duplicate company slug/domain
#         for field in ("slug", "domain"):
#             value = payload.get(field)

#             if value:
#                 exists = (
#                     await self.session.execute(
#                         select(Company.id).where(
#                             getattr(Company, field) == value
#                         )
#                     )
#                 ).scalar_one_or_none()

#                 if exists:
#                     raise BadRequestError(
#                         f"Company {field} already exists"
#                     )

#         # Check owner email
#         existing_owner = (
#             await self.session.execute(
#                 select(User.id).where(User.email == owner_email)
#             )
#         ).scalar_one_or_none()

#         if existing_owner:
#             raise BadRequestError(
#                 f"User with email {owner_email} already exists"
#             )

#         # Check optional HR email
#         if hr_email:
#             if hr_email == owner_email:
#                 raise BadRequestError(
#                     "Owner and HR emails must be different"
#                 )

#             existing_hr = (
#                 await self.session.execute(
#                     select(User.id).where(User.email == hr_email)
#                 )
#             ).scalar_one_or_none()

#             if existing_hr:
#                 raise BadRequestError(
#                     f"User with email {hr_email} already exists"
#                 )

#         # Create company
#         company = Company(
#             name=payload["name"],
#             slug=payload["slug"],
#             domain=payload.get("domain"),
#             billing_email=payload.get("billing_email"),
#             billing_phone=payload.get("billing_phone"),
#             timezone=payload.get("timezone", "Asia/Kolkata"),
#             currency=payload.get("currency", "INR"),
#         )

#         self.session.add(company)
#         await self.session.flush()

#         # Generate owner password
#         owner_password = (
#             payload.get("owner_password") or _gen_password()
#         )

#         # Create company administrator
#         owner = User(
#             company_id=company.id,
#             name=payload["owner_name"],
#             email=owner_email,
#             hashed_password=hash_password(owner_password),
#             role="COMPANY_ADMIN",
#             is_active=True,
#         )

#         self.session.add(owner)
#         await self.session.flush()

#         owner.employee_id = f"ADM{owner.id:05d}"

#         credentials = {
#             "admin": {
#                 "email": owner_email,
#                 "password": owner_password,
#             }
#         }

#         # Create optional HR administrator
#         if hr_email:
#             hr_password = (
#                 payload.get("hr_password") or _gen_password()
#             )

#             hr = User(
#                 company_id=company.id,
#                 name=payload.get("hr_name") or "HR Admin",
#                 email=hr_email,
#                 hashed_password=hash_password(hr_password),
#                 role=UserRole.hr,
#                 is_active=True,
#             )

#             self.session.add(hr)
#             await self.session.flush()

#             hr.employee_id = f"HR{hr.id:05d}"

#             credentials["hr"] = {
#                 "email": hr_email,
#                 "password": hr_password,
#             }

#         # Activate subscription
#         employee_count = int(
#             payload.get("employee_count") or 1
#         )

#         selected_services = (
#             payload.get("selected_services") or []
#         )

#         subscription = await self._activate_subscription(
#             company_id=company.id,
#             plan=plan,
#             employee_count=employee_count,
#             selected_services=selected_services,
#         )

#         return {
#             "company": company,
#             "subscription": subscription,
#             "credentials": credentials,
#         }


#     # async def create_company(self, payload: dict) -> dict:
#         # Required owner fields
#         if not payload.get("owner_email") or not payload.get("owner_name"):
#             raise BadRequestError("owner_name and owner_email are required")
#         if not payload.get("plan_id"):
#             raise BadRequestError("plan_id is required — trials are disabled")

#         plan_id = int(payload["plan_id"])
#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan or not plan.is_active:
#             raise NotFoundError("Plan not found or inactive")

#         # Uniqueness
#         for field in ("slug", "domain"):
#             val = payload.get(field)
#             if val:
#                 exists = (
#                     await self.session.execute(
#                         select(Company.id).where(getattr(Company, field) == val)
#                     )
#                 ).scalar_one_or_none()
#                 if exists:
#                     raise BadRequestError(f"Company {field} already exists")

#         # Create company
#         company = Company(
#             name=payload["name"],
#             slug=payload["slug"],
#             domain=payload.get("domain"),
#             legal_name=payload.get("legal_name"),
#             billing_email=payload.get("billing_email"),
#             billing_phone=payload.get("billing_phone"),
#             timezone=payload.get("timezone", "Asia/Kolkata"),
#             currency=payload.get("currency", "INR"),
#         )
#         self.session.add(company)
#         await self.session.flush()

#         # Owner user
#         owner_email = payload["owner_email"]
#         dup = (
#             await self.session.execute(
#                 select(User.id).where(User.email == owner_email)
#             )
#         ).scalar_one_or_none()
#         if dup:
#             raise BadRequestError(f"User with email {owner_email} already exists")

#         owner_password = payload.get("owner_password") or _gen_password()
#         owner = User(
#             company_id=company.id,
#             name=payload["owner_name"],
#             email=owner_email,
#             hashed_password=hash_password(owner_password),
#             role=UserRole.company_admin,
#             is_active=True,
#         )
#         self.session.add(owner)
#         await self.session.flush()
#         owner.employee_id = f"ADM{owner.id:05d}"

#         credentials = {
#             "admin": {"email": owner_email, "password": owner_password}
#         }

#         # Optional HR
#         hr_email = payload.get("hr_email")
#         if hr_email:
#             dup = (
#                 await self.session.execute(
#                     select(User.id).where(User.email == hr_email)
#                 )
#             ).scalar_one_or_none()
#             if dup:
#                 raise BadRequestError(f"User with email {hr_email} already exists")
#             hr_password = payload.get("hr_password") or _gen_password()
#             hr = User(
#                 company_id=company.id,
#                 name=payload.get("hr_name") or "HR Admin",
#                 email=hr_email,
#                 hashed_password=hash_password(hr_password),
#                 role=UserRole.hr,
#                 is_active=True,
#             )
#             self.session.add(hr)
#             await self.session.flush()
#             hr.employee_id = f"HR{hr.id:05d}"
#             credentials["hr"] = {"email": hr_email, "password": hr_password}

#         # Subscription (active, paid, no trial)
#         employee_count = int(payload.get("employee_count") or 1)
#         selected_services = payload.get("selected_services") or []
#         sub = await self._activate_subscription(
#             company_id=company.id,
#             plan=plan,
#             employee_count=employee_count,
#             selected_services=selected_services,
#         )

#         return {
#             "company": company,
#             "subscription": sub,
#             "credentials": credentials,
#         }

#     async def update_company(self, company_id: int, payload: dict) -> Company:
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
#         for k, v in payload.items():
#             if v is not None:
#                 setattr(company, k, v)
#         await self.session.flush()
#         return company

#     # ─────────────────────────────────────────────────────
#     # Subscriptions
#     # ─────────────────────────────────────────────────────
#     async def _activate_subscription(
#         self,
#         company_id: int,
#         plan: SubscriptionPlan,
#         employee_count: int,
#         selected_services: list[str],
#     ) -> CompanySubscription:
#         now = datetime.utcnow()
#         period_end = now + (
#             timedelta(days=365)
#             if plan.interval == BillingInterval.yearly
#             else timedelta(days=30)
#         )
#         sub = CompanySubscription(
#             company_id=company_id,
#             plan_id=plan.id,
#             status="active",
#             current_period_start=now,
#             current_period_end=period_end,
#             billed_seats=employee_count,
#             selected_services=selected_services,
#             cancel_at_period_end=False,
#         )
#         self.session.add(sub)
#         await self.session.flush()
#         return sub

#     async def get_subscription(self, company_id: int):
#         return (
#             await self.session.execute(
#                 select(CompanySubscription)
#                 .where(CompanySubscription.company_id == company_id)
#                 .order_by(CompanySubscription.id.desc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()

#     async def cancel_subscription(self, company_id: int):
#         sub = await self.get_subscription(company_id)
#         if not sub:
#             raise NotFoundError("No active subscription")
#         sub.cancel_at_period_end = True
#         await self.session.flush()
#         return sub

#     # ─────────────────────────────────────────────────────
#     # Plans
#     # ─────────────────────────────────────────────────────
#     async def list_plans(self):
#         rows = (
#             await self.session.execute(
#                 select(SubscriptionPlan).order_by(SubscriptionPlan.price.asc())
#             )
#         ).scalars().all()
#         return {"data": rows}

#     async def create_plan(self, payload: dict) -> SubscriptionPlan:
#         plan = SubscriptionPlan(**payload)
#         self.session.add(plan)
#         await self.session.flush()
#         return plan

#     async def update_plan(self, plan_id: int, payload: dict) -> SubscriptionPlan:
#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan:
#             raise NotFoundError("Plan not found")
#         for k, v in payload.items():
#             if hasattr(plan, k):
#                 setattr(plan, k, v)
#         await self.session.flush()
#         return plan

#     # ─────────────────────────────────────────────────────
#     # Invoices / Payments
#     # ─────────────────────────────────────────────────────
#     async def list_invoices(self, company_id: int | None = None):
#         stmt = select(Invoice).order_by(Invoice.created_at.desc())
#         if company_id:
#             stmt = stmt.where(Invoice.company_id == company_id)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return [
#             {
#                 "id": i.id,
#                 "number": i.number,
#                 "company_id": i.company_id,
#                 "status": i.status.value if hasattr(i.status, "value") else i.status,
#                 "currency": i.currency,
#                 "subtotal": float(i.subtotal),
#                 "tax": float(i.tax),
#                 "total": float(i.total),
#                 "amount_paid": float(i.amount_paid),
#                 "issued_at": i.issued_at,
#                 "due_at": i.due_at,
#                 "paid_at": i.paid_at,
#                 "line_items": i.line_items or [],
#             }
#             for i in rows
#         ]

#     async def generate_invoice(self, company_id: int):
#         company = await self.session.get(Company, company_id)
#         if not company:
#             raise NotFoundError("Company not found")
#         sub = await self.get_subscription(company_id)
#         if not sub:
#             raise BadRequestError("Company has no subscription")
#         plan = await self.session.get(SubscriptionPlan, sub.plan_id)
#         if not plan:
#             raise NotFoundError("Plan not found")

#         invoice = await InvoiceService(self.session).create_for_subscription(
#             company_id=company_id,
#             plan=plan,
#             subscription=sub,
#             selected_services=sub.selected_services or [],
#             employee_count=sub.billed_seats,
#             due_in_days=7,
#         )
#         return {
#             "id": invoice.id,
#             "number": invoice.number,
#             "total": float(invoice.total),
#             "line_items": invoice.line_items,
#         }

#     async def list_payments(self, company_id: int | None = None):
#         stmt = select(Payment).order_by(Payment.created_at.desc())
#         if company_id:
#             stmt = stmt.where(Payment.company_id == company_id)
#         rows = (await self.session.execute(stmt)).scalars().all()
#         return [
#             {
#                 "id": p.id,
#                 "company_id": p.company_id,
#                 "invoice_id": p.invoice_id,
#                 "amount": float(p.amount),
#                 "method": p.method,
#                 "reference": p.reference,
#                 "created_at": p.created_at,
#             }
#             for p in rows
#         ]

#     async def record_payment(
#         self,
#         company_id: int,
#         invoice_id: int | None,
#         amount: float,
#         method: str = "manual",
#         reference: str | None = None,
#         metadata: dict | None = None,
#     ):
#         payment = Payment(
#             company_id=company_id,
#             invoice_id=invoice_id,
#             amount=amount,
#             method=method,
#             reference=reference,
#             metadata=metadata,
#         )
#         self.session.add(payment)
#         if invoice_id:
#             invoice = await self.session.get(Invoice, invoice_id)
#             if invoice:
#                 invoice.amount_paid = float(invoice.amount_paid) + amount
#                 if invoice.amount_paid >= invoice.total:
#                     invoice.status = "paid"
#                     invoice.paid_at = datetime.utcnow()
#         await self.session.flush()
#         return {
#             "id": payment.id,
#             "amount": float(payment.amount),
#             "invoice_id": payment.invoice_id,
#         }

#     # ─────────────────────────────────────────────────────
#     # Billing preview (per-user pricing)
#     # ─────────────────────────────────────────────────────
#     async def preview_billing(
#         self,
#         company_id: int,
#         plan_id: int,
#         employee_count: int,
#         selected_services: list[str],
#     ) -> dict:
#         plan = await self.session.get(SubscriptionPlan, plan_id)
#         if not plan:
#             raise NotFoundError("Plan not found")
#         quote = await BillingCalculator(self.session).quote(
#             plan=plan,
#             company_id=company_id,
#             extra_employee_count=employee_count,
#             selected_services=selected_services,
#         )
#         return quote.to_dict()





# # app/services/platform_service.py
# from __future__ import annotations

# import secrets
# import string
# from datetime import datetime, timedelta
# from typing import Any

# from sqlalchemy import func, select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.core.security import hash_password
# from app.exceptions import BadRequestError, NotFoundError
# from app.models.billing import (
#     BillingInterval,
#     CompanySubscription,
#     Invoice,
#     Payment,
#     SubscriptionPlan,
# )
# from app.models.company import Company
# from app.models.user import User, UserRole
# from app.services.billing_calculator import BillingCalculator
# from app.services.invoice_service import InvoiceService


# # Updated role names
# OWNER_ROLES = ("admin", "owner")


# def _gen_password(length: int = 12) -> str:
#     alphabet = string.ascii_letters + string.digits + "!@#$%"
#     return "".join(secrets.choice(alphabet) for _ in range(length))


# def _period_delta(plan: SubscriptionPlan) -> timedelta:
#     """Return the subscription period length based on the plan interval."""
#     if plan.interval == BillingInterval.yearly:
#         return timedelta(days=365)
#     if plan.interval == BillingInterval.quarterly:
#         return timedelta(days=90)
#     return timedelta(days=30)


# class PlatformService:
#     def __init__(self, session: AsyncSession):
#         self.session = session

#     # -----------------------------------------------------
#     # Stats
#     # -----------------------------------------------------
#     async def stats(self) -> dict:
#         total_companies = (
#             await self.session.execute(select(func.count(Company.id)))
#         ).scalar_one()

#         active_companies = (
#             await self.session.execute(
#                 select(func.count(Company.id)).where(
#                     Company.is_active.is_(True)
#                 )
#             )
#         ).scalar_one()

#         active_subs = (
#             await self.session.execute(
#                 select(func.count(CompanySubscription.id)).where(
#                     CompanySubscription.status == "active"
#                 )
#             )
#         ).scalar_one()

#         return {
#             "companies": {
#                 "total": total_companies,
#                 "active": active_companies,
#             },
#             "subscriptions": {
#                 "active": active_subs,
#             },
#         }

#     # -----------------------------------------------------
#     # Companies
#     # -----------------------------------------------------
#     async def list_companies(
#         self,
#         q: str | None = None,
#         page: int = 1,
#         size: int = 50,
#     ) -> dict:
#         stmt = select(Company).order_by(Company.created_at.desc())

#         if q:
#             like = f"%{q}%"
#             stmt = stmt.where(
#                 (Company.name.ilike(like))
#                 | (Company.slug.ilike(like))
#                 | (Company.domain.ilike(like))
#             )

#         total = (
#             await self.session.execute(
#                 select(func.count()).select_from(stmt.subquery())
#             )
#         ).scalar_one()

#         stmt = stmt.offset((page - 1) * size).limit(size)

#         rows = (
#             await self.session.execute(stmt)
#         ).scalars().all()

#         return {
#             "items": rows,
#             "page": page,
#             "size": size,
#             "total": total,
#         }

#     async def get_company(self, company_id: int) -> dict:
#         company = await self.session.get(Company, company_id)

#         if not company:
#             raise NotFoundError("Company not found")

#         sub = (
#             await self.session.execute(
#                 select(CompanySubscription)
#                 .where(
#                     CompanySubscription.company_id == company_id
#                 )
#                 .order_by(CompanySubscription.id.desc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()

#         return {
#             "company": company,
#             "subscription": sub,
#         }

#     async def get_company_owner(self, company_id: int) -> dict:
#         """Company + its owner user (first active owner-level role)."""

#         company = await self.session.get(Company, company_id)

#         if not company:
#             raise NotFoundError("Company not found")

#         owner = (
#             await self.session.execute(
#                 select(User)
#                 .where(
#                     User.company_id == company_id,
#                     User.role.in_(OWNER_ROLES),
#                     User.is_active.is_(True),
#                 )
#                 .order_by(User.id.asc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()

#         return {
#             "company": company,
#             "owner": owner,
#         }

#     async def create_company(self, payload: dict) -> dict:
#         # Validate required fields
#         if not payload.get("owner_email") or not payload.get("owner_name"):
#             raise BadRequestError(
#                 "owner_name and owner_email are required"
#             )

#         if not payload.get("plan_id"):
#             raise BadRequestError("plan_id is required")

#         # Validate plan
#         plan = await self.session.get(
#             SubscriptionPlan,
#             int(payload["plan_id"]),
#         )

#         if not plan or not plan.is_active:
#             raise NotFoundError("Plan not found or inactive")

#         # Normalize emails
#         owner_email = payload["owner_email"].strip().lower()

#         hr_email = (
#             payload.get("hr_email").strip().lower()
#             if payload.get("hr_email")
#             else None
#         )

#         # Check duplicate company slug/domain
#         for field in ("slug", "domain"):
#             value = payload.get(field)

#             if value:
#                 exists = (
#                     await self.session.execute(
#                         select(Company.id).where(
#                             getattr(Company, field) == value
#                         )
#                     )
#                 ).scalar_one_or_none()

#                 if exists:
#                     raise BadRequestError(
#                         f"Company {field} already exists"
#                     )

#         # Check owner email
#         existing_owner = (
#             await self.session.execute(
#                 select(User.id).where(
#                     User.email == owner_email
#                 )
#             )
#         ).scalar_one_or_none()

#         if existing_owner:
#             raise BadRequestError(
#                 f"User with email {owner_email} already exists"
#             )

#         # Check optional HR email
#         if hr_email:
#             if hr_email == owner_email:
#                 raise BadRequestError(
#                     "Owner and HR emails must be different"
#                 )

#             existing_hr = (
#                 await self.session.execute(
#                     select(User.id).where(
#                         User.email == hr_email
#                     )
#                 )
#             ).scalar_one_or_none()

#             if existing_hr:
#                 raise BadRequestError(
#                     f"User with email {hr_email} already exists"
#                 )

#         # Create company
#         company = Company(
#             name=payload["name"],
#             slug=payload["slug"],
#             domain=payload.get("domain"),
#             billing_email=payload.get("billing_email"),
#             billing_phone=payload.get("billing_phone"),
#             timezone=payload.get("timezone", "Asia/Kolkata"),
#             currency=payload.get("currency", "INR"),
#         )

#         self.session.add(company)
#         await self.session.flush()

#         # Generate owner password
#         owner_password = payload.get("owner_password") or _gen_password()

#         # Create company administrator
#         owner = User(
#             company_id=company.id,
#             name=payload["owner_name"],
#             email=owner_email,
#             hashed_password=hash_password(owner_password),
#             role="admin",
#             is_active=True,
#         )

#         self.session.add(owner)
#         await self.session.flush()

#         owner.employee_id = f"ADM{owner.id:05d}"

#         credentials = {
#             "admin": {
#                 "email": owner_email,
#                 "password": owner_password,
#             }
#         }

#         # Create optional HR administrator
#         if hr_email:
#             hr_password = payload.get("hr_password") or _gen_password()

#             hr = User(
#                 company_id=company.id,
#                 name=payload.get("hr_name") or "HR Admin",
#                 email=hr_email,
#                 hashed_password=hash_password(hr_password),
#                 role="hr_admin",
#                 is_active=True,
#             )

#             self.session.add(hr)
#             await self.session.flush()

#             hr.employee_id = f"HR{hr.id:05d}"

#             credentials["hr"] = {
#                 "email": hr_email,
#                 "password": hr_password,
#             }

#         # Activate subscription
#         employee_count = int(
#             payload.get("employee_count") or 1
#         )

#         selected_services = (
#             payload.get("selected_services") or []
#         )

#         subscription = await self._activate_subscription(
#             company_id=company.id,
#             plan=plan,
#             employee_count=employee_count,
#             selected_services=selected_services,
#         )

#         return {
#             "company": company,
#             "subscription": subscription,
#             "credentials": credentials,
#         }

#     async def update_company(
#         self,
#         company_id: int,
#         payload: dict,
#     ) -> Company:
#         company = await self.session.get(
#             Company,
#             company_id,
#         )

#         if not company:
#             raise NotFoundError("Company not found")

#         for k, v in payload.items():
#             if v is not None:
#                 setattr(company, k, v)

#         await self.session.flush()

#         return company

#     # -----------------------------------------------------
#     # Subscriptions
#     # -----------------------------------------------------
#     async def _activate_subscription(
#         self,
#         company_id: int,
#         plan: SubscriptionPlan,
#         employee_count: int,
#         selected_services: list[str],
#     ) -> CompanySubscription:
#         now = datetime.utcnow()
#         period_end = now + _period_delta(plan)

#         sub = CompanySubscription(
#             company_id=company_id,
#             plan_id=plan.id,
#             status="active",
#             current_period_start=now,
#             current_period_end=period_end,
#             billed_seats=employee_count,
#             selected_services=selected_services,
#             cancel_at_period_end=False,
#         )

#         self.session.add(sub)
#         await self.session.flush()

#         return sub

#     async def get_subscription(self, company_id: int):
#         return (
#             await self.session.execute(
#                 select(CompanySubscription)
#                 .where(
#                     CompanySubscription.company_id == company_id
#                 )
#                 .order_by(CompanySubscription.id.desc())
#                 .limit(1)
#             )
#         ).scalar_one_or_none()

#     async def cancel_subscription(self, company_id: int):
#         sub = await self.get_subscription(company_id)

#         if not sub:
#             raise NotFoundError("No active subscription")

#         sub.cancel_at_period_end = True

#         await self.session.flush()

#         return sub

#     # -----------------------------------------------------
#     # Plans
#     # -----------------------------------------------------
#     async def list_plans(self):
#         rows = (
#             await self.session.execute(
#                 select(SubscriptionPlan).order_by(
#                     SubscriptionPlan.price.asc()
#                 )
#             )
#         ).scalars().all()

#         return {
#             "data": rows,
#         }

#     async def create_plan(self, payload: dict) -> SubscriptionPlan:
#         plan = SubscriptionPlan(**payload)

#         self.session.add(plan)
#         await self.session.flush()

#         return plan

#     async def update_plan(
#         self,
#         plan_id: int,
#         payload: dict,
#     ) -> SubscriptionPlan:
#         plan = await self.session.get(
#             SubscriptionPlan,
#             plan_id,
#         )

#         if not plan:
#             raise NotFoundError("Plan not found")

#         for k, v in payload.items():
#             if hasattr(plan, k):
#                 setattr(plan, k, v)

#         await self.session.flush()

#         return plan

#     # -----------------------------------------------------
#     # Invoices / Payments
#     # -----------------------------------------------------
#     async def list_invoices(
#         self,
#         company_id: int | None = None,
#     ):
#         # Invoice uses issued_at, not created_at
#         stmt = select(Invoice).order_by(
#             Invoice.issued_at.desc()
#         )

#         if company_id:
#             stmt = stmt.where(
#                 Invoice.company_id == company_id
#             )

#         rows = (
#             await self.session.execute(stmt)
#         ).scalars().all()

#         return [
#             {
#                 "id": i.id,
#                 "number": i.number,
#                 "company_id": i.company_id,
#                 "status": (
#                     i.status.value
#                     if hasattr(i.status, "value")
#                     else i.status
#                 ),
#                 "currency": i.currency,
#                 "subtotal": float(i.subtotal),
#                 "tax": float(i.tax),
#                 "total": float(i.total),
#                 "amount_paid": float(i.amount_paid),
#                 "issued_at": i.issued_at,
#                 "due_at": i.due_at,
#                 "paid_at": i.paid_at,
#                 "line_items": i.line_items or [],
#             }
#             for i in rows
#         ]

#     async def generate_invoice(self, company_id: int):
#         company = await self.session.get(
#             Company,
#             company_id,
#         )

#         if not company:
#             raise NotFoundError("Company not found")

#         sub = await self.get_subscription(company_id)

#         if not sub:
#             raise BadRequestError(
#                 "Company has no subscription"
#             )

#         plan = await self.session.get(
#             SubscriptionPlan,
#             sub.plan_id,
#         )

#         if not plan:
#             raise NotFoundError("Plan not found")

#         invoice = await InvoiceService(
#             self.session
#         ).create_for_subscription(
#             company_id=company_id,
#             plan=plan,
#             subscription=sub,
#             selected_services=sub.selected_services or [],
#             employee_count=sub.billed_seats,
#             due_in_days=7,
#         )

#         return {
#             "id": invoice.id,
#             "number": invoice.number,
#             "total": float(invoice.total),
#             "line_items": invoice.line_items,
#         }

#     async def list_payments(
#         self,
#         company_id: int | None = None,
#     ):
#         stmt = select(Payment).order_by(
#             Payment.created_at.desc()
#         )

#         if company_id:
#             stmt = stmt.where(
#                 Payment.company_id == company_id
#             )

#         rows = (
#             await self.session.execute(stmt)
#         ).scalars().all()

#         return [
#             {
#                 "id": p.id,
#                 "company_id": p.company_id,
#                 "invoice_id": p.invoice_id,
#                 "amount": float(p.amount),
#                 "method": p.method,
#                 "reference": p.reference,
#                 "created_at": p.created_at,
#             }
#             for p in rows
#         ]

#     async def record_payment(
#         self,
#         company_id: int,
#         invoice_id: int | None,
#         amount: float,
#         method: str = "manual",
#         reference: str | None = None,
#         metadata: dict | None = None,
#     ):
#         payment = Payment(
#             company_id=company_id,
#             invoice_id=invoice_id,
#             amount=amount,
#             method=method,
#             reference=reference,
#             meta=metadata or {},
#         )

#         self.session.add(payment)

#         if invoice_id:
#             invoice = await self.session.get(
#                 Invoice,
#                 invoice_id,
#             )

#             if invoice:
#                 invoice.amount_paid = (
#                     float(invoice.amount_paid) + amount
#                 )

#                 if invoice.amount_paid >= invoice.total:
#                     invoice.status = "paid"
#                     invoice.paid_at = datetime.utcnow()

#         await self.session.flush()

#         return {
#             "id": payment.id,
#             "amount": float(payment.amount),
#             "invoice_id": payment.invoice_id,
#         }

#     # -----------------------------------------------------
#     # Billing preview (per-user pricing)
#     # -----------------------------------------------------
#     async def preview_billing(
#         self,
#         company_id: int,
#         plan_id: int,
#         employee_count: int,
#         selected_services: list[str],
#     ) -> dict:
#         plan = await self.session.get(
#             SubscriptionPlan,
#             plan_id,
#         )

#         if not plan:
#             raise NotFoundError("Plan not found")

#         quote = await BillingCalculator(
#             self.session
#         ).quote(
#             plan=plan,
#             company_id=company_id,
#             extra_employee_count=employee_count,
#             selected_services=selected_services,
#         )

#         return quote.to_dict()




# app/services/platform_service.py
from __future__ import annotations

import calendar
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import NotFoundError
from app.models.billing import (
    CompanySubscription, Invoice, InvoiceStatus, Payment, PaymentStatus,
    SubscriptionPlan, SubscriptionStatus,
)


def _add_billing_interval(value: datetime, interval) -> datetime:
    v = interval.value if hasattr(interval, "value") else str(interval)
    months = {"monthly": 1, "quarterly": 3, "yearly": 12}.get(v, 1)
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


class PlatformService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_company(self, payload: dict) -> dict:
        import re
        import secrets

        from app.core.security import hash_password
        from app.exceptions import BadRequestError
        from app.models.company import Company
        from app.models.user import User, UserRole

        data = dict(payload)
        admin_name = (data.pop("admin_name", None) or "").strip()
        admin_email = (data.pop("admin_email", None) or "").strip().lower()
        admin_password = data.pop("admin_password", None)
        plan_id = data.pop("plan_id", None)
        selected_services = list(data.pop("selected_services", None) or ["core_hr"])
        if not plan_id:
            raise BadRequestError("A subscription plan is required")
        if not (data.get("name") or "").strip():
            raise BadRequestError("Company name is required")
        plan = await self.session.get(SubscriptionPlan, int(plan_id))
        if not plan or not plan.is_active:
            raise NotFoundError("Active subscription plan not found")
        if "core_hr" not in selected_services:
            selected_services.append("core_hr")
        if admin_password and not admin_email:
            raise BadRequestError("An admin email is required when setting an admin password")

        slug = (data.pop("slug", None) or "").strip().lower()
        if slug:
            if len(slug) > 64:
                raise BadRequestError("Company slug must be 64 characters or fewer")
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
                raise BadRequestError("Company slug must contain lowercase letters, numbers and single hyphens")
            exists = (await self.session.execute(
                select(Company.id).where(Company.slug == slug)
            )).scalar_one_or_none()
            if exists:
                raise BadRequestError("Company slug already in use")
        else:
            base_slug = re.sub(r"[^a-z0-9]+", "-", data["name"].strip().lower()).strip("-")
            base_slug = (base_slug or "company")[:64].rstrip("-")
            slug = base_slug
            suffix = 2
            while (await self.session.execute(
                select(Company.id).where(Company.slug == slug)
            )).scalar_one_or_none():
                suffix_text = f"-{suffix}"
                slug = f"{base_slug[:64 - len(suffix_text)].rstrip('-')}{suffix_text}"
                suffix += 1

        domain = (data.get("domain") or "").strip().lower() or None
        if domain:
            exists = (await self.session.execute(
                select(Company.id).where(Company.domain == domain)
            )).scalar_one_or_none()
            if exists:
                raise BadRequestError("Company domain already in use")

        credentials = None
        if admin_email:
            existing_user = (await self.session.execute(
                select(User.id).where(User.email == admin_email)
            )).scalar_one_or_none()
            if existing_user:
                raise BadRequestError("A user with this admin email already exists")

        company = Company(
            name=data["name"].strip(),
            slug=slug,
            domain=domain,
            billing_email=(data.get("billing_email") or "").strip().lower() or None,
            billing_phone=data.get("billing_phone"),
            timezone=data.get("timezone", "Asia/Kolkata"),
            currency=data.get("currency", "INR"),
        )
        self.session.add(company)
        await self.session.flush()

        if admin_email:
            password = admin_password or secrets.token_urlsafe(12)
            self.session.add(User(
                name=admin_name or f"{company.name} Admin",
                email=admin_email,
                hashed_password=hash_password(password),
                role=UserRole.company_admin,
                company_id=company.id,
            ))
            credentials = {"admin": {"email": admin_email, "password": password}}

        await self.assign_subscription(
            company.id,
            int(plan_id),
            paid=False,
            billed_seats=0,
            selected_services=selected_services,
        )
        await self.session.flush()
        return {"company": company, "credentials": credentials}

    async def get_subscription(self, company_id: int) -> dict | None:
        sub = (
            await self.session.execute(
                select(CompanySubscription)
                .where(CompanySubscription.company_id == company_id)
                .order_by(CompanySubscription.id.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        if not sub:
            return None
        plan = await self.session.get(SubscriptionPlan, sub.plan_id)
        from app.services.billing_calculator import BillingCalculator

        active_employee_count = await BillingCalculator(
            self.session
        ).count_employees(company_id)
        return {
            "id": sub.id,
            "company_id": sub.company_id,
            "plan_id": sub.plan_id,
            "status": sub.status.value if hasattr(sub.status, "value") else sub.status,
            "current_period_start": sub.current_period_start,
            "current_period_end": sub.current_period_end,
            "next_renewal_at": sub.next_renewal_at,
            "auto_renew": sub.auto_renew,
            "trial_ends_at": sub.trial_ends_at,
            "billed_seats": sub.billed_seats,
            "active_employee_count": active_employee_count,
            "selected_services": sub.selected_services or [],
            "cancel_at_period_end": sub.cancel_at_period_end,
            "plan": {
                "id": plan.id, "name": plan.name, "code": plan.code,
                "price": float(plan.price),
                "per_employee_price": float(plan.per_employee_price),
                "per_user_pricing": plan.per_user_pricing,
                "included_employees": plan.included_employees,
                "max_employees": plan.max_employees,
                "service_prices": plan.service_prices or {},
                "interval": plan.interval.value if hasattr(plan.interval, "value") else plan.interval,
                "currency": plan.currency,
            } if plan else None,
        }

    async def assign_subscription(
        self,
        company_id: int,
        plan_id: int,
        *,
        paid: bool = True,
        razorpay_payment_id: str | None = None,
        razorpay_order_id: str | None = None,
        billed_seats: int | None = None,
        selected_services: list[str] | None = None,
    ) -> CompanySubscription:
        plan = await self.session.get(SubscriptionPlan, plan_id)
        if not plan:
            raise NotFoundError("Plan not found")

        sub = (
            await self.session.execute(
                select(CompanySubscription)
                .where(CompanySubscription.company_id == company_id)
                .order_by(CompanySubscription.id.desc())
                .limit(1)
            )
        ).scalar_one_or_none()

        now = datetime.utcnow()
        period_end = _add_billing_interval(now, plan.interval)

        if not sub:
            sub = CompanySubscription(
                company_id=company_id, plan_id=plan_id,
                status=SubscriptionStatus.active,
                current_period_start=now, current_period_end=period_end,
                next_renewal_at=period_end, auto_renew=True,
                billed_seats=billed_seats or 0,
                selected_services=selected_services or [],
            )
            self.session.add(sub)
        else:
            sub.plan_id = plan_id
            sub.status = SubscriptionStatus.active
            sub.current_period_start = now
            sub.current_period_end = period_end
            sub.next_renewal_at = period_end
            sub.cancel_at_period_end = False
            if billed_seats is not None:
                sub.billed_seats = billed_seats
            if selected_services is not None:
                sub.selected_services = selected_services
            if razorpay_payment_id:
                sub.last_payment_id = razorpay_payment_id
            if razorpay_order_id:
                sub.last_order_id = razorpay_order_id

        await self.session.flush()
        return sub

    async def cancel_subscription(self, company_id: int) -> CompanySubscription:
        sub = (
            await self.session.execute(
                select(CompanySubscription)
                .where(CompanySubscription.company_id == company_id)
                .order_by(CompanySubscription.id.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        if not sub:
            raise NotFoundError("No subscription for company")
        sub.cancel_at_period_end = True
        sub.auto_renew = False
        return sub

    async def list_companies(self, q=None, page=1, size=50, active=None):
        from app.models.company import Company
        from app.models.user import User

        stmt = select(Company)
        if active is not None:
            stmt = stmt.where(Company.is_active.is_(active))
        if q:
            term = f"%{q.strip()}%"
            stmt = stmt.where(
                Company.name.ilike(term)
                | Company.slug.ilike(term)
                | Company.domain.ilike(term)
            )
        total = (await self.session.execute(
            select(func.count()).select_from(stmt.subquery())
        )).scalar_one()
        companies = (
            await self.session.execute(
                stmt.order_by(Company.created_at.desc())
                .offset((page - 1) * size)
                .limit(size)
            )
        ).scalars().all()

        company_ids = [company.id for company in companies]
        user_counts = {}
        active_user_counts = {}
        if company_ids:
            user_counts = dict(
                (await self.session.execute(
                    select(User.company_id, func.count(User.id))
                    .where(User.company_id.in_(company_ids))
                    .group_by(User.company_id)
                )).all()
            )
            active_user_counts = dict(
                (await self.session.execute(
                    select(User.company_id, func.count(User.id))
                    .where(
                        User.company_id.in_(company_ids),
                        User.is_active.is_(True),
                    )
                    .group_by(User.company_id)
                )).all()
            )

        subscriptions = []
        if company_ids:
            subscriptions = (
                await self.session.execute(
                    select(CompanySubscription)
                    .where(CompanySubscription.company_id.in_(company_ids))
                    .order_by(CompanySubscription.id.desc())
                )
            ).scalars().all()
        latest_by_company = {}
        for subscription in subscriptions:
            latest_by_company.setdefault(subscription.company_id, subscription)

        plan_ids = {sub.plan_id for sub in latest_by_company.values()}
        plans = {}
        if plan_ids:
            plans = {
                plan.id: plan
                for plan in (await self.session.execute(
                    select(SubscriptionPlan).where(SubscriptionPlan.id.in_(plan_ids))
                )).scalars().all()
            }

        items = []
        for company in companies:
            sub = latest_by_company.get(company.id)
            plan = plans.get(sub.plan_id) if sub else None
            items.append({
                "id": company.id,
                "name": company.name,
                "slug": company.slug,
                "is_active": company.is_active,
                "billing_email": company.billing_email,
                "created_at": company.created_at,
                "total_users": int(user_counts.get(company.id, 0)),
                "active_users": int(active_user_counts.get(company.id, 0)),
                "subscription": {
                    "id": sub.id,
                    "plan_id": sub.plan_id,
                    "status": sub.status.value,
                    "current_period_start": sub.current_period_start,
                    "current_period_end": sub.current_period_end,
                    "next_renewal_at": sub.next_renewal_at,
                    "auto_renew": sub.auto_renew,
                    "billed_seats": sub.billed_seats,
                    "selected_services": sub.selected_services or [],
                    "plan": {
                        "id": plan.id,
                        "name": plan.name,
                        "price": float(plan.price),
                        "per_employee_price": float(plan.per_employee_price),
                        "currency": plan.currency,
                        "interval": plan.interval.value,
                    } if plan else None,
                } if sub else None,
            })
        return {"items": items, "page": page, "size": size, "total": total}

    async def get_company(self, company_id: int):
        from app.models.company import Company
        from app.models.user import User

        c = await self.session.get(Company, company_id)
        if not c:
            raise NotFoundError("Company not found")
        total_users = (
            await self.session.execute(
                select(func.count(User.id)).where(User.company_id == company_id)
            )
        ).scalar_one()
        active_users = (
            await self.session.execute(
                select(func.count(User.id)).where(
                    User.company_id == company_id,
                    User.is_active.is_(True),
                )
            )
        ).scalar_one()
        sub = (
            await self.session.execute(
                select(CompanySubscription)
                .where(CompanySubscription.company_id == company_id)
                .order_by(CompanySubscription.id.desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        return {
            "company": c,
            "subscription": sub,
            "usage": {
                "total_users": int(total_users or 0),
                "active_users": int(active_users or 0),
            },
        }

    async def update_company(self, company_id: int, payload: dict):
        from app.models.company import Company
        company = await self.session.get(Company, company_id)
        if not company:
            raise NotFoundError("Company not found")
        allowed = {
            "name", "domain", "billing_email", "billing_phone",
            "timezone", "currency", "is_active",
        }
        for key, value in payload.items():
            if key in allowed and value is not None:
                setattr(company, key, value)
        await self.session.flush()
        return company

    async def get_company_owner(self, company_id: int):
        from app.models.company import Company
        from app.models.user import User
        c = await self.session.get(Company, company_id)
        if not c:
            raise NotFoundError("Company not found")
        owner = (
            await self.session.execute(
                select(User).where(User.company_id == company_id).order_by(User.id).limit(1)
            )
        ).scalar_one_or_none()
        return {"company": c, "owner": owner}

    async def stats(self) -> dict:
        from app.models.company import Company
        from app.models.user import User, UserRole
        total_companies = (await self.session.execute(select(func.count(Company.id)))).scalar() or 0
        active_companies = (await self.session.execute(
            select(func.count(Company.id)).where(Company.is_active.is_(True))
        )).scalar() or 0
        total_users = (await self.session.execute(
            select(func.count(User.id))
        )).scalar() or 0
        active_subs = (
            await self.session.execute(
                select(func.count(CompanySubscription.id)).where(
                    CompanySubscription.status == SubscriptionStatus.active
                )
            )
        ).scalar() or 0
        trialing = (await self.session.execute(
            select(func.count(CompanySubscription.id)).where(
                CompanySubscription.status == SubscriptionStatus.trialing
            )
        )).scalar() or 0
        past_due = (await self.session.execute(
            select(func.count(CompanySubscription.id)).where(
                CompanySubscription.status == SubscriptionStatus.past_due
            )
        )).scalar() or 0
        invoice_totals = (await self.session.execute(
            select(
                func.coalesce(func.sum(Invoice.total), 0),
                func.coalesce(func.sum(Invoice.amount_paid), 0),
            ).where(Invoice.status != InvoiceStatus.void)
        )).one()
        total_invoiced, invoice_paid = map(float, invoice_totals)
        collected = float((await self.session.execute(
            select(func.coalesce(func.sum(Payment.amount), 0)).where(
                Payment.status == PaymentStatus.succeeded
            )
        )).scalar() or 0)
        outstanding = max(total_invoiced - invoice_paid, 0)
        active_rows = (
            await self.session.execute(
                select(CompanySubscription, SubscriptionPlan)
                .join(SubscriptionPlan, SubscriptionPlan.id == CompanySubscription.plan_id)
                .where(CompanySubscription.status == SubscriptionStatus.active)
            )
        ).all()
        employee_rows = (
            await self.session.execute(
                select(User.company_id, func.count(User.id))
                .where(
                    User.company_id.is_not(None),
                    User.is_active.is_(True),
                    User.role.notin_(
                        (
                            UserRole.super_admin,
                            UserRole.company_admin,
                            UserRole.admin,
                            UserRole.hr_admin,
                        )
                    ),
                )
                .group_by(User.company_id)
            )
        ).all()
        employee_counts = {
            company_id: int(count) for company_id, count in employee_rows
        }
        mrr = 0.0
        for subscription, plan in active_rows:
            active_employees = employee_counts.get(subscription.company_id, 0)
            seats = max(
                active_employees - int(plan.included_employees or 0),
                0,
            ) if plan.per_user_pricing else 0
            recurring = float(plan.price or 0)
            recurring += float(plan.per_employee_price or 0) * seats
            recurring += sum(
                float((plan.service_prices or {}).get(code, 0) or 0)
                for code in (subscription.selected_services or [])
            )
            interval = (
                plan.interval.value
                if hasattr(plan.interval, "value")
                else str(plan.interval)
            )
            mrr += recurring * {"monthly": 1, "quarterly": 1 / 3, "yearly": 1 / 12}.get(
                interval, 1
            )
        return {
            "companies": {"total": total_companies, "active": active_companies},
            "users": total_users,
            "subscriptions": {
                "active": active_subs, "trialing": trialing, "past_due": past_due,
            },
            "total_invoiced": round(total_invoiced, 2),
            "total_paid": round(collected, 2),
            "outstanding": round(outstanding, 2),
            "mrr": round(mrr, 2),
            "arr": round(mrr * 12, 2),
            "suspended_companies": total_companies - active_companies,
        }

    async def list_invoices(self, company_id=None, status=None):
        from app.models.company import Company
        stmt = (
            select(Invoice, Company.name)
            .join(Company, Company.id == Invoice.company_id)
            .order_by(Invoice.issued_at.desc(), Invoice.id.desc())
        )
        if company_id is not None:
            stmt = stmt.where(Invoice.company_id == company_id)
        if status:
            stmt = stmt.where(Invoice.status == status)
        rows = (await self.session.execute(stmt)).all()
        return [
            {
                "id": invoice.id,
                "number": invoice.number,
                "company_id": invoice.company_id,
                "company_name": company_name,
                "subscription_id": invoice.subscription_id,
                "status": invoice.status.value,
                "currency": invoice.currency,
                "subtotal": float(invoice.subtotal),
                "tax": float(invoice.tax),
                "total": float(invoice.total),
                "amount_paid": float(invoice.amount_paid),
                "line_items": invoice.line_items or [],
                "issued_at": invoice.issued_at,
                "due_at": invoice.due_at,
                "paid_at": invoice.paid_at,
                "notes": invoice.notes,
            }
            for invoice, company_name in rows
        ]

    async def list_payments(self, company_id=None, limit=None):
        from app.models.company import Company
        stmt = (
            select(Payment, Company.name)
            .join(Company, Company.id == Payment.company_id)
            .order_by(Payment.created_at.desc(), Payment.id.desc())
        )
        if company_id is not None:
            stmt = stmt.where(Payment.company_id == company_id)
        if limit is not None:
            stmt = stmt.limit(limit)
        rows = (await self.session.execute(stmt)).all()
        return [
            {
                "id": payment.id,
                "company_id": payment.company_id,
                "company_name": company_name,
                "invoice_id": payment.invoice_id,
                "amount": float(payment.amount),
                "currency": payment.currency,
                "method": payment.method,
                "status": payment.status.value,
                "reference": payment.reference or payment.razorpay_payment_id,
                "paid_at": payment.paid_at,
                "created_at": payment.created_at,
            }
            for payment, company_name in rows
        ]

    async def generate_invoice(self, company_id: int):
        from app.exceptions import BadRequestError
        from app.services.invoice_service import InvoiceService
        result = await self.get_company(company_id)
        sub = result["subscription"]
        if not sub:
            raise BadRequestError("Company has no subscription")
        plan = await self.session.get(SubscriptionPlan, sub.plan_id)
        if not plan:
            raise NotFoundError("Subscription plan not found")
        return await InvoiceService(self.session).create_for_subscription(
            company_id=company_id,
            plan=plan,
            subscription=sub,
            selected_services=sub.selected_services or [],
            due_in_days=7,
            notes="Invoice generated by platform administrator",
        )

    @staticmethod
    def _offer_dict(offer, response_status=None, response_count=None):
        return {
            "id": offer.id,
            "category": offer.category,
            "title": offer.title,
            "summary": offer.summary,
            "description": offer.description,
            "destination_url": offer.destination_url,
            "price_per_employee": (
                float(offer.price_per_employee)
                if offer.price_per_employee is not None
                else None
            ),
            "currency": offer.currency,
            "starts_at": offer.starts_at,
            "ends_at": offer.ends_at,
            "is_active": offer.is_active,
            "created_at": offer.created_at,
            "response_status": response_status,
            "response_count": response_count,
        }

    async def list_offers(self) -> list[dict]:
        from app.models.platform_offer import CompanyOfferResponse, PlatformOffer

        offers = (
            await self.session.execute(
                select(PlatformOffer).order_by(
                    PlatformOffer.created_at.desc(), PlatformOffer.id.desc()
                )
            )
        ).scalars().all()
        counts = (
            await self.session.execute(
                select(
                    CompanyOfferResponse.offer_id,
                    CompanyOfferResponse.status,
                    func.count(CompanyOfferResponse.id),
                ).group_by(
                    CompanyOfferResponse.offer_id, CompanyOfferResponse.status
                )
            )
        ).all()
        count_map: dict[int, dict[str, int]] = {}
        for offer_id, status, count in counts:
            count_map.setdefault(offer_id, {})[status] = count
        return [
            self._offer_dict(offer, response_count=count_map.get(offer.id, {}))
            for offer in offers
        ]

    async def create_offer(self, payload: dict, actor_id: int) -> dict:
        from app.exceptions import BadRequestError
        from app.models.platform_offer import PlatformOffer

        category = payload.get("category")
        if category not in {"promotion", "insurance", "benefit", "advertisement"}:
            raise BadRequestError("Invalid offer category")
        payload["currency"] = (payload.get("currency") or "INR").upper()
        starts_at, ends_at = payload.get("starts_at"), payload.get("ends_at")
        if starts_at and ends_at and ends_at <= starts_at:
            raise BadRequestError("Offer end time must be after its start time")
        offer = PlatformOffer(**payload, created_by=actor_id)
        self.session.add(offer)
        await self.session.flush()
        return self._offer_dict(offer)

    async def list_offer_responses(self, offer_id: int) -> list[dict]:
        from app.models.company import Company
        from app.models.platform_offer import CompanyOfferResponse, PlatformOffer

        if not await self.session.get(PlatformOffer, offer_id):
            raise NotFoundError("Offer not found")
        rows = (await self.session.execute(
            select(CompanyOfferResponse, Company.name, Company.billing_email)
            .join(Company, Company.id == CompanyOfferResponse.company_id)
            .where(CompanyOfferResponse.offer_id == offer_id)
            .order_by(CompanyOfferResponse.responded_at.desc())
        )).all()
        return [
            {"company_id": response.company_id, "company_name": name,
             "billing_email": email, "status": response.status,
             "responded_at": response.responded_at}
            for response, name, email in rows
        ]

    async def update_offer(self, offer_id: int, payload: dict) -> dict:
        from app.exceptions import BadRequestError
        from app.exceptions import NotFoundError
        from app.models.platform_offer import PlatformOffer

        offer = await self.session.get(PlatformOffer, offer_id)
        if not offer:
            raise NotFoundError("Offer not found")
        if "category" in payload and payload["category"] not in {
            "promotion", "insurance", "benefit", "advertisement"
        }:
            raise BadRequestError("Invalid offer category")
        starts_at = payload.get("starts_at", offer.starts_at)
        ends_at = payload.get("ends_at", offer.ends_at)
        if starts_at and ends_at and ends_at <= starts_at:
            raise BadRequestError("Offer end time must be after its start time")
        if any(
            key in payload and not payload[key]
            for key in ("title", "summary", "category")
        ):
            raise BadRequestError("Title, summary and category cannot be empty")
        if "is_active" in payload and payload["is_active"] is None:
            raise BadRequestError("Active status cannot be null")
        if "currency" in payload:
            currency = payload["currency"]
            if not currency or len(currency) != 3 or not currency.isalpha():
                raise BadRequestError("Currency must be a three-letter code")
            payload["currency"] = currency.upper()
        for key, value in payload.items():
            setattr(offer, key, value)
        await self.session.flush()
        return self._offer_dict(offer)

    async def list_company_offers(self, company_id: int) -> list[dict]:
        from app.models.platform_offer import CompanyOfferResponse, PlatformOffer

        now = datetime.utcnow()
        offers = (
            await self.session.execute(
                select(PlatformOffer).where(
                    PlatformOffer.is_active.is_(True),
                    (PlatformOffer.starts_at.is_(None) | (PlatformOffer.starts_at <= now)),
                    (PlatformOffer.ends_at.is_(None) | (PlatformOffer.ends_at > now)),
                ).order_by(PlatformOffer.created_at.desc(), PlatformOffer.id.desc())
            )
        ).scalars().all()
        responses = (
            await self.session.execute(
                select(CompanyOfferResponse.offer_id, CompanyOfferResponse.status).where(
                    CompanyOfferResponse.company_id == company_id
                )
            )
        ).all()
        response_map = {offer_id: status for offer_id, status in responses}
        return [
            self._offer_dict(offer, response_map.get(offer.id))
            for offer in offers
            if offer.id not in response_map
        ]

    async def respond_to_offer(
        self, company_id: int, offer_id: int, user_id: int, status: str
    ) -> dict:
        from app.exceptions import BadRequestError, NotFoundError
        from app.models.platform_offer import CompanyOfferResponse, PlatformOffer

        if status not in {"interested", "dismissed"}:
            raise BadRequestError("Response must be interested or dismissed")
        offer = (await self.session.execute(
            select(PlatformOffer).where(PlatformOffer.id == offer_id).with_for_update()
        )).scalar_one_or_none()
        if not offer or not offer.is_active:
            raise NotFoundError("Offer not found or inactive")
        now = datetime.utcnow()
        if (offer.starts_at and offer.starts_at > now) or (
            offer.ends_at and offer.ends_at <= now
        ):
            raise NotFoundError("Offer is not currently available")

        response = (
            await self.session.execute(
                select(CompanyOfferResponse).where(
                    CompanyOfferResponse.company_id == company_id,
                    CompanyOfferResponse.offer_id == offer_id,
                ).with_for_update()
            )
        ).scalar_one_or_none()
        if response is None:
            response = CompanyOfferResponse(
                company_id=company_id,
                offer_id=offer_id,
                user_id=user_id,
                status=status,
            )
            self.session.add(response)
        else:
            response.user_id = user_id
            response.status = status
            response.responded_at = now
        await self.session.flush()
        return {"offer_id": offer_id, "status": response.status}