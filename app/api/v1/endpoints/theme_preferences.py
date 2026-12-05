from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.exceptions import BadRequestError
from app.models.user_theme_preference import UserThemePreference
from app.schemas.user_theme_preference import ThemePreferenceUpdate

router = APIRouter(prefix="/preferences/theme", tags=["preferences"])
ALLOWED_SCOPES = {"hr", "admin", "employee", "super_admin"}


def _validate_scope(scope: str) -> str:
    if scope not in ALLOWED_SCOPES:
        raise BadRequestError("Unsupported theme scope")
    return scope


@router.get("")
async def get_theme_preferences(session: DbSession, current_user: CurrentUser):
    preference = await session.get(UserThemePreference, current_user.id)
    return {"preferences": preference.preferences if preference else {}}


@router.put("/{scope}")
async def update_theme_preference(
    scope: str,
    payload: ThemePreferenceUpdate,
    session: DbSession,
    current_user: CurrentUser,
):
    scope = _validate_scope(scope)
    preference = await session.get(UserThemePreference, current_user.id)
    preferences = dict(preference.preferences or {}) if preference else {}
    preferences[scope] = payload.model_dump()

    if preference:
        preference.preferences = preferences
    else:
        session.add(UserThemePreference(user_id=current_user.id, preferences=preferences))

    await session.commit()
    return {"scope": scope, "preference": preferences[scope]}
