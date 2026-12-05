# # app/api/v1/org.py
# from fastapi import APIRouter, Query, status
# from sqlalchemy import select

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.branch import Branch
# from app.models.department import Department
# from app.models.designation import Designation
# from app.models.employee_org import EmployeeOrg
# from app.models.team import Team
# from app.models.user import User, UserRole
# from app.repositories.org_repository import OrgRepository
# from app.schemas.org import (
#     BranchCreate, BranchRead,
#     DepartmentCreate, DepartmentRead, DepartmentUpdate,
#     DesignationCreate, DesignationRead,
#     EmployeeOrgUpdate, OrgNode,
#     TeamOrgCreate,
# )

# router = APIRouter(prefix="/org", tags=["organization"])

# MANAGE_ROLES = (
#     UserRole.super_admin, UserRole.company_admin,
#     UserRole.admin, UserRole.hr_admin, UserRole.hr,
# )


# def _require_manage(user: User):
#     if user.role not in MANAGE_ROLES:
#         raise ForbiddenError("You cannot manage organization structure")


# async def _ensure_user_in_company(session, user_id: int, company_id: int) -> User:
#     res = await session.execute(
#         select(User).where(User.id == user_id, User.company_id == company_id)
#     )
#     u = res.scalar_one_or_none()
#     if not u:
#         raise NotFoundError(f"User {user_id} not found in your company")
#     return u


# # ── DEPARTMENTS ────────────────────────────────────────────
# @router.get("/departments", response_model=list[DepartmentRead])
# async def list_departments(
#     session: DbSession, _: CurrentUser, company: CurrentCompany,
# ):
#     repo = OrgRepository(session)
#     rows = await repo.list_departments(company.id)
#     out: list[DepartmentRead] = []
#     for d in rows:
#         count = await repo.department_headcount(d.id, company.id)
#         out.append(DepartmentRead(
#             id=d.id, name=d.name, code=d.code,
#             head_user_id=d.head_user_id,
#             head_name=d.head.name if d.head else None,
#             headcount=count, is_active=d.is_active,
#         ))
#     return out


# @router.post("/departments", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
# async def create_department(
#     payload: DepartmentCreate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)
#     repo = OrgRepository(session)

#     existing = await repo.list_departments(company.id)
#     if any(d.code.lower() == payload.code.lower() for d in existing):
#         raise ConflictError(f"Department code '{payload.code}' already exists")

#     if payload.head_user_id:
#         await _ensure_user_in_company(session, payload.head_user_id, company.id)

#     dept = Department(
#         company_id=company.id,
#         name=payload.name.strip(),
#         code=payload.code.strip().upper(),
#         head_user_id=payload.head_user_id,
#     )
#     session.add(dept)
#     await session.commit()
#     await session.refresh(dept)

#     return DepartmentRead(
#         id=dept.id, name=dept.name, code=dept.code,
#         head_user_id=dept.head_user_id,
#         head_name=dept.head.name if dept.head else None,
#         headcount=0, is_active=dept.is_active,
#     )


# @router.put("/departments/{dept_id}", response_model=DepartmentRead)
# async def update_department(
#     dept_id: int, payload: DepartmentUpdate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)
#     repo = OrgRepository(session)
#     dept = await repo.get_department(dept_id, company.id)
#     if not dept:
#         raise NotFoundError("Department not found")

#     if payload.head_user_id:
#         await _ensure_user_in_company(session, payload.head_user_id, company.id)

#     if payload.name is not None:
#         dept.name = payload.name.strip()
#     if payload.code is not None:
#         dept.code = payload.code.strip().upper()
#     if payload.head_user_id is not None:
#         dept.head_user_id = payload.head_user_id
#     if payload.is_active is not None:
#         dept.is_active = payload.is_active

#     await session.commit()
#     await session.refresh(dept)
#     count = await repo.department_headcount(dept.id, company.id)
#     return DepartmentRead(
#         id=dept.id, name=dept.name, code=dept.code,
#         head_user_id=dept.head_user_id,
#         head_name=dept.head.name if dept.head else None,
#         headcount=count, is_active=dept.is_active,
#     )


# @router.delete("/departments/{dept_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_department(
#     dept_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)
#     repo = OrgRepository(session)
#     dept = await repo.get_department(dept_id, company.id)
#     if not dept:
#         raise NotFoundError("Department not found")
#     dept.is_active = False
#     await session.commit()
#     return None


