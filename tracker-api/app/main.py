from typing import Literal, cast

from fastapi import Depends, FastAPI, Path, Query
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ExceptionHandler

from app.database import get_db
from app.errors import (
    error_response,
    http_exception_handler,
    unexpected_exception_handler,
    validation_exception_handler,
)
from app.models import Category, RecordStatus, TrackerRecord
from app.schemas import (
    HealthResponse,
    RecordCreate,
    RecordListResponse,
    RecordResponse,
    RecordUpdate,
    TransitionRequest,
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


app = FastAPI(
    title="Tracker API",
    description="REST API for the Team Asset and Request Tracker",
    version="1.0.0",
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
        "The requested record was not found.",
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


@app.get(
    "/health",
    response_model=HealthResponse,
    responses={
        405: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/records",
    response_model=RecordResponse,
    status_code=201,
    responses={
        400: {"model": ErrorResponse},
        405: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def create_new_record(
    data: RecordCreate,
    db: Session = Depends(get_db),  # noqa: B008
) -> RecordResponse:
    return RecordResponse.model_validate(create_record(db, data))


@app.get(
    "/records",
    response_model=RecordListResponse,
    responses={
        405: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def list_records(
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
    db: Session = Depends(get_db),  # noqa: B008
) -> dict[str, object]:
    result = get_all_records(
        db=db,
        status=status,
        category=category,
        q=q,
        sort=sort,
        limit=limit,
        offset=offset,
    )

    return {
        "items": [
            RecordResponse.model_validate(record)
            for record in cast(list[TrackerRecord], result["items"])
        ],
        "total": result["total"],
        "limit": result["limit"],
        "offset": result["offset"],
    }


@app.get(
    "/records/{record_id}",
    response_model=RecordResponse,
    responses={
        404: {"model": ErrorResponse},
        405: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def read_record(
    record_id: int = Path(gt=0),
    db: Session = Depends(get_db),  # noqa: B008
) -> RecordResponse:
    record = get_record(db, record_id)
    return RecordResponse.model_validate(record)


@app.patch(
    "/records/{record_id}",
    response_model=RecordResponse,
    responses={
        404: {"model": ErrorResponse},
        405: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def edit_record(
    data: RecordUpdate,
    record_id: int = Path(gt=0),
    db: Session = Depends(get_db),  # noqa: B008
) -> RecordResponse:
    if not data.model_fields_set:
        raise EmptyPatchError

    record = update_record(db, record_id, data)
    return RecordResponse.model_validate(record)


@app.post(
    "/records/{record_id}/transition",
    response_model=RecordResponse,
    responses={
        404: {"model": ErrorResponse},
        405: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def change_record_status(
    data: TransitionRequest,
    record_id: int = Path(gt=0),
    db: Session = Depends(get_db),  # noqa: B008
) -> RecordResponse:
    record = transition_record(db, record_id, data.status)
    return RecordResponse.model_validate(record)
