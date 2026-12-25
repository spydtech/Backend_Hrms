# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.client import Client
# from app.models.project import Project
# from app.models.team import Team
# from app.models.user import User, UserRole
# from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate

# router = APIRouter(prefix="/projects", tags=["projects"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(user) -> bool:
#     return user.role in HR_ROLES


# async def _validate_relations(session, client_id, team_id, team_lead_id):
#     if client_id is not None:
#         if not await session.get(Client, client_id):
#             raise NotFoundError(f"Client {client_id} not found")
#     if team_id is not None:
#         if not await session.get(Team, team_id):
#             raise NotFoundError(f"Team {team_id} not found")
#     if team_lead_id is not None:
#         if not await session.get(User, team_lead_id):
#             raise NotFoundError(f"Team lead {team_lead_id} not found")


# @router.get("", response_model=list[ProjectRead])
# async def list_projects(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Project).order_by(Project.project_name))
#     return list(result.scalars().all())


# @router.get("/{project_id}", response_model=ProjectRead)
# async def get_project(project_id: int, session: DbSession, _: CurrentUser):
#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")
#     return project


# @router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
# async def create_project(
#     payload: ProjectCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create projects")

#     await _validate_relations(
#         session, payload.client_id, payload.team_id, payload.team_lead_id
#     )

#     existing = await session.execute(
#         select(Project).where(Project.project_name == payload.project_name)
#     )
#     if existing.scalar_one_or_none():
#         raise ConflictError("A project with this name already exists")

#     project = Project(
#         project_name=payload.project_name.strip(),
#         description=payload.description,
#         client_id=payload.client_id,
#         team_id=payload.team_id,
#         team_lead_id=payload.team_lead_id,
#         start_date=payload.start_date,
#         end_date=payload.end_date,
#         project_priority=payload.project_priority,
#         rate=payload.rate,
#         rate_type=payload.rate_type,
#         status=payload.status or "Active",
#         project_image=payload.project_image,
#     )
#     session.add(project)
#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.put("/{project_id}", response_model=ProjectRead)
# async def update_project(
#     project_id: int,
#     payload: ProjectUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update projects")

#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")

#     data = payload.model_dump(exclude_unset=True, by_alias=False)

#     await _validate_relations(
#         session,
#         data.get("client_id"),
#         data.get("team_id"),
#         data.get("team_lead_id"),
#     )

#     for field in (
#         "project_name", "description", "client_id", "team_id", "team_lead_id",
#         "start_date", "end_date", "project_priority", "rate", "rate_type",
#         "status", "project_image",
#     ):
#         if field in data:
#             setattr(project, field, data[field])

#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.delete("/{project_id}")
# async def delete_project(
#     project_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete projects")

#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")

#     await session.delete(project)
#     await session.commit()
#     return {"success": True, "message": "Project deleted"}


# import json

# from fastapi import APIRouter, status
# from sqlalchemy import select
# from app.models.notification import NotificationType
# from app.services.notification_service import notify_many
# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.client import Client
# from app.models.project import Project
# from app.models.project_activity import ProjectActivity
# from app.models.team import Team
# from app.models.user import User, UserRole
# from app.schemas.project import (
#     ProjectCreate,
#     ProjectProgressUpdate,
#     ProjectRead,
#     ProjectUpdate,
# )
# from app.schemas.project_activity import (
#     ProjectActivityCreate,
#     ProjectActivityRead,
# )

# router = APIRouter(prefix="/projects", tags=["projects"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(user) -> bool:
#     return user.role in HR_ROLES


# async def _validate_relations(session, client_id, team_id, team_lead_id):
#     if client_id is not None:
#         if not await session.get(Client, client_id):
#             raise NotFoundError(f"Client {client_id} not found")
#     if team_id is not None:
#         if not await session.get(Team, team_id):
#             raise NotFoundError(f"Team {team_id} not found")
#     if team_lead_id is not None:
#         if not await session.get(User, team_lead_id):
#             raise NotFoundError(f"Team lead {team_lead_id} not found")


# def _serialize_activity(activity: ProjectActivity) -> dict:
#     attachments = []
#     if activity.attachments_json:
#         try:
#             attachments = json.loads(activity.attachments_json) or []
#         except (ValueError, TypeError):
#             attachments = []

#     user_payload = None
#     if activity.user:
#         user_payload = {
#             "id": activity.user.id,
#             "name": activity.user.name,
#             "email": activity.user.email,
#             "profileImage": activity.user.profile_image,
#             "designation": activity.user.designation,
#         }

#     return {
#         "id": activity.id,
#         "projectId": activity.project_id,
#         "content": activity.content,
#         "activityType": activity.activity_type,
#         "attachments": attachments,
#         "user": user_payload,
#         "createdAt": activity.created_at,
#     }


# # ---------------------------------------------------------------------------
# # CRUD
# # ---------------------------------------------------------------------------
# @router.get("", response_model=list[ProjectRead])
# async def list_projects(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Project).order_by(Project.project_name))
#     return list(result.scalars().all())


# @router.get("/{project_id}", response_model=ProjectRead)
# async def get_project(project_id: int, session: DbSession, _: CurrentUser):
#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")
#     return project


# @router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
# async def create_project(
#     payload: ProjectCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create projects")

#     await _validate_relations(
#         session, payload.client_id, payload.team_id, payload.team_lead_id
#     )

#     existing = await session.execute(
#         select(Project).where(Project.project_name == payload.project_name)
#     )
#     if existing.scalar_one_or_none():
#         raise ConflictError("A project with this name already exists")

#     project = Project(
#         project_name=payload.project_name.strip(),
#         description=payload.description,
#         client_id=payload.client_id,
#         team_id=payload.team_id,
#         team_lead_id=payload.team_lead_id,
#         start_date=payload.start_date,
#         end_date=payload.end_date,
#         project_priority=payload.project_priority,
#         rate=payload.rate,
#         rate_type=payload.rate_type,
#         status=payload.status or "Active",
#         progress=max(0, min(100, int(payload.progress or 0))),
#         project_image=payload.project_image,
#     )
#     session.add(project)
#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.put("/{project_id}", response_model=ProjectRead)
# async def update_project(
#     project_id: int,
#     payload: ProjectUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update projects")