# # ── TEAMS ──────────────────────────────────────────────────
# @router.get("/teams")
# async def list_org_teams(
#     session: DbSession, _: CurrentUser, company: CurrentCompany,
#     department_id: int | None = Query(None),
# ):
#     repo = OrgRepository(session)
#     rows = await repo.list_teams(company.id, department_id)
#     return [
#         {
#             "id": t.id, "team_name": t.team_name,
#             "department_id": t.department_id,
#             "description": t.description, "lead_id": t.lead_id,
#         }
#         for t in rows
#     ]


# @router.post("/teams", status_code=status.HTTP_201_CREATED)
# async def create_org_team(
#     payload: TeamOrgCreate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)

#     res = await session.execute(
#         select(Department).where(
#             Department.id == payload.department_id,
#             Department.company_id == company.id,
#         )
#     )
#     if not res.scalar_one_or_none():
#         raise NotFoundError("Department not found in your company")

#     res = await session.execute(
#         select(Team).where(
#             Team.team_name == payload.team_name,
#             Team.company_id == company.id,
#         )
#     )
#     if res.scalar_one_or_none():
#         raise ConflictError("A team with this name already exists in your company")

#     if payload.lead_id:
#         await _ensure_user_in_company(session, payload.lead_id, company.id)

#     team = Team(
#         company_id=company.id,
#         department_id=payload.department_id,
#         team_name=payload.team_name.strip(),
#         description=payload.description,
#         lead_id=payload.lead_id,
#     )
#     session.add(team)
#     await session.commit()
#     await session.refresh(team)
#     return {"id": team.id, "team_name": team.team_name, "department_id": team.department_id}


# # ── DESIGNATIONS ──────────────────────────────────────────
# @router.get("/designations", response_model=list[DesignationRead])
# async def list_designations(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     repo = OrgRepository(session)
#     rows = await repo.list_designations(company.id)
#     return [DesignationRead.model_validate(d) for d in rows]


# @router.post("/designations", response_model=DesignationRead, status_code=status.HTTP_201_CREATED)
# async def create_designation(
#     payload: DesignationCreate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)

#     res = await session.execute(
#         select(Designation).where(
#             Designation.title == payload.title,
#             Designation.company_id == company.id,
#         )
#     )
#     if res.scalar_one_or_none():
#         raise ConflictError(f"Designation '{payload.title}' already exists")

#     d = Designation(
#         company_id=company.id, title=payload.title.strip(), level=payload.level,
#     )
#     session.add(d)
#     await session.commit()
#     await session.refresh(d)
#     return DesignationRead.model_validate(d)


# # ── BRANCHES ──────────────────────────────────────────────
# @router.get("/branches", response_model=list[BranchRead])
# async def list_branches(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     repo = OrgRepository(session)
#     rows = await repo.list_branches(company.id)
#     return [BranchRead.model_validate(b) for b in rows]


# @router.post("/branches", response_model=BranchRead, status_code=status.HTTP_201_CREATED)
# async def create_branch(
#     payload: BranchCreate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)

#     res = await session.execute(
#         select(Branch).where(
#             Branch.name == payload.name,
#             Branch.company_id == company.id,
#         )
#     )
#     if res.scalar_one_or_none():
#         raise ConflictError(f"Branch '{payload.name}' already exists")

#     b = Branch(company_id=company.id, name=payload.name.strip(), address=payload.address)
#     session.add(b)
#     await session.commit()
#     await session.refresh(b)
#     return BranchRead.model_validate(b)


# # ── EMPLOYEE ORG ASSIGNMENT ───────────────────────────────
# @router.put("/employees/{user_id}")
# async def assign_employee_org(
#     user_id: int, payload: EmployeeOrgUpdate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)
#     await _ensure_user_in_company(session, user_id, company.id)

#     repo = OrgRepository(session)
#     org = await repo.get_employee_org(user_id, company.id)
#     if not org:
#         org = EmployeeOrg(company_id=company.id, user_id=user_id)
#         session.add(org)

#     # 1. Validation blocks
#     if payload.department_id:
#         res = await session.execute(
#             select(Department).where(Department.id == payload.department_id, Department.company_id == company.id)
#         )
#         if not res.scalar_one_or_none():
#             raise NotFoundError("Department not found in your company")

#     if payload.team_id:
#         res = await session.execute(
#             select(Team).where(Team.id == payload.team_id, Team.company_id == company.id)
#         )
#         if not res.scalar_one_or_none():
#             raise NotFoundError("Team not found in your company")

#     if payload.designation_id:
#         res = await session.execute(
#             select(Designation).where(Designation.id == payload.designation_id, Designation.company_id == company.id)
#         )
#         if not res.scalar_one_or_none():
#             raise NotFoundError("Designation not found in your company")

