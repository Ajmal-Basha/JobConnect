
"""
JobConnect - Global Exception Handlers

Purpose:
    Convert application exceptions into standardized HTTP responses.

Responsibilities:
    1. Handle custom JobConnect exceptions.
    2. Handle HTTP exceptions.
    3. Handle request validation errors.
    4. Handle unexpected server exceptions.
    5. Return consistent JSON error responses.
    6. Log unexpected application errors.
"""

import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppException


logger = logging.getLogger(__name__)


# =========================================================
# 1. CUSTOM APPLICATION EXCEPTION HANDLER
# =========================================================

async def app_exception_handler(
    request: Request,
    exc: AppException,
) -> JSONResponse:
    """
    Handle custom JobConnect application exceptions.
    """

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
            },
        },
    )


# =========================================================
# 2. HTTP EXCEPTION HANDLER
# =========================================================

async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    """
    Handle standard HTTP exceptions such as 404 and 405.
    """

    message = (
        exc.detail
        if isinstance(exc.detail, str)
        else "The request could not be completed."
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": "HTTP_ERROR",
                "message": message,
            },
        },
        headers=exc.headers,
    )


# =========================================================
# 3. REQUEST VALIDATION EXCEPTION HANDLER
# =========================================================

async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """
    Handle invalid request data.

    Input values are deliberately excluded from the response
    to avoid exposing potentially sensitive submitted data.
    """

    validation_details = [
        {
            "location": list(error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed.",
                "details": validation_details,
            },
        },
    )


# =========================================================
# 4. UNEXPECTED EXCEPTION HANDLER
# =========================================================

async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """
    Handle unexpected application errors.

    Detailed exception information is logged internally.
    Internal details are never exposed to API consumers.
    """

    logger.error(
        "Unhandled exception during %s %s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected server error occurred.",
            },
        },
    )
