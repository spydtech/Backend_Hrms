# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.team import Team
# from app.models.user import User, UserRole
# from app.schemas.team import TeamCreate, TeamRead, TeamUpdate, team_to_response

# router = APIRouter(prefix="/teams", tags=["teams"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(user) -> bool:
#     return user.role in HR_ROLES


# async def _resolve_members(session, ids: list[int]) -> list[User]:
#     if not ids:
#         return []
#     result = await session.execute(select(User).where(User.id.in_(ids)))
#     return list(result.scalars().all())


# @router.get("", response_model=list[TeamRead])
# async def list_teams(session: DbSession, _: CurrentUser):
#     result = await session.execute(select(Team).order_by(Team.team_name))
#     return [team_to_response(t) for t in result.scalars().all()]


# @router.get("/{team_id}", response_model=TeamRead)
# async def get_team(team_id: int, session: DbSession, _: CurrentUser):
#     team = await session.get(Team, team_id)
#     if not team:
#         raise NotFoundError("Team not found")
#     return team_to_response(team)


# @router.post("", response_model=TeamRead, status_code=status.HTTP_201_CREATED)
# async def create_team(
#     payload: TeamCreate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create teams")

#     existing = await session.execute(
#         select(Team).where(Team.team_name == payload.team_name)
#     )
#     if existing.scalar_one_or_none():
#         raise ConflictError("A team with this name already exists")

#     members = await _resolve_members(session, payload.member_ids)

#     team = Team(
#         team_name=payload.team_name,
#         description=payload.description,
#         image=payload.image,
#         lead_id=payload.lead_id,
#     )
#     team.members = members

#     session.add(team)
#     await session.commit()
#     await session.refresh(team)
#     return team_to_response(team)


# @router.put("/{team_id}", response_model=TeamRead)
# async def update_team(
#     team_id: int,
#     payload: TeamUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update teams")

#     team = await session.get(Team, team_id)
#     if not team:
#         raise NotFoundError("Team not found")

#     data = payload.model_dump(exclude_unset=True, by_alias=False)
#     if "team_name" in data and data["team_name"]:
#         team.team_name = data["team_name"]
#     if "description" in data:
#         team.description = data["description"]
#     if "image" in data:
#         team.image = data["image"]
#     if "lead_id" in data:
#         team.lead_id = data["lead_id"]
#     if "member_ids" in data and data["member_ids"] is not None:
#         team.members = await _resolve_members(session, data["member_ids"])

#     await session.commit()
#     await session.refresh(team)
#     return team_to_response(team)


# @router.delete("/{team_id}")
# async def delete_team(
#     team_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete teams")

#     team = await session.get(Team, team_id)
#     if not team:
#         raise NotFoundError("Team not found")

#     await session.delete(team)
#     await session.commit()
#     return {"success": True, "message": "Team deleted"}



# from fastapi import APIRouter, status
# from sqlalchemy import select

# from app.api.deps import CurrentUser, DbSession, CurrentCompany  # ✅ Import
# from app.exceptions import ConflictError, ForbiddenError, NotFoundError
# from app.models.team import Team
# from app.models.user import User, UserRole
# from app.schemas.team import TeamCreate, TeamRead, TeamUpdate, team_to_response

# router = APIRouter(prefix="/teams", tags=["teams"])

# HR_ROLES = (UserRole.super_admin, UserRole.hr_admin, UserRole.admin)


# def _is_hr(user) -> bool:
#     return user.role in HR_ROLES


# async def _resolve_members(
#     session, ids: list[int], company_id: int
# ) -> list[User]:
#     """✅ Only resolve users from the same company."""
#     if not ids:
#         return []
#     result = await session.execute(
#         select(User).where(
#             User.id.in_(ids),
#             User.company_id == company_id,  # ✅
#         )
#     )
#     return list(result.scalars().all())