#     if payload.branch_id:
#         res = await session.execute(
#             select(Branch).where(Branch.id == payload.branch_id, Branch.company_id == company.id)
#         )
#         if not res.scalar_one_or_none():
#             raise NotFoundError("Branch not found in your company")

#     if payload.manager_id:
#         await _ensure_user_in_company(session, payload.manager_id, company.id)
#         if payload.manager_id == user_id:
#             raise ConflictError("A user cannot be their own manager")

#     # 2. Apply updates (respecting nulls to allow unassigning)
#     payload_data = payload.model_dump(exclude_unset=True)
#     for field in (
#         "department_id", "team_id", "designation_id",
#         "branch_id", "manager_id", "employment_type", "date_of_joining",
#     ):
#         if field in payload_data:
#             setattr(org, field, payload_data[field])

#     await session.commit()
#     await session.refresh(org)
#     return {"success": True, "id": org.id}


# # ── ORG TREE ──────────────────────────────────────────────
# @router.get("/tree", response_model=list[OrgNode])
# async def get_org_tree(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     repo = OrgRepository(session)
#     rows = await repo.list_employee_org(company.id)

#     node_map: dict[int, OrgNode] = {}
#     for o in rows:
#         u = o.user
#         if not u or u.company_id != company.id:
#             continue
#         node_map[u.id] = OrgNode(
#             id=o.id, user_id=u.id, name=u.name, email=u.email,
#             employee_id=u.employee_id, profile_image=u.profile_image,
#             designation=(o.designation.title if o.designation else u.designation),
#             designation_level=(o.designation.level if o.designation else None),
#             department=o.department.name if o.department else None,
#             team=o.team.team_name if o.team else None,
#             branch=o.branch.name if o.branch else None,
#             manager_id=o.manager_id,
#             employment_type=o.employment_type,
#             children=[],
#         )

#     roots: list[OrgNode] = []
#     for o in rows:
#         u = o.user
#         if not u or u.id not in node_map:
#             continue
#         node = node_map[u.id]
#         if o.manager_id and o.manager_id in node_map:
#             node_map[o.manager_id].children.append(node)
#         else:
#             roots.append(node)
#     return roots


# # ── FLAT LIST ─────────────────────────────────────────────
# @router.get("/employees", response_model=list[OrgNode])
# async def list_org_employees(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     repo = OrgRepository(session)
#     rows = await repo.list_employee_org(company.id)
#     out: list[OrgNode] = []
#     for o in rows:
#         u = o.user
#         if not u or u.company_id != company.id:
#             continue
#         out.append(OrgNode(
#             id=o.id, user_id=u.id, name=u.name, email=u.email,
#             employee_id=u.employee_id, profile_image=u.profile_image,
#             designation=(o.designation.title if o.designation else u.designation),
#             designation_level=(o.designation.level if o.designation else None),
#             department=o.department.name if o.department else None,
#             team=o.team.team_name if o.team else None,
#             branch=o.branch.name if o.branch else None,
#             manager_id=o.manager_id, employment_type=o.employment_type,
#         ))
#     return out




# # app/api/v1/org.py
# from fastapi import APIRouter, Query, status
# from sqlalchemy import select

# from app.api.deps import CurrentCompany, CurrentUser, DbSession
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.branch import Branch
# from app.models.department import Department
# from app.models.designation import Designation
# from app.models.employee_org import EmployeeOrg
# from app.models.team import Team
# from app.models.user import User, UserRole
# from app.repositories.org_repository import OrgRepository
# from app.schemas.org import (
#     BranchCreate, BranchRead,
#     DepartmentCreate, DepartmentRead, DepartmentUpdate,
#     DesignationCreate, DesignationRead,
#     EmployeeOrgUpdate, OrgNode,
#     TeamOrgCreate,
# )

# router = APIRouter(prefix="/org", tags=["organization"])

# MANAGE_ROLES = (
#     UserRole.super_admin, UserRole.company_admin,
#     UserRole.admin, UserRole.hr_admin, UserRole.hr,
# )


# def _require_manage(user: User):
#     if user.role not in MANAGE_ROLES:
#         raise ForbiddenError("You cannot manage organization structure")


# async def _ensure_user_in_company(session, user_id: int, company_id: int) -> User:
#     res = await session.execute(
#         select(User).where(User.id == user_id, User.company_id == company_id)
#     )
#     u = res.scalar_one_or_none()
#     if not u:
#         raise NotFoundError(f"User {user_id} not found in your company")
#     return u


