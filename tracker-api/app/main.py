
import os
import secrets
import threading
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from math import ceil
from typing import Annotated, Literal, cast

from fastapi import Depends, FastAPI, HTTPException, Path, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import JSONResponse
from starlette.types import ExceptionHandler

from app.auth import get_current_user, require_admin, seed_admin
from app.database import get_db
from app.errors import (
    error_response,
    http_exception_handler,
    unexpected_exception_handler,
    validation_exception_handler,
)
from app.models import Category, RecordStatus, TrackerRecord, User
from app.schemas import (
    HealthResponse,
    LoginRequest,
    RecordCreate,
    RecordListResponse,
    RecordResponse,
    RecordUpdate,
    RoleUpdate,
    TokenResponse,
    TransitionRequest,
    UserRegister,
    UserResponse,
)
from app.security import (
    create_access_token,
    get_jwt_secret,
    hash_password,
    verify_password,
)
from app.services import (
    IllegalTransitionError,
    RecordNotFoundError,
    create_record,
    get_all_records,
    get_record,
    transition_record,
    update_record,
)


class EmptyPatchError(Exception):
    pass


class ErrorDetail(BaseModel):
    field: str
    issue: str


class ErrorInfo(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail]


class ErrorResponse(BaseModel):
    error: ErrorInfo


# Login rate limiting: five failed attempts per username and IP per minute.
MAX_LOGIN_ATTEMPTS = 5
LOGIN_WINDOW_SECONDS = 60

login_attempts: dict[tuple[str, str], list[float]] = {}
login_lock = threading.Lock()
DUMMY_PASSWORD_HASH: str | None = None


def get_login_client_key(
    username: str,
    request: Request,
) -> tuple[str, str]:
    client_host = (
        request.client.host
        if request.client is not None
        else "unknown"
    )
    return username, client_host


def check_login_rate_limit(key: tuple[str, str]) -> None:
    now = time.monotonic()

    with login_lock:
        attempts = [
            attempt
            for attempt in login_attempts.get(key, [])
            if now - attempt < LOGIN_WINDOW_SECONDS
        ]

        login_attempts[key] = attempts

        if len(attempts) >= MAX_LOGIN_ATTEMPTS:
            retry_after = max(
                1,
                ceil(
                    LOGIN_WINDOW_SECONDS - (now - attempts[0])
                ),
            )
            raise HTTPException(
                status_code=429,
                detail="Too many login attempts.",
                headers={"Retry-After": str(retry_after)},
            )


def record_failed_login(key: tuple[str, str]) -> None:
    now = time.monotonic()

    with login_lock:
        attempts = [
            attempt
            for attempt in login_attempts.get(key, [])
            if now - attempt < LOGIN_WINDOW_SECONDS
        ]
        attempts.append(now)
        login_attempts[key] = attempts


def clear_login_attempts(key: tuple[str, str]) -> None:
    with login_lock:
        login_attempts.pop(key, None)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    global DUMMY_PASSWORD_HASH

    get_jwt_secret()

    origins = [
        origin.strip()
        for origin in os.getenv("ALLOWED_ORIGINS", "").split(",")
        if origin.strip()
    ]

    if not origins or "*" in origins:
        raise RuntimeError(
            "ALLOWED_ORIGINS must contain explicit allowed origins."
        )

    seed_admin()

    DUMMY_PASSWORD_HASH = hash_password(
        secrets.token_urlsafe(32)
    )

    yield


app = FastAPI(
    title="Tracker API",
    description="REST API for the Team Asset and Request Tracker",
    version="1.0.0",
    lifespan=lifespan,
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


app.add_exception_handler(
    RequestValidationError,
    cast(ExceptionHandler, validation_exception_handler),
)

app.add_exception_handler(
    StarletteHTTPException,
    cast(ExceptionHandler, http_exception_handler),
)

app.add_exception_handler(
    Exception,
    unexpected_exception_handler,
)


@app.exception_handler(RecordNotFoundError)
async def record_not_found_handler(
    request: Request,
    exc: RecordNotFoundError,
) -> JSONResponse:
    return error_response(
        404,
        "not_found",
        "The requested resource was not found.",
    )


@app.exception_handler(IllegalTransitionError)
async def illegal_transition_handler(
    request: Request,
    exc: IllegalTransitionError,
) -> JSONResponse:
    return error_response(
        409,
        "illegal_transition",
        "The requested status transition is not allowed.",
        [{"field": "status", "issue": "illegal_transition"}],
    )


@app.exception_handler(EmptyPatchError)
async def empty_patch_handler(
    request: Request,
    exc: EmptyPatchError,
) -> JSONResponse:
    return error_response(
        422,
        "validation_error",
        "Request validation failed.",
        [{"field": "body", "issue": "empty_patch"}],
    )


def user_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        username=user.username,
       role=cast(Literal["requester", "reviewer", "admin"], user.role),
    )


