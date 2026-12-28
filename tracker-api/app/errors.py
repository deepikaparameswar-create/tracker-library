
import logging
from collections.abc import Mapping

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: list[dict[str, str]] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or [],
            }
        },
        headers=headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    errors = exc.errors()

    if any(error["type"] == "json_invalid" for error in errors):
        return error_response(
            400,
            "invalid_json",
            "Request body contains invalid JSON.",
        )

    details = [
        {
            "field": ".".join(str(part) for part in error["loc"][1:]),
            "issue": str(error["type"]),
        }
        for error in errors
    ]

    return error_response(
        422,
        "validation_error",
        "Request validation failed.",
        details,
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    if exc.status_code == 401:
        return error_response(
            401,
            "unauthorized",
            "Authentication is required or the credentials are invalid.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if exc.status_code == 403:
        return error_response(
            403,
            "forbidden",
            "You do not have permission to perform this action.",
        )

    if exc.status_code == 404:
        return error_response(
            404,
            "not_found",
            "The requested resource was not found.",
        )

    if exc.status_code == 405:
        return error_response(
            405,
            "method_not_allowed",
            "Method not allowed.",
        )

    if exc.status_code == 429:
        headers = exc.headers or {}
        return error_response(
            429,
            "rate_limited",
            "Too many login attempts. Try again later.",
            headers=headers,
        )

    return error_response(
        exc.status_code,
        "http_error",
        "The request could not be completed.",
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception("Unexpected server error", exc_info=exc)

    return error_response(
        500,
        "internal_error",
        "An unexpected server error occurred.",
    )