# # ─────────────────────────────────────────────────────────────
# # Helper: build the raw node dict for one EmployeeOrg row
# # ─────────────────────────────────────────────────────────────
# def _org_row_to_node_dict(o: EmployeeOrg) -> dict:
#     u = o.user
#     return {
#         "id": o.id,
#         "user_id": u.id,
#         "name": u.name,
#         "email": u.email,
#         "employee_id": u.employee_id,
#         "profile_image": u.profile_image,
#         "designation": (
#             o.designation.title if o.designation else u.designation
#         ),
#         "designation_level": (
#             o.designation.level if o.designation else None
#         ),
#         "department": o.department.name if o.department else None,
#         "team": o.team.team_name if o.team else None,
#         "branch": o.branch.name if o.branch else None,
#         "manager_id": o.manager_id,
#         "employment_type": o.employment_type,
#         # raw IDs
#         "department_id": o.department_id,
#         "team_id": o.team_id,
#         "designation_id": o.designation_id,
#         "branch_id": o.branch_id,
#         "children": [],
#     }


# # ── DEPARTMENTS ────────────────────────────────────────────
# @router.get("/departments", response_model=list[DepartmentRead])
# async def list_departments(
#     session: DbSession, _: CurrentUser, company: CurrentCompany,
# ):
#     repo = OrgRepository(session)
#     rows = await repo.list_departments(company.id)
#     out: list[DepartmentRead] = []
#     for d in rows:
#         count = await repo.department_headcount(d.id, company.id)
#         out.append(DepartmentRead(
#             id=d.id, name=d.name, code=d.code,
#             head_user_id=d.head_user_id,
#             head_name=d.head.name if d.head else None,
#             headcount=count, is_active=d.is_active,
#         ))
#     return out


# @router.post("/departments", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
# async def create_department(
#     payload: DepartmentCreate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)
#     repo = OrgRepository(session)

#     existing = await repo.list_departments(company.id)
#     if any(d.code.lower() == payload.code.lower() for d in existing):
#         raise ConflictError(f"Department code '{payload.code}' already exists")

#     if payload.head_user_id:
#         await _ensure_user_in_company(session, payload.head_user_id, company.id)

#     dept = Department(
#         company_id=company.id,
#         name=payload.name.strip(),
#         code=payload.code.strip().upper(),
#         head_user_id=payload.head_user_id,
#     )
#     session.add(dept)
#     await session.commit()
#     await session.refresh(dept)

#     return DepartmentRead(
#         id=dept.id, name=dept.name, code=dept.code,
#         head_user_id=dept.head_user_id,
#         head_name=dept.head.name if dept.head else None,
#         headcount=0, is_active=dept.is_active,
#     )


# @router.put("/departments/{dept_id}", response_model=DepartmentRead)
# async def update_department(
#     dept_id: int, payload: DepartmentUpdate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)
#     repo = OrgRepository(session)
#     dept = await repo.get_department(dept_id, company.id)
#     if not dept:
#         raise NotFoundError("Department not found")

#     if payload.head_user_id:
#         await _ensure_user_in_company(session, payload.head_user_id, company.id)

#     if payload.name is not None:
#         dept.name = payload.name.strip()
#     if payload.code is not None:
#         dept.code = payload.code.strip().upper()
#     if payload.head_user_id is not None:
#         dept.head_user_id = payload.head_user_id
#     if payload.is_active is not None:
#         dept.is_active = payload.is_active

#     await session.commit()
#     await session.refresh(dept)
#     count = await repo.department_headcount(dept.id, company.id)
#     return DepartmentRead(
#         id=dept.id, name=dept.name, code=dept.code,
#         head_user_id=dept.head_user_id,
#         head_name=dept.head.name if dept.head else None,
#         headcount=count, is_active=dept.is_active,
#     )


# @router.delete("/departments/{dept_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_department(
#     dept_id: int, session: DbSession, user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)
#     repo = OrgRepository(session)
#     dept = await repo.get_department(dept_id, company.id)
#     if not dept:
#         raise NotFoundError("Department not found")
#     dept.is_active = False
#     await session.commit()
#     return None


# # ── TEAMS ──────────────────────────────────────────────────
# @router.get("/teams")
# async def list_org_teams(
#     session: DbSession, _: CurrentUser, company: CurrentCompany,
#     department_id: int | None = Query(None),
# ):
#     repo = OrgRepository(session)
#     rows = await repo.list_teams(company.id, department_id)
#     return [
#         {
#             "id": t.id, "team_name": t.team_name,
#             "department_id": t.department_id,
#             "description": t.description, "lead_id": t.lead_id,
#         }
#         for t in rows
#     ]


# @router.post("/teams", status_code=status.HTTP_201_CREATED)
# async def create_org_team(
#     payload: TeamOrgCreate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)