#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")

#     data = payload.model_dump(exclude_unset=True, by_alias=False)

#     await _validate_relations(
#         session,
#         data.get("client_id"),
#         data.get("team_id"),
#         data.get("team_lead_id"),
#     )

#     for field in (
#         "project_name",
#         "description",
#         "client_id",
#         "team_id",
#         "team_lead_id",
#         "start_date",
#         "end_date",
#         "project_priority",
#         "rate",
#         "rate_type",
#         "status",
#         "progress",
#         "project_image",
#     ):
#         if field in data:
#             value = data[field]
#             if field == "progress" and value is not None:
#                 value = max(0, min(100, int(value)))
#             setattr(project, field, value)

#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.patch("/{project_id}/progress", response_model=ProjectRead)
# async def update_project_progress(
#     project_id: int,
#     payload: ProjectProgressUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     """Update only the progress field. Any authenticated user can do this."""
#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")

#     project.progress = max(0, min(100, int(payload.progress)))
#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.delete("/{project_id}")
# async def delete_project(
#     project_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete projects")

#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")

#     await session.delete(project)
#     await session.commit()
#     return {"success": True, "message": "Project deleted"}


# # ---------------------------------------------------------------------------
# # Activities
# # ---------------------------------------------------------------------------
# @router.get(
#     "/{project_id}/activities", response_model=list[ProjectActivityRead]
# )
# async def list_project_activities(
#     project_id: int,
#     session: DbSession,
#     _: CurrentUser,
# ):
#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")

#     result = await session.execute(
#         select(ProjectActivity)
#         .where(ProjectActivity.project_id == project_id)
#         .order_by(ProjectActivity.created_at.desc())
#     )
#     return [_serialize_activity(a) for a in result.scalars().all()]


# @router.post(
#     "/{project_id}/activities",
#     response_model=ProjectActivityRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def create_project_activity(
#     project_id: int,
#     payload: ProjectActivityCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")

#     content = (payload.content or "").strip()
#     if not content:
#         raise ConflictError("Activity content is required")

#     # activity = ProjectActivity(
#     #     project_id=project_id,
#     #     user_id=current_user.id,
#     #     content=content,
#     #     activity_type=payload.activityType or "message",
#     #     attachments_json=(
#     #         json.dumps(payload.attachments) if payload.attachments else None
#     #     ),
#     # )
#     # session.add(activity)

#     # # Optionally update progress in the same call
#     # if getattr(payload, "progress", None) is not None:
#     #     project.progress = max(0, min(100, int(payload.progress)))

#     # await session.commit()
#     # await session.refresh(activity)
#     # return _serialize_activity(activity)
#     activity = ProjectActivity(
#         project_id=project_id,
#         user_id=current_user.id,
#         content=content,
#         activity_type=payload.activityType or "message",
#         attachments_json=(
#             json.dumps(payload.attachments) if payload.attachments else None
#         ),
#     )
#     session.add(activity)

#     if getattr(payload, "progress", None) is not None:
#         project.progress = max(0, min(100, int(payload.progress)))

#     await session.flush()

#     notify_ids: set[int] = set()
#     if project.team_lead_id:
#         notify_ids.add(project.team_lead_id)
#     if project.team and project.team.members:
#         for m in project.team.members:
#             notify_ids.add(m.id)
#     notify_ids.discard(current_user.id)

#     if notify_ids:
#         await notify_many(
#             session,
#             user_ids=list(notify_ids),
#             type_=NotificationType.project_update,
#             title=f"New update on {project.project_name}",
#             body=content[:150],
#             link=f"/projects/{project_id}",
#             related_id=activity.id,
#             actor_id=current_user.id,
#         )

#     await session.commit()
#     await session.refresh(activity)
#     return _serialize_activity(activity)

# @router.get("/{project_id}/members")
# async def list_project_members(
#     project_id: int,
#     session: DbSession,
#     _: CurrentUser,
# ):
#     project = await session.get(Project, project_id)
#     if not project:
#         raise NotFoundError("Project not found")

#     members = []
#     if project.team and project.team.members:
#         for u in project.team.members:
#             members.append(
#                 {
#                     "id": u.id,
#                     "name": u.name,
#                     "email": u.email,
#                     "role": u.role,
#                     "designation": u.designation,
#                     "profileImage": u.profile_image,
#                 }
#             )

#     lead = project.team_lead
#     lead_payload = (
#         {
#             "id": lead.id,
#             "name": lead.name,
#             "email": lead.email,
#             "designation": lead.designation,
#             "profileImage": lead.profile_image,
#         }
#         if lead
#         else None
#     )

#     return {"members": members, "lead": lead_payload}




# import json

# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.models.notification import NotificationType
# from app.services.notification_service import notify_many
# from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅ Import
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.client import Client
# from app.models.project import Project
# from app.models.project_activity import ProjectActivity
# from app.models.team import Team
# from app.models.user import User, UserRole
# from app.schemas.project import (
#     ProjectCreate,
#     ProjectProgressUpdate,
#     ProjectRead,
#     ProjectUpdate,
# )
# from app.schemas.project_activity import (
#     ProjectActivityCreate,
#     ProjectActivityRead,
# )

# router = APIRouter(prefix="/projects", tags=["projects"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(user) -> bool:
#     return user.role in HR_ROLES


# async def _validate_relations(
#     session,
#     client_id: int | None,
#     team_id: int | None,
#     team_lead_id: int | None,
#     company_id: int,
# ):
#     """✅ Ensure all FK targets belong to the same company."""
#     if client_id is not None:
#         result = await session.execute(
#             select(Client).where(
#                 Client.id == client_id,
#                 Client.company_id == company_id,
#             )
#         )
#         if not result.scalar_one_or_none():
#             raise NotFoundError(f"Client {client_id} not found in your company")

#     if team_id is not None:
#         result = await session.execute(
#             select(Team).where(
#                 Team.id == team_id,
#                 Team.company_id == company_id,
#             )
#         )
#         if not result.scalar_one_or_none():
#             raise NotFoundError(f"Team {team_id} not found in your company")

