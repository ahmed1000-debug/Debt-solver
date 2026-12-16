from dataclasses import dataclass
from typing import Generator

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.db import SessionLocal
from app.core.errors import AppError
from app.core.security import decode_access_token

bearer = HTTPBearer(auto_error=False)

DEMO_USER_ID = 1


@dataclass
class DemoUser:
    """Stand-in returned while AUTH_DISABLED=true. Has the fields others use."""
    id: int = DEMO_USER_ID
    email: str = "demo@debtsolver.local"
    name: str = "Demo User"
    language: str = "ar"


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
):
    if settings.AUTH_DISABLED:
        return DemoUser()

    unauthorized = AppError(401, "unauthorized", "Not authenticated")
    if creds is None:
        raise unauthorized
    try:
        user_id = decode_access_token(creds.credentials)
    except (JWTError, KeyError, ValueError):
        raise unauthorized

    from app.modules.auth.models import User  # imported here to avoid import cycles

    user = db.get(User, user_id)
    if user is None:
        raise unauthorized
    return user