#     res = await session.execute(
#         select(Department).where(
#             Department.id == payload.department_id,
#             Department.company_id == company.id,
#         )
#     )
#     if not res.scalar_one_or_none():
#         raise NotFoundError("Department not found in your company")

#     res = await session.execute(
#         select(Team).where(
#             Team.team_name == payload.team_name,
#             Team.company_id == company.id,
#         )
#     )
#     if res.scalar_one_or_none():
#         raise ConflictError("A team with this name already exists in your company")

#     if payload.lead_id:
#         await _ensure_user_in_company(session, payload.lead_id, company.id)

#     team = Team(
#         company_id=company.id,
#         department_id=payload.department_id,
#         team_name=payload.team_name.strip(),
#         description=payload.description,
#         lead_id=payload.lead_id,
#     )
#     session.add(team)
#     await session.commit()
#     await session.refresh(team)
#     return {
#         "id": team.id, "team_name": team.team_name,
#         "department_id": team.department_id,
#     }


# # ── DESIGNATIONS ──────────────────────────────────────────
# @router.get("/designations", response_model=list[DesignationRead])
# async def list_designations(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     repo = OrgRepository(session)
#     rows = await repo.list_designations(company.id)
#     return [DesignationRead.model_validate(d) for d in rows]


# @router.post("/designations", response_model=DesignationRead, status_code=status.HTTP_201_CREATED)
# async def create_designation(
#     payload: DesignationCreate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)

#     res = await session.execute(
#         select(Designation).where(
#             Designation.title == payload.title,
#             Designation.company_id == company.id,
#         )
#     )
#     if res.scalar_one_or_none():
#         raise ConflictError(f"Designation '{payload.title}' already exists")

#     d = Designation(
#         company_id=company.id, title=payload.title.strip(), level=payload.level,
#     )
#     session.add(d)
#     await session.commit()
#     await session.refresh(d)
#     return DesignationRead.model_validate(d)


# # ── BRANCHES ──────────────────────────────────────────────
# @router.get("/branches", response_model=list[BranchRead])
# async def list_branches(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     repo = OrgRepository(session)
#     rows = await repo.list_branches(company.id)
#     return [BranchRead.model_validate(b) for b in rows]


# @router.post("/branches", response_model=BranchRead, status_code=status.HTTP_201_CREATED)
# async def create_branch(
#     payload: BranchCreate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)

#     res = await session.execute(
#         select(Branch).where(
#             Branch.name == payload.name,
#             Branch.company_id == company.id,
#         )
#     )
#     if res.scalar_one_or_none():
#         raise ConflictError(f"Branch '{payload.name}' already exists")

#     b = Branch(company_id=company.id, name=payload.name.strip(), address=payload.address)
#     session.add(b)
#     await session.commit()
#     await session.refresh(b)
#     return BranchRead.model_validate(b)


# # ── EMPLOYEE ORG ASSIGNMENT ───────────────────────────────
# @router.put("/employees/{user_id}")
# async def assign_employee_org(
#     user_id: int, payload: EmployeeOrgUpdate, session: DbSession,
#     user: CurrentUser, company: CurrentCompany,
# ):
#     _require_manage(user)
#     await _ensure_user_in_company(session, user_id, company.id)

#     repo = OrgRepository(session)
#     org = await repo.get_employee_org(user_id, company.id)
#     if not org:
#         org = EmployeeOrg(company_id=company.id, user_id=user_id)
#         session.add(org)

#     # 1. Validation
#     if payload.department_id:
#         res = await session.execute(
#             select(Department).where(
#                 Department.id == payload.department_id,
#                 Department.company_id == company.id,
#             )
#         )
#         if not res.scalar_one_or_none():
#             raise NotFoundError("Department not found in your company")

#     if payload.team_id:
#         res = await session.execute(
#             select(Team).where(Team.id == payload.team_id, Team.company_id == company.id)
#         )
#         if not res.scalar_one_or_none():
#             raise NotFoundError("Team not found in your company")

#     if payload.designation_id:
#         res = await session.execute(
#             select(Designation).where(
#                 Designation.id == payload.designation_id,
#                 Designation.company_id == company.id,
#             )
#         )
#         if not res.scalar_one_or_none():
#             raise NotFoundError("Designation not found in your company")

#     if payload.branch_id:
#         res = await session.execute(
#             select(Branch).where(Branch.id == payload.branch_id, Branch.company_id == company.id)
#         )
#         if not res.scalar_one_or_none():
#             raise NotFoundError("Branch not found in your company")

#     if payload.manager_id:
#         await _ensure_user_in_company(session, payload.manager_id, company.id)
#         if payload.manager_id == user_id:
#             raise ConflictError("A user cannot be their own manager")