#     if team_lead_id is not None:
#         result = await session.execute(
#             select(User).where(
#                 User.id == team_lead_id,
#                 User.company_id == company_id,
#             )
#         )
#         if not result.scalar_one_or_none():
#             raise NotFoundError(f"Team lead {team_lead_id} not found in your company")


# def _serialize_activity(activity: ProjectActivity) -> dict:
#     attachments = []
#     if activity.attachments_json:
#         try:
#             attachments = json.loads(activity.attachments_json) or []
#         except (ValueError, TypeError):
#             attachments = []

#     user_payload = None
#     if activity.user:
#         user_payload = {
#             "id": activity.user.id,
#             "name": activity.user.name,
#             "email": activity.user.email,
#             "profileImage": activity.user.profile_image,
#             "designation": activity.user.designation,
#         }

#     return {
#         "id": activity.id,
#         "projectId": activity.project_id,
#         "content": activity.content,
#         "activityType": activity.activity_type,
#         "attachments": attachments,
#         "user": user_payload,
#         "createdAt": activity.created_at,
#     }


# # ────────────────────────────── CRUD ──────────────────────────────
# @router.get("", response_model=list[ProjectRead])
# async def list_projects(
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     result = await session.execute(
#         select(Project)
#         .where(Project.company_id == company.id)  # ✅
#         .order_by(Project.project_name)
#     )
#     return list(result.scalars().all())


# @router.get("/{project_id}", response_model=ProjectRead)
# async def get_project(
#     project_id: int,
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,  # ✅
#         )
#     )
#     project = result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")
#     return project


# @router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
# async def create_project(
#     payload: ProjectCreate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create projects")

#     await _validate_relations(
#         session, payload.client_id, payload.team_id, payload.team_lead_id, company.id
#     )

#     existing = await session.execute(
#         select(Project).where(
#             Project.project_name == payload.project_name,
#             Project.company_id == company.id,  # ✅
#         )
#     )
#     if existing.scalar_one_or_none():
#         raise ConflictError("A project with this name already exists in your company")

#     project = Project(
#         project_name=payload.project_name.strip(),
#         description=payload.description,
#         client_id=payload.client_id,
#         team_id=payload.team_id,
#         team_lead_id=payload.team_lead_id,
#         start_date=payload.start_date,
#         end_date=payload.end_date,
#         project_priority=payload.project_priority,
#         rate=payload.rate,
#         rate_type=payload.rate_type,
#         status=payload.status or "Active",
#         progress=max(0, min(100, int(payload.progress or 0))),
#         project_image=payload.project_image,
#         company_id=company.id,  # ✅
#     )
#     session.add(project)
#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.put("/{project_id}", response_model=ProjectRead)
# async def update_project(
#     project_id: int,
#     payload: ProjectUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update projects")

#     result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,  # ✅
#         )
#     )
#     project = result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     data = payload.model_dump(exclude_unset=True, by_alias=False)

#     await _validate_relations(
#         session,
#         data.get("client_id"),
#         data.get("team_id"),
#         data.get("team_lead_id"),
#         company.id,
#     )

#     for field in (
#         "project_name", "description", "client_id", "team_id", "team_lead_id",
#         "start_date", "end_date", "project_priority", "rate", "rate_type",
#         "status", "progress", "project_image",
#     ):
#         if field in data:
#             value = data[field]
#             if field == "progress" and value is not None:
#                 value = max(0, min(100, int(value)))
#             setattr(project, field, value)

#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.patch("/{project_id}/progress", response_model=ProjectRead)
# async def update_project_progress(
#     project_id: int,
#     payload: ProjectProgressUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,  # ✅
#         )
#     )
#     project = result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     project.progress = max(0, min(100, int(payload.progress)))
#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.delete("/{project_id}")
# async def delete_project(
#     project_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete projects")

#     result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,  # ✅
#         )
#     )
#     project = result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     await session.delete(project)
#     await session.commit()
#     return {"success": True, "message": "Project deleted"}


# # ─────────────────────────── Activities ───────────────────────────
# @router.get(
#     "/{project_id}/activities", response_model=list[ProjectActivityRead]
# )
# async def list_project_activities(
#     project_id: int,
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     # ✅ Verify project belongs to company
#     proj_result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     if not proj_result.scalar_one_or_none():
#         raise NotFoundError("Project not found in your company")

#     result = await session.execute(
#         select(ProjectActivity)
#         .where(
#             ProjectActivity.project_id == project_id,
#             ProjectActivity.company_id == company.id,  # ✅
#         )
#         .order_by(ProjectActivity.created_at.desc())
#     )
#     return [_serialize_activity(a) for a in result.scalars().all()]


# @router.post(
#     "/{project_id}/activities",
#     response_model=ProjectActivityRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def create_project_activity(
#     project_id: int,
#     payload: ProjectActivityCreate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     proj_result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     project = proj_result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     content = (payload.content or "").strip()
#     if not content:
#         raise ConflictError("Activity content is required")

#     activity = ProjectActivity(
#         project_id=project_id,
#         user_id=current_user.id,
#         content=content,
#         activity_type=payload.activityType or "message",
#         attachments_json=(
#             json.dumps(payload.attachments) if payload.attachments else None
#         ),
#         company_id=company.id,  # ✅
#     )
#     session.add(activity)

#     if getattr(payload, "progress", None) is not None:
#         project.progress = max(0, min(100, int(payload.progress)))

#     await session.flush()

#     notify_ids: set[int] = set()
#     if project.team_lead_id:
#         notify_ids.add(project.team_lead_id)
#     if project.team and project.team.members:
#         for m in project.team.members:
#             notify_ids.add(m.id)
#     notify_ids.discard(current_user.id)

#     if notify_ids:
#         await notify_many(
#             session,
#             user_ids=list(notify_ids),
#             type_=NotificationType.project_update,
#             title=f"New update on {project.project_name}",
#             body=content[:150],
#             link=f"/projects/{project_id}",
#             related_id=activity.id,
#             actor_id=current_user.id,
#         )

#     await session.commit()
#     await session.refresh(activity)
#     return _serialize_activity(activity)


# @router.get("/{project_id}/members")
# async def list_project_members(
#     project_id: int,
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     proj_result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     project = proj_result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     members = []
#     if project.team and project.team.members:
#         for u in project.team.members:
#             # ✅ Skip cross-tenant users defensively
#             if u.company_id != company.id:
#                 continue
#             members.append({
#                 "id": u.id,
#                 "name": u.name,
#                 "email": u.email,
#                 "role": u.role,
#                 "designation": u.designation,
#                 "profileImage": u.profile_image,
#             })

#     lead = project.team_lead
#     lead_payload = None
#     if lead and lead.company_id == company.id:  # ✅
#         lead_payload = {
#             "id": lead.id,
#             "name": lead.name,
#             "email": lead.email,
#             "designation": lead.designation,
#             "profileImage": lead.profile_image,
#         }

#     return {"members": members, "lead": lead_payload}




# # app/api/v1/endpoints/projects.py
# import json

# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.models.notification import NotificationType
# from app.services.notification_service import notify_many
# from app.services.project_activity_service import log_project_activity
# from app.api.deps import CurrentUser, DbSession, CurrentCompany
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.client import Client
# from app.models.project import Project
# from app.models.project_activity import ProjectActivity
# from app.models.team import Team
# from app.models.user import User, UserRole
# from app.schemas.project import (
#     ProjectCreate,
#     ProjectProgressUpdate,
#     ProjectRead,
#     ProjectUpdate,
# )
# from app.schemas.project_activity import (
#     ProjectActivityCreate,
#     ProjectActivityRead,
# )

# router = APIRouter(prefix="/projects", tags=["projects"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(user) -> bool:
#     return user.role in HR_ROLES


# async def _validate_relations(
#     session,
#     client_id: int | None,
#     team_id: int | None,
#     team_lead_id: int | None,
#     company_id: int,
# ):
#     """Ensure all FK targets belong to the same company."""
#     if client_id is not None:
#         result = await session.execute(
#             select(Client).where(
#                 Client.id == client_id,
#                 Client.company_id == company_id,
#             )
#         )
#         if not result.scalar_one_or_none():
#             raise NotFoundError(f"Client {client_id} not found in your company")

#     if team_id is not None:
#         result = await session.execute(
#             select(Team).where(
#                 Team.id == team_id,
#                 Team.company_id == company_id,
#             )
#         )
#         if not result.scalar_one_or_none():
#             raise NotFoundError(f"Team {team_id} not found in your company")

#     if team_lead_id is not None:
#         result = await session.execute(
#             select(User).where(
#                 User.id == team_lead_id,
#                 User.company_id == company_id,
#             )
#         )
#         if not result.scalar_one_or_none():
#             raise NotFoundError(f"Team lead {team_lead_id} not found in your company")


# def _serialize_activity(activity: ProjectActivity) -> dict:
#     attachments = []
#     if activity.attachments_json:
#         try:
#             attachments = json.loads(activity.attachments_json) or []
#         except (ValueError, TypeError):
#             attachments = []

#     user_payload = None
#     if activity.user:
#         user_payload = {
#             "id": activity.user.id,
#             "name": activity.user.name,
#             "email": activity.user.email,
#             "profileImage": activity.user.profile_image,
#             "designation": activity.user.designation,
#         }

#     return {
#         "id": activity.id,
#         "projectId": activity.project_id,
#         "content": activity.content,
#         "activityType": activity.activity_type,
#         "attachments": attachments,
#         "user": user_payload,
#         "createdAt": activity.created_at,
#     }


# # ────────────────────────────── CRUD ──────────────────────────────
# @router.get("", response_model=list[ProjectRead])
# async def list_projects(
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,
# ):
#     result = await session.execute(
#         select(Project)
#         .where(Project.company_id == company.id)
#         .order_by(Project.project_name)
#     )
#     return list(result.scalars().all())


# @router.get("/{project_id}", response_model=ProjectRead)
# async def get_project(
#     project_id: int,
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,
# ):
#     result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     project = result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")
#     return project


# @router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
# async def create_project(
#     payload: ProjectCreate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create projects")

#     await _validate_relations(
#         session, payload.client_id, payload.team_id, payload.team_lead_id, company.id
#     )

#     existing = await session.execute(
#         select(Project).where(
#             Project.project_name == payload.project_name,
#             Project.company_id == company.id,
#         )
#     )
#     if existing.scalar_one_or_none():
#         raise ConflictError("A project with this name already exists in your company")

#     project = Project(
#         project_name=payload.project_name.strip(),
#         description=payload.description,
#         client_id=payload.client_id,
#         team_id=payload.team_id,
#         team_lead_id=payload.team_lead_id,
#         start_date=payload.start_date,
#         end_date=payload.end_date,
#         project_priority=payload.project_priority,
#         rate=payload.rate,
#         rate_type=payload.rate_type,
#         status=payload.status or "Active",
#         progress=max(0, min(100, int(payload.progress or 0))),
#         project_image=payload.project_image,
#         company_id=company.id,
#     )
#     session.add(project)
#     await session.commit()
#     await session.refresh(project)

#     # ✅ AUTO-LOG: project created
#     await log_project_activity(
#         session,
#         company_id=company.id,
#         project_id=project.id,
#         user_id=current_user.id,
#         content=f"Project '{project.project_name}' was created",
#         activity_type="system",
#         meta={
#             "event": "project_created",
#             "priority": project.project_priority,
#             "status": project.status,
#         },
#     )
#     await session.commit()
#     await session.refresh(project)
#     return project


# @router.put("/{project_id}", response_model=ProjectRead)
# async def update_project(
#     project_id: int,
#     payload: ProjectUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update projects")

#     result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     project = result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     data = payload.model_dump(exclude_unset=True, by_alias=False)

#     await _validate_relations(
#         session,
#         data.get("client_id"),
#         data.get("team_id"),
#         data.get("team_lead_id"),
#         company.id,
#     )

#     # Track changes BEFORE applying
#     changed: list[tuple[str, object, object]] = []
#     for field in (
#         "project_name", "description", "client_id", "team_id", "team_lead_id",
#         "start_date", "end_date", "project_priority", "rate", "rate_type",
#         "status", "progress", "project_image",
#     ):
#         if field in data:
#             value = data[field]
#             if field == "progress" and value is not None:
#                 value = max(0, min(100, int(value)))
#             old = getattr(project, field)
#             if old != value:
#                 changed.append((field, old, value))
#                 setattr(project, field, value)

#     await session.commit()
#     await session.refresh(project)

#     # ✅ AUTO-LOG each meaningful change
#     for field, old, new in changed:
#         activity_type = "system"
#         if field == "progress":
#             activity_type = "progress"
#             content = f"Progress updated from {old or 0}% to {new}%"
#         elif field == "status":
#             activity_type = "status"
#             content = f"Status changed from '{old}' to '{new}'"
#         elif field == "team_lead_id":
#             activity_type = "assign"
#             content = "Project team lead was reassigned"
#         elif field == "team_id":
#             activity_type = "assign"
#             content = "Project team was changed"
#         elif field == "client_id":
#             content = "Project client was changed"
#         elif field == "project_name":
#             content = f"Project renamed from '{old}' to '{new}'"
#         elif field == "project_priority":
#             content = f"Priority changed from '{old}' to '{new}'"
#         elif field == "end_date":
#             content = "Project deadline was updated"
#         elif field == "start_date":
#             content = "Project start date was updated"
#         else:
#             content = f"{field.replace('_', ' ').title()} was updated"

#         await log_project_activity(
#             session,
#             company_id=company.id,
#             project_id=project.id,
#             user_id=current_user.id,
#             content=content,
#             activity_type=activity_type,
#             meta={"event": "field_changed", "field": field},
#         )

#     if changed:
#         await session.commit()

#     return project


# @router.patch("/{project_id}/progress", response_model=ProjectRead)
# async def update_project_progress(
#     project_id: int,
#     payload: ProjectProgressUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     project = result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     old_progress = project.progress
#     project.progress = max(0, min(100, int(payload.progress)))
#     await session.commit()
#     await session.refresh(project)

#     if old_progress != project.progress:
#         await log_project_activity(
#             session,
#             company_id=company.id,
#             project_id=project.id,
#             user_id=current_user.id,
#             content=f"Progress updated from {old_progress}% to {project.progress}%",
#             activity_type="progress",
#             meta={"event": "progress_updated", "old": old_progress, "new": project.progress},
#         )
#         await session.commit()

#     return project


# @router.delete("/{project_id}")
# async def delete_project(
#     project_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete projects")

#     result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     project = result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     project_name = project.project_name

#     # ✅ Notify HR before delete (activities cascade with project)
#     try:
#         hr_rows = await session.execute(
#             select(User.id).where(
#                 User.company_id == company.id,
#                 User.role.in_([
#                     UserRole.hr, UserRole.hr_admin,
#                     UserRole.admin, UserRole.company_admin,
#                 ]),
#             )
#         )
#         hr_ids = [r[0] for r in hr_rows.all()]
#         if hr_ids:
#             await notify_many(
#                 session,
#                 user_ids=hr_ids,
#                 type_=NotificationType.system,
#                 title=f"Project deleted: {project_name}",
#                 body=f"Project '{project_name}' was deleted by {current_user.name}.",
#                 actor_id=current_user.id,
#             )
#     except Exception:
#         pass

#     await session.delete(project)
#     await session.commit()
#     return {"success": True, "message": f"Project '{project_name}' deleted"}


# # ─────────────────────────── Activities ───────────────────────────
# @router.get(
#     "/{project_id}/activities", response_model=list[ProjectActivityRead]
# )
# async def list_project_activities(
#     project_id: int,
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,
# ):
#     proj_result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     if not proj_result.scalar_one_or_none():
#         raise NotFoundError("Project not found in your company")

#     result = await session.execute(
#         select(ProjectActivity)
#         .where(
#             ProjectActivity.project_id == project_id,
#             ProjectActivity.company_id == company.id,
#         )
#         .order_by(ProjectActivity.created_at.desc())
#     )
#     return [_serialize_activity(a) for a in result.scalars().all()]


# # @router.post(
# #     "/{project_id}/activities",
# #     response_model=ProjectActivityRead,
# #     status_code=status.HTTP_201_CREATED,
# # )
# # async def create_project_activity(
# #     project_id: int,
# #     payload: ProjectActivityCreate,
# #     session: DbSession,
# #     current_user: CurrentUser,
# #     company: CurrentCompany,
# # ):
# #     proj_result = await session.execute(
# #         select(Project).where(
# #             Project.id == project_id,
# #             Project.company_id == company.id,
# #         )
# #     )
# #     project = proj_result.scalar_one_or_none()
# #     if not project:
# #         raise NotFoundError("Project not found in your company")

# #     content = (payload.content or "").strip()
# #     if not content:
# #         raise ConflictError("Activity content is required")

# #     # ✅ Only HR can post system-typed entries
# #     type_ = (payload.activityType or "message").strip().lower()
# #     if type_ == "system" and not _is_hr(current_user):
# #         type_ = "message"

# #     activity = ProjectActivity(
# #         project_id=project_id,
# #         user_id=current_user.id,
# #         content=content,
# #         activity_type=type_,
# #         attachments_json=(
# #             json.dumps(payload.attachments) if payload.attachments else None
# #         ),
# #         company_id=company.id,
# #     )
# #     session.add(activity)

# #     if getattr(payload, "progress", None) is not None:
# #         project.progress = max(0, min(100, int(payload.progress)))

# #     await session.flush()

# #     notify_ids: set[int] = set()
# #     if project.team_lead_id:
# #         notify_ids.add(project.team_lead_id)
# #     if project.team and project.team.members:
# #         for m in project.team.members:
# #             notify_ids.add(m.id)
# #     notify_ids.discard(current_user.id)

# #     if notify_ids:
# #         await notify_many(
# #             session,
# #             user_ids=list(notify_ids),
# #             type_=NotificationType.project_update,
# #             title=f"New update on {project.project_name}",
# #             body=content[:150],
# #             link=f"/projects/{project_id}",
# #             related_id=activity.id,
# #             actor_id=current_user.id,
# #         )

# #     await session.commit()
# #     await session.refresh(activity)
# #     return _serialize_activity(activity)

# @router.post(
#     "/{project_id}/activities",
#     response_model=ProjectActivityRead,
#     status_code=status.HTTP_201_CREATED,
# )
# async def create_project_activity(
#     project_id: int,
#     request: Request,  # ✅ Use Request to inspect Content-Type
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,
# ):
#     proj_result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     project = proj_result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     content_type = request.headers.get("content-type", "")
#     content = ""
#     type_ = "message"
#     progress = None
#     attachments_list = []

#     # ✅ Handle Multipart/FormData (when files are uploaded)
#     if "multipart/form-data" in content_type:
#         form = await request.form()
#         content = (form.get("content") or "").strip()
#         type_ = (form.get("activityType") or "message").strip().lower()
        
#         prog_val = form.get("progress")
#         if prog_val is not None and prog_val != "":
#             progress = int(prog_val)
            
#         # Handle file uploads
#         images = form.getlist("images")
#         files = form.getlist("files")
        
#         os.makedirs("uploads/project_activities", exist_ok=True)
        
#         for img in images:
#             if hasattr(img, "filename") and img.filename:
#                 safe_name = f"{int(__import__('time').time())}_{img.filename}"
#                 file_path = f"uploads/project_activities/{safe_name}"
#                 with open(file_path, "wb") as buffer:
#                     shutil.copyfileobj(img.file, buffer)
#                 attachments_list.append({
#                     "name": img.filename,
#                     "url": f"/{file_path}",
#                     "kind": "image"
#                 })
                
#         for f in files:
#             if hasattr(f, "filename") and f.filename:
#                 safe_name = f"{int(__import__('time').time())}_{f.filename}"
#                 file_path = f"uploads/project_activities/{safe_name}"
#                 with open(file_path, "wb") as buffer:
#                     shutil.copyfileobj(f.file, buffer)
#                 attachments_list.append({
#                     "name": f.filename,
#                     "url": f"/{file_path}",
#                     "kind": "file"
#                 })

#     # ✅ Handle standard JSON
#     else:
#         try:
#             body = await request.json()
#         except Exception:
#             body = {}
#         content = (body.get("content") or "").strip()
#         type_ = (body.get("activityType") or "message").strip().lower()
#         progress = body.get("progress")
#         attachments_list = body.get("attachments", [])

#     if not content:
#         raise ConflictError("Activity content is required")

#     # Only HR can post system-typed entries
#     if type_ == "system" and not _is_hr(current_user):
#         type_ = "message"

#     activity = ProjectActivity(
#         project_id=project_id,
#         user_id=current_user.id,
#         content=content,
#         activity_type=type_,
#         attachments_json=json.dumps(attachments_list) if attachments_list else None,
#         company_id=company.id,
#     )
#     session.add(activity)

#     if progress is not None:
#         project.progress = max(0, min(100, int(progress)))

#     await session.flush()

#     notify_ids: set[int] = set()
#     if project.team_lead_id:
#         notify_ids.add(project.team_lead_id)
#     if project.team and project.team.members:
#         for m in project.team.members:
#             notify_ids.add(m.id)
#     notify_ids.discard(current_user.id)

#     if notify_ids:
#         await notify_many(
#             session,
#             user_ids=list(notify_ids),
#             type_=NotificationType.project_update,
#             title=f"New update on {project.project_name}",
#             body=content[:150],
#             link=f"/projects/{project_id}",
#             related_id=activity.id,
#             actor_id=current_user.id,
#         )

#     await session.commit()
#     await session.refresh(activity)
#     return _serialize_activity(activity)

# @router.get("/{project_id}/members")
# async def list_project_members(
#     project_id: int,
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,
# ):
#     proj_result = await session.execute(
#         select(Project).where(
#             Project.id == project_id,
#             Project.company_id == company.id,
#         )
#     )
#     project = proj_result.scalar_one_or_none()
#     if not project:
#         raise NotFoundError("Project not found in your company")

#     members = []
#     if project.team and project.team.members:
#         for u in project.team.members:
#             if u.company_id != company.id:
#                 continue
#             members.append({
#                 "id": u.id,
#                 "name": u.name,
#                 "email": u.email,
#                 "role": u.role,
#                 "designation": u.designation,
#                 "profileImage": u.profile_image,
#             })

#     lead = project.team_lead
#     lead_payload = None
#     if lead and lead.company_id == company.id:
#         lead_payload = {
#             "id": lead.id,
#             "name": lead.name,
#             "email": lead.email,
#             "designation": lead.designation,
#             "profileImage": lead.profile_image,
#         }

#     return {"members": members, "lead": lead_payload}



# app/api/v1/endpoints/projects.py
import json
import os
import shutil
import time
import uuid

from fastapi import APIRouter, status, Request
from sqlalchemy import select

from app.models.notification import NotificationType
from app.services.notification_service import notify_many
from app.services.project_activity_service import log_project_activity
from app.api.deps import CurrentUser, DbSession, CurrentCompany
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.client import Client
from app.models.project import Project
from app.models.project_activity import ProjectActivity
from app.models.team import Team
from app.models.user import User, UserRole
from app.schemas.project import (
    ProjectCreate,
    ProjectProgressUpdate,
    ProjectRead,
    ProjectUpdate,
)
from app.schemas.project_activity import (
    ProjectActivityCreate,
    ProjectActivityRead,
)

router = APIRouter(prefix="/projects", tags=["projects"])

HR_ROLES = (UserRole.super_admin, UserRole.company_admin, UserRole.hr_admin, UserRole.hr, UserRole.admin, UserRole.manager)


def _is_hr(user) -> bool:
    return user.role in HR_ROLES


def _can_edit_project(user, project) -> bool:
    return _is_hr(user) or (project.team_lead_id is not None and project.team_lead_id == user.id)


async def _validate_relations(
    session,
    client_id: int | None,
    team_id: int | None,
    team_lead_id: int | None,
    company_id: int,
):
    """Ensure all FK targets belong to the same company."""
    if client_id is not None:
        result = await session.execute(
            select(Client).where(
                Client.id == client_id,
                Client.company_id == company_id,
            )
        )
        if not result.scalar_one_or_none():
            raise NotFoundError(f"Client {client_id} not found in your company")

    if team_id is not None:
        result = await session.execute(
            select(Team).where(
                Team.id == team_id,
                Team.company_id == company_id,
            )
        )
        if not result.scalar_one_or_none():
            raise NotFoundError(f"Team {team_id} not found in your company")

    if team_lead_id is not None:
        result = await session.execute(
            select(User).where(
                User.id == team_lead_id,
                User.company_id == company_id,
            )
        )
        if not result.scalar_one_or_none():
            raise NotFoundError(f"Team lead {team_lead_id} not found in your company")


def _serialize_activity(activity: ProjectActivity) -> dict:
    attachments = []
    if activity.attachments_json:
        try:
            attachments = json.loads(activity.attachments_json) or []
        except (ValueError, TypeError):
            attachments = []

    user_payload = None
    if activity.user:
        user_payload = {
            "id": activity.user.id,
            "name": activity.user.name,
            "email": activity.user.email,
            "profileImage": activity.user.profile_image,
            "designation": activity.user.designation,
        }

    return {
        "id": activity.id,
        "projectId": activity.project_id,
        "content": activity.content,
        "activityType": activity.activity_type,
        "attachments": attachments,
        "user": user_payload,
        "createdAt": activity.created_at,
    }


# ────────────────────────────── CRUD ──────────────────────────────
@router.get("", response_model=list[ProjectRead])
async def list_projects(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    result = await session.execute(
        select(Project)
        .where(Project.company_id == company.id)
        .order_by(Project.project_name)
    )
    return list(result.scalars().all())


@router.get("/{project_id}", response_model=ProjectRead)
async def get_project(
    project_id: int,
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    result = await session.execute(
        select(Project).where(
            Project.id == project_id,
            Project.company_id == company.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise NotFoundError("Project not found in your company")
    return project


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can create projects")

    await _validate_relations(
        session, payload.client_id, payload.team_id, payload.team_lead_id, company.id
    )

    existing = await session.execute(
        select(Project).where(
            Project.project_name == payload.project_name,
            Project.company_id == company.id,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictError("A project with this name already exists in your company")

    project = Project(
        project_name=payload.project_name.strip(),
        description=payload.description,
        client_id=payload.client_id,
        team_id=payload.team_id,
        team_lead_id=payload.team_lead_id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        project_priority=payload.project_priority,
        rate=payload.rate,
        rate_type=payload.rate_type,
        status=payload.status or "Active",
        progress=max(0, min(100, int(payload.progress or 0))),
        project_image=payload.project_image,
        company_id=company.id,
    )
    session.add(project)
    await session.commit()
    await session.refresh(project)

    # ✅ AUTO-LOG: project created
    await log_project_activity(
        session,
        company_id=company.id,
        project_id=project.id,
        user_id=current_user.id,
        content=f"Project '{project.project_name}' was created",
        activity_type="system",
        meta={
            "event": "project_created",
            "priority": project.project_priority,
            "status": project.status,
        },
    )
    await session.commit()
    await session.refresh(project)
    return project


@router.put("/{project_id}", response_model=ProjectRead)
async def update_project(
    project_id: int,
    payload: ProjectUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    result = await session.execute(
        select(Project).where(
            Project.id == project_id,
            Project.company_id == company.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise NotFoundError("Project not found in your company")
    if not _can_edit_project(current_user, project):
        raise ForbiddenError("Only HR, managers or the assigned team lead can update projects")

    data = payload.model_dump(exclude_unset=True, by_alias=False)
    if not _is_hr(current_user) and set(data) - {"progress", "status", "description"}:
        raise ForbiddenError("Team leads can update project progress, status and description only")

    await _validate_relations(
        session,
        data.get("client_id"),
        data.get("team_id"),
        data.get("team_lead_id"),
        company.id,
    )

    # Track changes BEFORE applying
    changed: list[tuple[str, object, object]] = []
    for field in (
        "project_name", "description", "client_id", "team_id", "team_lead_id",
        "start_date", "end_date", "project_priority", "rate", "rate_type",
        "status", "progress", "project_image",
    ):
        if field in data:
            value = data[field]
            if field == "progress" and value is not None:
                value = max(0, min(100, int(value)))
            old = getattr(project, field)
            if old != value:
                changed.append((field, old, value))
                setattr(project, field, value)

    await session.commit()
    await session.refresh(project)

    # ✅ AUTO-LOG each meaningful change
    for field, old, new in changed:
        activity_type = "system"
        if field == "progress":
            activity_type = "progress"
            content = f"Progress updated from {old or 0}% to {new}%"
        elif field == "status":
            activity_type = "status"
            content = f"Status changed from '{old}' to '{new}'"
        elif field == "team_lead_id":
            activity_type = "assign"
            content = "Project team lead was reassigned"
        elif field == "team_id":
            activity_type = "assign"
            content = "Project team was changed"
        elif field == "client_id":
            content = "Project client was changed"
        elif field == "project_name":
            content = f"Project renamed from '{old}' to '{new}'"
        elif field == "project_priority":
            content = f"Priority changed from '{old}' to '{new}'"
        elif field == "end_date":
            content = "Project deadline was updated"
        elif field == "start_date":
            content = "Project start date was updated"
        else:
            content = f"{field.replace('_', ' ').title()} was updated"

        await log_project_activity(
            session,
            company_id=company.id,
            project_id=project.id,
            user_id=current_user.id,
            content=content,
            activity_type=activity_type,
            meta={"event": "field_changed", "field": field},
        )

    if changed:
        await session.commit()

    return project


@router.patch("/{project_id}/progress", response_model=ProjectRead)
async def update_project_progress(
    project_id: int,
    payload: ProjectProgressUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    result = await session.execute(
        select(Project).where(
            Project.id == project_id,
            Project.company_id == company.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise NotFoundError("Project not found in your company")

    if not _can_edit_project(current_user, project):
        raise ForbiddenError("Only HR, managers or the assigned team lead can update project progress")
    old_progress = project.progress
    project.progress = max(0, min(100, int(payload.progress)))
    await session.commit()
    await session.refresh(project)

    if old_progress != project.progress:
        await log_project_activity(
            session,
            company_id=company.id,
            project_id=project.id,
            user_id=current_user.id,
            content=f"Progress updated from {old_progress}% to {project.progress}%",
            activity_type="progress",
            meta={"event": "progress_updated", "old": old_progress, "new": project.progress},
        )
        await session.commit()

    return project


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can delete projects")

    result = await session.execute(
        select(Project).where(
            Project.id == project_id,
            Project.company_id == company.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise NotFoundError("Project not found in your company")

    project_name = project.project_name

    # ✅ Notify HR before delete (activities cascade with project)
    try:
        hr_rows = await session.execute(
            select(User.id).where(
                User.company_id == company.id,
                User.role.in_([
                    UserRole.hr, UserRole.hr_admin,
                    UserRole.admin, UserRole.company_admin,
                ]),
            )
        )
        hr_ids = [r[0] for r in hr_rows.all()]
        if hr_ids:
            await notify_many(
                session,
                user_ids=hr_ids,
                type_=NotificationType.system,
                title=f"Project deleted: {project_name}",
                body=f"Project '{project_name}' was deleted by {current_user.name}.",
                actor_id=current_user.id,
            )
    except Exception:
        pass

    await session.delete(project)
    await session.commit()
    return {"success": True, "message": f"Project '{project_name}' deleted"}


# ─────────────────────────── Activities ───────────────────────────
@router.get(
    "/{project_id}/activities", response_model=list[ProjectActivityRead]
)
async def list_project_activities(
    project_id: int,
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    proj_result = await session.execute(
        select(Project).where(
            Project.id == project_id,
            Project.company_id == company.id,
        )
    )
    if not proj_result.scalar_one_or_none():
        raise NotFoundError("Project not found in your company")

    result = await session.execute(
        select(ProjectActivity)
        .where(
            ProjectActivity.project_id == project_id,
            ProjectActivity.company_id == company.id,
        )
        .order_by(ProjectActivity.created_at.desc())
    )
    return [_serialize_activity(a) for a in result.scalars().all()]


@router.post(
    "/{project_id}/activities",
    response_model=ProjectActivityRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_project_activity(
    project_id: int,
    request: Request,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    proj_result = await session.execute(
        select(Project).where(
            Project.id == project_id,
            Project.company_id == company.id,
        )
    )
    project = proj_result.scalar_one_or_none()
    if not project:
        raise NotFoundError("Project not found in your company")

    content_type = request.headers.get("content-type", "")
    content = ""
    type_ = "message"
    progress = None
    attachments_list = []

    # ─── Handle Multipart Form Data (File/Image Uploads) ───
    if "multipart/form-data" in content_type:
        form = await request.form()
        content = (form.get("content") or "").strip()
        type_ = (form.get("activityType") or "message").strip().lower()
        
        prog_val = form.get("progress")
        if prog_val is not None and prog_val != "":
            progress = int(prog_val)
            
        images = form.getlist("images")
        files = form.getlist("files")
        
        os.makedirs("uploads/project_activities", exist_ok=True)
        
        for img in images:
            if hasattr(img, "filename") and img.filename:
                safe_name = f"{uuid.uuid4().hex}_{img.filename}"
                file_path = f"uploads/project_activities/{safe_name}"
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(img.file, buffer)
                attachments_list.append({
                    "name": img.filename,
                    "url": f"/{file_path}",
                    "kind": "image"
                })
                
        for f in files:
            if hasattr(f, "filename") and f.filename:
                safe_name = f"{uuid.uuid4().hex}_{f.filename}"
                file_path = f"uploads/project_activities/{safe_name}"
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(f.file, buffer)
                attachments_list.append({
                    "name": f.filename,
                    "url": f"/{file_path}",
                    "kind": "file"
                })

    # ─── Handle Standard JSON (Text only) ───
    else:
        try:
            body = await request.json()
        except Exception:
            body = {}
        content = (body.get("content") or "").strip()
        type_ = (body.get("activityType") or "message").strip().lower()
        progress = body.get("progress")
        attachments_list = body.get("attachments", [])

    if not content:
        raise ConflictError("Activity content is required")

    # Only HR can post system-typed entries
    if type_ == "system" and not _is_hr(current_user):
        type_ = "message"

    activity = ProjectActivity(
        project_id=project_id,
        user_id=current_user.id,
        content=content,
        activity_type=type_,
        attachments_json=json.dumps(attachments_list) if attachments_list else None,
        company_id=company.id,
    )
    session.add(activity)

    if progress is not None:
        project.progress = max(0, min(100, int(progress)))

    await session.flush()

    notify_ids: set[int] = set()
    if project.team_lead_id:
        notify_ids.add(project.team_lead_id)
    if project.team and project.team.members:
        for m in project.team.members:
            notify_ids.add(m.id)
    notify_ids.discard(current_user.id)

    if notify_ids:
        await notify_many(
            session,
            user_ids=list(notify_ids),
            type_=NotificationType.project_update,
            title=f"New update on {project.project_name}",
            body=content[:150],
            link=f"/projects/{project_id}",
            related_id=activity.id,
            actor_id=current_user.id,
        )

    await session.commit()
    await session.refresh(activity)
    return _serialize_activity(activity)


@router.get("/{project_id}/members")
async def list_project_members(
    project_id: int,
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    proj_result = await session.execute(
        select(Project).where(
            Project.id == project_id,
            Project.company_id == company.id,
        )
    )
    project = proj_result.scalar_one_or_none()
    if not project:
        raise NotFoundError("Project not found in your company")

    members = []
    if project.team and project.team.members:
        for u in project.team.members:
            if u.company_id != company.id:
                continue
            members.append({
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "role": u.role,
                "designation": u.designation,
                "profileImage": u.profile_image,
            })

    lead = project.team_lead
    lead_payload = None
    if lead and lead.company_id == company.id:
        lead_payload = {
            "id": lead.id,
            "name": lead.name,
            "email": lead.email,
            "designation": lead.designation,
            "profileImage": lead.profile_image,
        }

    return {"members": members, "lead": lead_payload}