
"""
JobConnect - Exception Handler Integration Tests

Purpose:
    Verify standardized responses from custom and global
    exception handlers.

Test coverage:
    1. ResourceNotFoundException (404)
    2. AuthenticationException (401)
    3. AuthorizationException (403)
    4. ResourceConflictException (409)
    5. BusinessValidationException (422)
    6. Request validation errors (422)
    7. Standard HTTP exceptions
    8. HTTP exception response headers
    9. Unexpected server errors (500)
"""

import logging

import pytest

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import (
    AppException,
    ResourceNotFoundException,
    AuthenticationException,
    AuthorizationException,
    ResourceConflictException,
    BusinessValidationException,
)

from app.core.exception_handlers import (
    app_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    unexpected_exception_handler,
)


@pytest.fixture
def exception_client():
    """
    Create an isolated FastAPI application for testing
    exception handlers without modifying the main application.
    """

    test_app = FastAPI()

    # -----------------------------------------------------
    # Register exception handlers
    # -----------------------------------------------------

    test_app.add_exception_handler(
        Exception,
        unexpected_exception_handler,
    )

    test_app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    test_app.add_exception_handler(
        AppException,
        app_exception_handler,
    )

    test_app.add_exception_handler(
        StarletteHTTPException,
        http_exception_handler,
    )

    # -----------------------------------------------------
    # Request payload model
    # -----------------------------------------------------

    class TestPayload(BaseModel):
        name: str

    # -----------------------------------------------------
    # Custom application exception endpoints
    # -----------------------------------------------------

    @test_app.get("/test/not-found")
    def test_not_found():
        raise ResourceNotFoundException(
            "Candidate not found."
        )

    @test_app.get("/test/authentication")
    def test_authentication():
        raise AuthenticationException(
            "Invalid credentials."
        )

    @test_app.get("/test/authorization")
    def test_authorization():
        raise AuthorizationException(
            "Access denied."
        )

    @test_app.get("/test/conflict")
    def test_conflict():
        raise ResourceConflictException(
            "Email already exists."
        )

    @test_app.get("/test/business-validation")
    def test_business_validation():
        raise BusinessValidationException(
            "Invalid business operation."
        )

    # -----------------------------------------------------
    # Request validation endpoint
    # -----------------------------------------------------

    @test_app.post("/test/validation")
    def test_validation(payload: TestPayload):
        return {
            "name": payload.name,
        }

    # -----------------------------------------------------
    # Standard HTTP exception endpoints
    # -----------------------------------------------------

    @test_app.get("/test/http-not-found")
    def test_http_not_found():
        raise StarletteHTTPException(
            status_code=404,
            detail="Requested endpoint was not found.",
        )

    @test_app.get("/test/http-custom-header")
    def test_http_custom_header():
        raise StarletteHTTPException(
            status_code=401,
            detail="Authentication required.",
            headers={
                "WWW-Authenticate": "Bearer",
            },
        )

    # -----------------------------------------------------
    # Unexpected exception endpoint
    # -----------------------------------------------------

    @test_app.get("/test/unexpected")
    def test_unexpected():
        raise RuntimeError(
            "Sensitive internal error details."
        )

    # -----------------------------------------------------
    # Create test client
    # -----------------------------------------------------

    with TestClient(
        test_app,
        raise_server_exceptions=False,
    ) as client:
        yield client


# =========================================================
# CUSTOM APPLICATION EXCEPTION TESTS
# =========================================================

@pytest.mark.parametrize(
    (
        "endpoint",
        "expected_status",
        "expected_code",
    ),
    [
        (
            "/test/not-found",
            404,
            "RESOURCE_NOT_FOUND",
        ),
        (
            "/test/authentication",
            401,
            "AUTHENTICATION_FAILED",
        ),
        (
            "/test/authorization",
            403,
            "FORBIDDEN",
        ),
        (
            "/test/conflict",
            409,
            "RESOURCE_CONFLICT",
        ),
        (
            "/test/business-validation",
            422,
            "BUSINESS_VALIDATION_ERROR",
        ),
    ],
)
def test_custom_exception_responses(
    exception_client,
    endpoint,
    expected_status,
    expected_code,
):
    response = exception_client.get(endpoint)

    assert response.status_code == expected_status

    response_data = response.json()

    assert response_data["success"] is False
    assert response_data["error"]["code"] == expected_code
    assert "message" in response_data["error"]


# =========================================================
# REQUEST VALIDATION TEST
# =========================================================

def test_request_validation_error(exception_client):
    response = exception_client.post(
        "/test/validation",
        json={},
    )

    assert response.status_code == 422

    response_data = response.json()

    assert response_data["success"] is False
    assert response_data["error"]["code"] == "VALIDATION_ERROR"

    assert (
        response_data["error"]["message"]
        == "Request validation failed."
    )

    assert isinstance(
        response_data["error"]["details"],
        list,
    )

    assert response_data["error"]["details"]


# =========================================================
# STANDARD HTTP EXCEPTION TESTS
# =========================================================

def test_http_exception_response(exception_client):
    response = exception_client.get(
        "/test/http-not-found"
    )

    assert response.status_code == 404

    response_data = response.json()

    assert response_data["success"] is False
    assert response_data["error"]["code"] == "HTTP_ERROR"

    assert (
        response_data["error"]["message"]
        == "Requested endpoint was not found."
    )


def test_http_exception_preserves_headers(exception_client):
    response = exception_client.get(
        "/test/http-custom-header"
    )

    assert response.status_code == 401

    assert (
        response.headers.get("www-authenticate")
        == "Bearer"
    )

    response_data = response.json()

    assert response_data["success"] is False
    assert response_data["error"]["code"] == "HTTP_ERROR"


# =========================================================
# UNEXPECTED EXCEPTION TEST
# =========================================================

def test_unexpected_exception_hides_internal_details(
    exception_client,
    caplog,
):
    with caplog.at_level(logging.ERROR):
        response = exception_client.get(
            "/test/unexpected"
        )

    assert response.status_code == 500

    response_data = response.json()

    assert response_data["success"] is False

    assert (
        response_data["error"]["code"]
        == "INTERNAL_SERVER_ERROR"
    )

    assert (
        response_data["error"]["message"]
        == "An unexpected server error occurred."
    )

    # Internal exception details must not reach API clients.
    assert (
        "Sensitive internal error details."
        not in response.text
    )

    # Internal exception details should be logged for debugging.
    assert (
        "Sensitive internal error details."
        in caplog.text
    )