#     # 2. Apply (respect explicit nulls for un-assignment)
#     payload_data = payload.model_dump(exclude_unset=True)
#     for field in (
#         "department_id", "team_id", "designation_id",
#         "branch_id", "manager_id", "employment_type", "date_of_joining",
#     ):
#         if field in payload_data:
#             setattr(org, field, payload_data[field])

#     await session.commit()
#     await session.refresh(org)
#     return {"success": True, "id": org.id}


# # ── ORG TREE (FIXED) ──────────────────────────────────────
# @router.get("/tree", response_model=list[OrgNode])
# async def get_org_tree(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     """
#     Returns a nested tree. We build plain dicts first (to avoid the Pydantic
#     `children=[]` serialization quirk), then let FastAPI validate through
#     `OrgNode`.
#     """
#     repo = OrgRepository(session)
#     rows = await repo.list_employee_org(company.id)

#     # Step 1: build node dict map keyed by User.id
#     nodes: dict[int, dict] = {}
#     for o in rows:
#         u = o.user
#         if not u or u.company_id != company.id:
#             continue
#         nodes[u.id] = _org_row_to_node_dict(o)

#     # Step 2: attach children / collect roots
#     roots: list[dict] = []
#     for uid, node in nodes.items():
#         mgr = node.get("manager_id")
#         if mgr and mgr in nodes and mgr != uid:
#             nodes[mgr]["children"].append(node)
#         else:
#             roots.append(node)

#     return roots  # FastAPI validates against list[OrgNode]


# # ── FLAT LIST (FIXED) ─────────────────────────────────────
# @router.get("/employees", response_model=list[OrgNode])
# async def list_org_employees(session: DbSession, _: CurrentUser, company: CurrentCompany):
#     repo = OrgRepository(session)
#     rows = await repo.list_employee_org(company.id)
#     out: list[dict] = []
#     for o in rows:
#         u = o.user
#         if not u or u.company_id != company.id:
#             continue
#         out.append(_org_row_to_node_dict(o))
#     return out  # FastAPI validates against list[OrgNode]






# app/api/v1/endpoints/org.py
from fastapi import APIRouter, Query, status
from sqlalchemy import select

from app.api.deps import CurrentCompany, CurrentUser, DbSession
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.branch import Branch
from app.models.department import Department
from app.models.designation import Designation
from app.models.employee_org import EmployeeOrg
from app.models.team import Team
from app.models.user import User, UserRole
from app.repositories.org_repository import OrgRepository
from app.schemas.org import (
    BranchCreate,
    BranchRead,
    DepartmentCreate,
    DepartmentRead,
    DepartmentUpdate,
    DesignationCreate,
    DesignationRead,
    EmployeeOrgUpdate,
    OrgNode,
    TeamOrgCreate,
)

router = APIRouter(prefix="/org", tags=["organization"])

MANAGE_ROLES = (
    UserRole.super_admin,
    UserRole.company_admin,
    UserRole.admin,
    UserRole.hr_admin,
    UserRole.hr,
)


def _require_manage(user: User):
    if user.role not in MANAGE_ROLES:
        raise ForbiddenError("You cannot manage organization structure")


async def _ensure_user_in_company(session, user_id: int, company_id: int) -> User:
    res = await session.execute(
        select(User).where(User.id == user_id, User.company_id == company_id)
    )
    u = res.scalar_one_or_none()
    if not u:
        raise NotFoundError(f"User {user_id} not found in your company")
    return u


# ─────────────────────────────────────────────────────────────
# Helper: build the raw node dict for one EmployeeOrg row
# ─────────────────────────────────────────────────────────────
def _org_row_to_node_dict(o: EmployeeOrg) -> dict:
    u = o.user
    return {
        "id": o.id,
        "user_id": u.id,
        "name": getattr(u, "name", "") or "",
        "email": getattr(u, "email", None),
        "employee_id": getattr(u, "employee_id", None),
        "profile_image": getattr(u, "profile_image", None),
        "designation": (
            o.designation.title
            if o.designation
            else getattr(u, "designation", None)
        ),
        "designation_level": (
            getattr(o.designation, "level", None) if o.designation else None
        ),
        "department": o.department.name if o.department else None,
        "team": o.team.team_name if o.team else None,
        "branch": o.branch.name if o.branch else None,
        "manager_id": o.manager_id,
        "employment_type": o.employment_type,
        "department_id": o.department_id,
        "team_id": o.team_id,
        "designation_id": o.designation_id,
        "branch_id": o.branch_id,
        "children": [],
    }


