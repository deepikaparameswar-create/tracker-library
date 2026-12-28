
import os
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db
from app.models import User
from app.security import (
    decode_access_token,
    hash_password,
)

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, ValueError, KeyError, TypeError):
        raise HTTPException(status_code=401, detail="Unauthorized") from None

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    return user


def require_admin(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    return current_user


def seed_admin() -> None:
    username = os.getenv("SEED_ADMIN_USERNAME")
    password = os.getenv("SEED_ADMIN_PASSWORD")

    if not username or not password:
        raise RuntimeError(
            "SEED_ADMIN_USERNAME and SEED_ADMIN_PASSWORD are required."
        )

    normalized_username = username.strip().lower()

    if not normalized_username or len(normalized_username) > 80:
        raise RuntimeError("SEED_ADMIN_USERNAME must be 1 to 80 characters.")

    if len(password) < 12 or len(password) > 128:
        raise RuntimeError(
            "SEED_ADMIN_PASSWORD must be between 12 and 128 characters."
        )

    with SessionLocal() as db:
        existing_user = db.scalar(
            select(User).where(
                User.username == normalized_username
            )
        )

        if existing_user is not None:
            return

        admin = User(
            username=normalized_username,
            password_hash=hash_password(password),
            role="admin",
        )
        db.add(admin)
        db.commit()
