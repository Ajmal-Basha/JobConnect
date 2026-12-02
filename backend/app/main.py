
"""
JobConnect - FastAPI Application Entry Point

Purpose:
    Initialize and configure the JobConnect API.

Responsibilities:
    1. Configure application logging.
    2. Initialize the FastAPI application.
    3. Manage application startup and shutdown.
    4. Expose basic application health endpoints.
    5. Expose database health monitoring.
"""

import logging
from contextlib import asynccontextmanager

from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppException
from app.core.exception_handlers import (
    app_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    unexpected_exception_handler,
)

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import configure_logging
from app.db.dependencies import get_db

from app.api.v1.router import api_router


# =========================================================
# 1. CONFIGURE APPLICATION LOGGING
# =========================================================

configure_logging()

logger = logging.getLogger(__name__)


# =========================================================
# 2. APPLICATION LIFESPAN
# =========================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application startup and shutdown events.
    """

    logger.info("%s API is starting...", settings.app_name)

    yield

    logger.info("%s API is shutting down...", settings.app_name)


# =========================================================
# 3. INITIALIZE FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title=f"{settings.app_name} API",
    description="REST API for the JobConnect Job Portal",
    version="1.0.0",
    debug=settings.debug,
    lifespan=lifespan,
)

# =========================================================
# 4. CONFIGURE CORS MIDDLEWARE
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
    ],
)

# =========================================================
# 4. REGISTER VERSIONED API ROUTER
# =========================================================

app.include_router(
    api_router,
    prefix="/api/v1",
)
# =========================================================
# 4. REGISTER GLOBAL EXCEPTION HANDLERS
# =========================================================

app.add_exception_handler(
    AppException,
    app_exception_handler,
)

app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler,
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.add_exception_handler(
    Exception,
    unexpected_exception_handler,
)

# =========================================================
# 4. ROOT ENDPOINT
# =========================================================

@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.app_name} API",
        "status": "success",
        "application": settings.app_name,
    }


# =========================================================
# 5. APPLICATION HEALTH CHECK
# =========================================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": f"{settings.app_name} API is running successfully",
    }


# =========================================================
# 6. DATABASE HEALTH CHECK
# =========================================================

@app.get("/db-health")
def database_health(db: Session = Depends(get_db)):
    """
    Check whether the application can execute a database query.
    """

    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "message": "Database connection is successful",
            "database": settings.db_name,
        }

    except SQLAlchemyError:
        logger.exception("Database health check failed")

        raise HTTPException(
            status_code=503,
            detail="Database connection is unavailable",
        )