# @router.get("", response_model=list[TeamRead])
# async def list_teams(
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     result = await session.execute(
#         select(Team)
#         .where(Team.company_id == company.id)  # ✅
#         .order_by(Team.team_name)
#     )
#     return [team_to_response(t) for t in result.scalars().all()]


# @router.get("/{team_id}", response_model=TeamRead)
# async def get_team(
#     team_id: int,
#     session: DbSession,
#     _: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     result = await session.execute(
#         select(Team).where(
#             Team.id == team_id,
#             Team.company_id == company.id,  # ✅
#         )
#     )
#     team = result.scalar_one_or_none()
#     if not team:
#         raise NotFoundError("Team not found in your company")
#     return team_to_response(team)


# @router.post("", response_model=TeamRead, status_code=status.HTTP_201_CREATED)
# async def create_team(
#     payload: TeamCreate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can create teams")

#     # ✅ Team name unique per company
#     existing = await session.execute(
#         select(Team).where(
#             Team.team_name == payload.team_name,
#             Team.company_id == company.id,  # ✅
#         )
#     )
#     if existing.scalar_one_or_none():
#         raise ConflictError("A team with this name already exists in your company")

#     # ✅ Only allow members from the same company
#     members = await _resolve_members(session, payload.member_ids, company.id)

#     team = Team(
#         team_name=payload.team_name,
#         description=payload.description,
#         image=payload.image,
#         lead_id=payload.lead_id,
#         company_id=company.id,  # ✅
#     )
#     team.members = members

#     session.add(team)
#     await session.commit()
#     await session.refresh(team)
#     return team_to_response(team)


# @router.put("/{team_id}", response_model=TeamRead)
# async def update_team(
#     team_id: int,
#     payload: TeamUpdate,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can update teams")

#     result = await session.execute(
#         select(Team).where(
#             Team.id == team_id,
#             Team.company_id == company.id,  # ✅
#         )
#     )
#     team = result.scalar_one_or_none()
#     if not team:
#         raise NotFoundError("Team not found in your company")

#     data = payload.model_dump(exclude_unset=True, by_alias=False)
#     if "team_name" in data and data["team_name"]:
#         team.team_name = data["team_name"]
#     if "description" in data:
#         team.description = data["description"]
#     if "image" in data:
#         team.image = data["image"]
#     if "lead_id" in data:
#         team.lead_id = data["lead_id"]
#     if "member_ids" in data and data["member_ids"] is not None:
#         team.members = await _resolve_members(session, data["member_ids"], company.id)

#     await session.commit()
#     await session.refresh(team)
#     return team_to_response(team)


# @router.delete("/{team_id}")
# async def delete_team(
#     team_id: int,
#     session: DbSession,
#     current_user: CurrentUser,
#     company: CurrentCompany,  # ✅
# ):
#     if not _is_hr(current_user):
#         raise ForbiddenError("Only HR can delete teams")

#     result = await session.execute(
#         select(Team).where(
#             Team.id == team_id,
#             Team.company_id == company.id,  # ✅
#         )
#     )
#     team = result.scalar_one_or_none()
#     if not team:
#         raise NotFoundError("Team not found in your company")

#     await session.delete(team)
#     await session.commit()
#     return {"success": True, "message": "Team deleted"}




# app/api/v1/endpoints/teams.py
from fastapi import APIRouter, status
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession, CurrentCompany
from app.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.project import Project
from app.models.team import Team
from app.models.user import User, UserRole
from app.schemas.team import TeamCreate, TeamRead, TeamUpdate, team_to_response
from app.services.project_activity_service import log_team_change_for_project

router = APIRouter(prefix="/teams", tags=["teams"])

HR_ROLES = (UserRole.super_admin, UserRole.company_admin, UserRole.hr_admin, UserRole.hr, UserRole.admin, UserRole.manager)


def _is_hr(user) -> bool:
    return user.role in HR_ROLES


async def _resolve_members(
    session, ids: list[int], company_id: int
) -> list[User]:
    if not ids:
        return []
    result = await session.execute(
        select(User).where(
            User.id.in_(ids),
            User.company_id == company_id,
        )
    )
    return list(result.scalars().all())


@router.get("", response_model=list[TeamRead])
async def list_teams(
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    result = await session.execute(
        select(Team)
        .where(Team.company_id == company.id)
        .order_by(Team.team_name)
    )
    return [team_to_response(t) for t in result.scalars().all()]


@router.get("/{team_id}", response_model=TeamRead)
async def get_team(
    team_id: int,
    session: DbSession,
    _: CurrentUser,
    company: CurrentCompany,
):
    result = await session.execute(
        select(Team).where(
            Team.id == team_id,
            Team.company_id == company.id,
        )
    )
    team = result.scalar_one_or_none()
    if not team:
        raise NotFoundError("Team not found in your company")
    return team_to_response(team)


@router.post("", response_model=TeamRead, status_code=status.HTTP_201_CREATED)
async def create_team(
    payload: TeamCreate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can create teams")

    existing = await session.execute(
        select(Team).where(
            Team.team_name == payload.team_name,
            Team.company_id == company.id,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictError("A team with this name already exists in your company")

    members = await _resolve_members(session, payload.member_ids, company.id)

    team = Team(
        team_name=payload.team_name,
        description=payload.description,
        image=payload.image,
        lead_id=payload.lead_id,
        company_id=company.id,
    )
    team.members = members

    session.add(team)
    await session.commit()
    await session.refresh(team)
    return team_to_response(team)


@router.put("/{team_id}", response_model=TeamRead)
async def update_team(
    team_id: int,
    payload: TeamUpdate,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can update teams")

    result = await session.execute(
        select(Team).where(
            Team.id == team_id,
            Team.company_id == company.id,
        )
    )
    team = result.scalar_one_or_none()
    if not team:
        raise NotFoundError("Team not found in your company")

    data = payload.model_dump(exclude_unset=True, by_alias=False)

    if "team_name" in data and data["team_name"]:
        team.team_name = data["team_name"]
    if "description" in data:
        team.description = data["description"]
    if "image" in data:
        team.image = data["image"]
    if "lead_id" in data:
        team.lead_id = data["lead_id"]

    added_names: list[str] = []
    removed_names: list[str] = []

    if "member_ids" in data and data["member_ids"] is not None:
        old_member_ids = {m.id for m in (team.members or [])}
        new_members = await _resolve_members(session, data["member_ids"], company.id)
        new_member_ids = {m.id for m in new_members}

        added_ids = new_member_ids - old_member_ids
        removed_ids = old_member_ids - new_member_ids

        name_by_id: dict[int, str] = {m.id: m.name for m in new_members}
        if removed_ids:
            old_users = await session.execute(
                select(User).where(User.id.in_(removed_ids))
            )
            for u in old_users.scalars().all():
                name_by_id[u.id] = u.name

        added_names = [name_by_id[i] for i in added_ids if i in name_by_id]
        removed_names = [name_by_id[i] for i in removed_ids if i in name_by_id]

        team.members = new_members

    await session.commit()
    await session.refresh(team)

    # ✅ Propagate team membership changes to every project using this team
    if added_names or removed_names:
        projs = await session.execute(
            select(Project).where(
                Project.team_id == team.id,
                Project.company_id == company.id,
            )
        )
        for p in projs.scalars().all():
            await log_team_change_for_project(
                session,
                company_id=company.id,
                project_id=p.id,
                actor_id=current_user.id,
                added=added_names,
                removed=removed_names,
            )
        await session.commit()

    return team_to_response(team)


@router.delete("/{team_id}")
async def delete_team(
    team_id: int,
    session: DbSession,
    current_user: CurrentUser,
    company: CurrentCompany,
):
    if not _is_hr(current_user):
        raise ForbiddenError("Only HR can delete teams")

    result = await session.execute(
        select(Team).where(
            Team.id == team_id,
            Team.company_id == company.id,
        )
    )
    team = result.scalar_one_or_none()
    if not team:
        raise NotFoundError("Team not found in your company")

    await session.delete(team)
    await session.commit()
    return {"success": True, "message": "Team deleted"}