# ── DEPARTMENTS ────────────────────────────────────────────
@router.get("/departments", response_model=list[DepartmentRead])
async def list_departments(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = OrgRepository(session)
    rows = await repo.list_departments(company.id)
    out: list[DepartmentRead] = []
    for d in rows:
        count = await repo.department_headcount(d.id, company.id)
        out.append(
            DepartmentRead(
                id=d.id,
                name=d.name,
                code=d.code,
                head_user_id=d.head_user_id,
                head_name=d.head.name if d.head else None,
                headcount=count,
                is_active=d.is_active,
            )
        )
    return out


@router.post(
    "/departments",
    response_model=DepartmentRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_department(
    payload: DepartmentCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = OrgRepository(session)

    existing = await repo.list_departments(company.id)
    if any(d.code.lower() == payload.code.lower() for d in existing):
        raise ConflictError(f"Department code '{payload.code}' already exists")

    if payload.head_user_id:
        await _ensure_user_in_company(session, payload.head_user_id, company.id)

    dept = Department(
        company_id=company.id,
        name=payload.name.strip(),
        code=payload.code.strip().upper(),
        head_user_id=payload.head_user_id,
    )
    session.add(dept)
    await session.commit()
    await session.refresh(dept)

    return DepartmentRead(
        id=dept.id,
        name=dept.name,
        code=dept.code,
        head_user_id=dept.head_user_id,
        head_name=dept.head.name if dept.head else None,
        headcount=0,
        is_active=dept.is_active,
    )


@router.put("/departments/{dept_id}", response_model=DepartmentRead)
async def update_department(
    dept_id: int,
    payload: DepartmentUpdate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = OrgRepository(session)
    dept = await repo.get_department(dept_id, company.id)
    if not dept:
        raise NotFoundError("Department not found")

    if payload.head_user_id:
        await _ensure_user_in_company(session, payload.head_user_id, company.id)

    if payload.name is not None:
        dept.name = payload.name.strip()
    if payload.code is not None:
        dept.code = payload.code.strip().upper()
    if payload.head_user_id is not None:
        dept.head_user_id = payload.head_user_id
    if payload.is_active is not None:
        dept.is_active = payload.is_active

    await session.commit()
    await session.refresh(dept)
    count = await repo.department_headcount(dept.id, company.id)
    return DepartmentRead(
        id=dept.id,
        name=dept.name,
        code=dept.code,
        head_user_id=dept.head_user_id,
        head_name=dept.head.name if dept.head else None,
        headcount=count,
        is_active=dept.is_active,
    )


@router.delete("/departments/{dept_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department(
    dept_id: int,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    repo = OrgRepository(session)
    dept = await repo.get_department(dept_id, company.id)
    if not dept:
        raise NotFoundError("Department not found")
    dept.is_active = False
    await session.commit()
    return None


# ── TEAMS ──────────────────────────────────────────────────
@router.get("/teams")
async def list_org_teams(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
    department_id: int | None = Query(None),
):
    repo = OrgRepository(session)
    rows = await repo.list_teams(company.id, department_id)
    return [
        {
            "id": t.id,
            "team_name": t.team_name,
            "department_id": t.department_id,
            "description": t.description,
            "lead_id": t.lead_id,
        }
        for t in rows
    ]


@router.post("/teams", status_code=status.HTTP_201_CREATED)
async def create_org_team(
    payload: TeamOrgCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)

    res = await session.execute(
        select(Department).where(
            Department.id == payload.department_id,
            Department.company_id == company.id,
        )
    )
    if not res.scalar_one_or_none():
        raise NotFoundError("Department not found in your company")

    res = await session.execute(
        select(Team).where(
            Team.team_name == payload.team_name,
            Team.company_id == company.id,
        )
    )
    if res.scalar_one_or_none():
        raise ConflictError("A team with this name already exists in your company")

    if payload.lead_id:
        await _ensure_user_in_company(session, payload.lead_id, company.id)

    team = Team(
        company_id=company.id,
        department_id=payload.department_id,
        team_name=payload.team_name.strip(),
        description=payload.description,
        lead_id=payload.lead_id,
    )
    session.add(team)
    await session.commit()
    await session.refresh(team)
    return {
        "id": team.id,
        "team_name": team.team_name,
        "department_id": team.department_id,
    }


# ── DESIGNATIONS ──────────────────────────────────────────
@router.get("/designations", response_model=list[DesignationRead])
async def list_designations(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = OrgRepository(session)
    rows = await repo.list_designations(company.id)
    return [DesignationRead.model_validate(d) for d in rows]


@router.post(
    "/designations",
    response_model=DesignationRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_designation(
    payload: DesignationCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)

    res = await session.execute(
        select(Designation).where(
            Designation.title == payload.title,
            Designation.company_id == company.id,
        )
    )
    if res.scalar_one_or_none():
        raise ConflictError(f"Designation '{payload.title}' already exists")

    d = Designation(
        company_id=company.id,
        title=payload.title.strip(),
        level=payload.level or "Mid Level",
    )
    session.add(d)
    await session.commit()
    await session.refresh(d)
    return DesignationRead.model_validate(d)


# ── BRANCHES ──────────────────────────────────────────────
@router.get("/branches", response_model=list[BranchRead])
async def list_branches(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = OrgRepository(session)
    rows = await repo.list_branches(company.id)
    return [BranchRead.model_validate(b) for b in rows]


@router.post(
    "/branches",
    response_model=BranchRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_branch(
    payload: BranchCreate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)

    res = await session.execute(
        select(Branch).where(
            Branch.name == payload.name,
            Branch.company_id == company.id,
        )
    )
    if res.scalar_one_or_none():
        raise ConflictError(f"Branch '{payload.name}' already exists")

    b = Branch(
        company_id=company.id,
        name=payload.name.strip(),
        address=payload.address,
    )
    session.add(b)
    await session.commit()
    await session.refresh(b)
    return BranchRead.model_validate(b)


# ── EMPLOYEE ORG ASSIGNMENT ───────────────────────────────
@router.put("/employees/{user_id}")
async def assign_employee_org(
    user_id: int,
    payload: EmployeeOrgUpdate,
    session: DbSession,
    user: CurrentUser,
    company: CurrentCompany,
):
    _require_manage(user)
    await _ensure_user_in_company(session, user_id, company.id)

    repo = OrgRepository(session)
    org = await repo.get_employee_org(user_id, company.id)
    if not org:
        org = EmployeeOrg(company_id=company.id, user_id=user_id)
        session.add(org)

    if payload.department_id:
        res = await session.execute(
            select(Department).where(
                Department.id == payload.department_id,
                Department.company_id == company.id,
            )
        )
        if not res.scalar_one_or_none():
            raise NotFoundError("Department not found in your company")

    if payload.team_id:
        res = await session.execute(
            select(Team).where(
                Team.id == payload.team_id,
                Team.company_id == company.id,
            )
        )
        if not res.scalar_one_or_none():
            raise NotFoundError("Team not found in your company")

    if payload.designation_id:
        res = await session.execute(
            select(Designation).where(
                Designation.id == payload.designation_id,
                Designation.company_id == company.id,
            )
        )
        if not res.scalar_one_or_none():
            raise NotFoundError("Designation not found in your company")

    if payload.branch_id:
        res = await session.execute(
            select(Branch).where(
                Branch.id == payload.branch_id,
                Branch.company_id == company.id,
            )
        )
        if not res.scalar_one_or_none():
            raise NotFoundError("Branch not found in your company")

    if payload.manager_id:
        await _ensure_user_in_company(session, payload.manager_id, company.id)
        if payload.manager_id == user_id:
            raise ConflictError("A user cannot be their own manager")

    payload_data = payload.model_dump(exclude_unset=True)
    for field in (
        "department_id",
        "team_id",
        "designation_id",
        "branch_id",
        "manager_id",
        "employment_type",
        "date_of_joining",
    ):
        if field in payload_data:
            setattr(org, field, payload_data[field])

    await session.commit()
    await session.refresh(org)
    return {"success": True, "id": org.id}


# ── ORG TREE ─────────────────────────────────────────────
@router.get("/tree", response_model=list[OrgNode])
async def get_org_tree(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = OrgRepository(session)
    rows = await repo.list_employee_org(company.id)

    nodes: dict[int, dict] = {}
    for o in rows:
        u = o.user
        if not u or getattr(u, "company_id", None) != company.id:
            continue
        nodes[u.id] = _org_row_to_node_dict(o)

    roots: list[dict] = []
    for uid, node in nodes.items():
        mgr = node.get("manager_id")
        if mgr and mgr in nodes and mgr != uid:
            nodes[mgr]["children"].append(node)
        else:
            roots.append(node)

    return roots


# ── FLAT LIST ────────────────────────────────────────────
@router.get("/employees", response_model=list[OrgNode])
async def list_org_employees(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    repo = OrgRepository(session)
    rows = await repo.list_employee_org(company.id)
    out: list[dict] = []
    for o in rows:
        u = o.user
        if not u or getattr(u, "company_id", None) != company.id:
            continue
        out.append(_org_row_to_node_dict(o))
    return out