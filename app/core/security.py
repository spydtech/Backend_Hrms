# from datetime import UTC, datetime, timedelta
# from typing import Any

# import bcrypt
# import jwt

# from app.core.config import settings

# _BCRYPT_ROUNDS = 12


# def hash_password(password: str) -> str:
#     return bcrypt.hashpw(password.encode(), bcrypt.gensalt(_BCRYPT_ROUNDS)).decode()


# def verify_password(plain: str, hashed: str) -> bool:
#     try:
#         return bcrypt.checkpw(plain.encode(), hashed.encode())
#     except ValueError:
#         return False


# def create_access_token(subject: str | int, expires_minutes: int | None = None) -> str:
#     expire = datetime.now(UTC) + timedelta(
#         minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
#     )
#     payload: dict[str, Any] = {"sub": str(subject), "exp": expire, "iat": datetime.now(UTC)}
#     return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


# def decode_access_token(token: str) -> dict[str, Any]:
#     """Raises jwt.PyJWTError on invalid/expired tokens."""
#     return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])







# app/core/security.py
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

# ── JWT: work with either PyJWT or python-jose ──────────────
try:
    import jwt                        # PyJWT
    JWTError = jwt.PyJWTError
except ModuleNotFoundError:            # pragma: no cover
    from jose import jwt              # python-jose
    from jose.exceptions import JWTError  # noqa: F811

from passlib.context import CryptContext

from app.core.config import settings


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ── password hashing ────────────────────────────────────────
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return pwd_context.verify(plain, hashed)
    except Exception:
        return False


# ── JWT ─────────────────────────────────────────────────────
def create_access_token(
    subject: str | int,
    expires_minutes: int | None = None,
    extra: dict[str, Any] | None = None,
) -> str:
    minutes = expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
    now = datetime.now(tz=timezone.utc)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=minutes)).timestamp()),
    }
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )


__all__ = [
    "JWTError",
    "pwd_context",
    "hash_password",
    "verify_password",
    "create_access_token",
    "decode_access_token",
]
