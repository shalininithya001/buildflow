import logging
from collections.abc import Mapping
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from buildflow.core.exceptions import AppException
from buildflow.core.request_context import request_id_context

logger = logging.getLogger(__name__)


def error_response(
    *,
    status_code: int,
    error_code: str,
    message: str,
    request_id: str | None,
    details: Any = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    error: dict[str, Any] = {
        "code": error_code,
        "message": message,
    }

    if details is not None:
        error["details"] = details

    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "error": error,
            "request_id": request_id,
        },
        headers=headers,
    )


async def app_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    assert isinstance(exc, AppException)

    request_id = request_id_context.get()

    logger.warning(
        "Application exception",
        extra={
            "error_code": exc.error_code,
            "method": request.method,
            "path": request.url.path,
            "status_code": exc.status_code,
        },
    )

    headers = None

    if exc.error_code == "INVALID_CREDENTIALS":
        headers = {"WWW-Authenticate": "Bearer"}

    return error_response(
        status_code=exc.status_code,
        error_code=exc.error_code,
        message=exc.message,
        request_id=request_id,
        headers=headers,
    )


async def http_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)

    request_id = request_id_context.get()

    message = (
        exc.detail
        if isinstance(exc.detail, str)
        else "The request could not be completed"
    )

    return error_response(
        status_code=exc.status_code,
        error_code=f"HTTP_{exc.status_code}",
        message=message,
        request_id=request_id,
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)

    request_id = request_id_context.get()

    details = [
        {
            "field": ".".join(str(part) for part in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        }
        for error in exc.errors()
    ]

    logger.warning(
        "Request validation failed",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": 422,
        },
    )

    return error_response(
        status_code=422,
        error_code="VALIDATION_ERROR",
        message="Request validation failed",
        request_id=request_id,
        details=details,
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    request_id = request_id_context.get()

    logger.exception(
        "Unhandled application exception",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": 500,
        },
    )

    return error_response(
        status_code=500,
        error_code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred",
        request_id=request_id,
    )