def require_record_access(
    record_id: int,
    current_user: User,
    db: Session,
) -> TrackerRecord:
    owner_filter = (
        current_user.username
        if current_user.role == "requester"
        else None
    )
    return get_record(
        db,
        record_id,
        owner_filter=owner_filter,
    )


@app.get(
    "/health",
    response_model=HealthResponse,
)
def health_check() -> dict[str, str]:
    return {"status": "ok"}


# Authentication endpoints


@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=201,
)
def register_user(
    data: UserRegister,
    db: Annotated[Session, Depends(get_db)],
) -> UserResponse:
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        role="requester",
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Username already exists.",
        ) from None

    return user_response(user)


@app.post(
    "/auth/login",
    response_model=TokenResponse,
)
def login_user(
    data: LoginRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    key = get_login_client_key(data.username, request)

    check_login_rate_limit(key)

    user = db.scalar(
        select(User).where(User.username == data.username)
    )

    password_to_check = (
        user.password_hash
        if user is not None
        else DUMMY_PASSWORD_HASH
    )

    valid_password = (
        verify_password(data.password, password_to_check)
        if password_to_check is not None
        else False
    )

    if user is None or not valid_password:
        record_failed_login(key)
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password.",
        )

    clear_login_attempts(key)

    return TokenResponse(
        access_token=create_access_token(user.id),
        expires_in=900,
    )


@app.get(
    "/auth/me",
    response_model=UserResponse,
)
def read_current_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserResponse:
    return user_response(current_user)


# Admin role management


@app.post(
    "/users/{user_id}/role",
    response_model=UserResponse,
)
def change_user_role(
    data: RoleUpdate,
    user_id: Annotated[int, Path(gt=0)],
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
) -> UserResponse:
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    user.role = data.role
    db.commit()
    db.refresh(user)

    return user_response(user)


# Tracker record endpoints


@app.post(
    "/records",
    response_model=RecordResponse,
    status_code=201,
)
def create_new_record(
    data: RecordCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> RecordResponse:
    if current_user.role == "reviewer":
        raise HTTPException(status_code=403, detail="Forbidden")

    record = create_record(
        db,
        data,
        owner=current_user.username,
    )
    return RecordResponse.model_validate(record)


@app.get(
    "/records",
    response_model=RecordListResponse,
)
def list_records(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    status: RecordStatus | None = None,
    category: Category | None = None,
    q: str | None = None,
    sort: Literal[
        "id",
        "-id",
        "created_at",
        "-created_at",
        "title",
        "-title",
    ] = Query(default="-id"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, object]:
    owner_filter = (
        current_user.username
        if current_user.role == "requester"
        else None
    )

    result = get_all_records(
        db=db,
        status=status,
        category=category,
        q=q,
        sort=sort,
        limit=limit,
        offset=offset,
        owner_filter=owner_filter,
    )

    return {
        "items": [
            RecordResponse.model_validate(record)
            for record in cast(
                list[TrackerRecord],
                result["items"],
            )
        ],
        "total": result["total"],
        "limit": result["limit"],
        "offset": result["offset"],
    }


@app.get(
    "/records/{record_id}",
    response_model=RecordResponse,
)
def read_record(
    record_id: Annotated[int, Path(gt=0)],
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> RecordResponse:
    record = require_record_access(
        record_id,
        current_user,
        db,
    )
    return RecordResponse.model_validate(record)


@app.patch(
    "/records/{record_id}",
    response_model=RecordResponse,
)
def edit_record(
    data: RecordUpdate,
    record_id: Annotated[int, Path(gt=0)],
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> RecordResponse:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")

    if not data.model_fields_set:
        raise EmptyPatchError

    record = update_record(db, record_id, data)
    return RecordResponse.model_validate(record)


@app.post(
    "/records/{record_id}/transition",
    response_model=RecordResponse,
)
def change_record_status(
    data: TransitionRequest,
    record_id: Annotated[int, Path(gt=0)],
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> RecordResponse:
    record = require_record_access(
        record_id,
        current_user,
        db,
    )

    if current_user.role == "requester":
        if record.status != "new" or data.status != "in_review":
            raise HTTPException(
                status_code=403,
                detail="Forbidden",
            )

        owner_filter = current_user.username

    elif current_user.role == "reviewer":
        if (
            record.status != "in_review"
            or data.status not in {"approved", "rejected"}
        ):
            raise HTTPException(
                status_code=403,
                detail="Forbidden",
            )

        owner_filter = None

    else:
        owner_filter = None

    updated_record = transition_record(
        db,
        record_id,
        data.status,
        owner_filter=owner_filter,
    )

    return RecordResponse.model_validate(updated_record)
