
"""
JobConnect - Custom Application Exceptions

Purpose:
    Define reusable exceptions for application-level errors.

Responsibilities:
    1. Provide a common base exception.
    2. Define resource-related exceptions.
    3. Define authentication and authorization exceptions.
    4. Define conflict exceptions.
    5. Provide consistent error codes and HTTP status codes.
"""


# =========================================================
# 1. BASE APPLICATION EXCEPTION
# =========================================================

class AppException(Exception):
    """
    Base exception for all custom JobConnect exceptions.
    """

    def __init__(
        self,
        message: str,
        code: str,
        status_code: int,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code

        super().__init__(message)


# =========================================================
# 2. RESOURCE EXCEPTIONS
# =========================================================

class ResourceNotFoundException(AppException):
    """
    Raised when a requested resource does not exist.
    """

    def __init__(
        self,
        message: str = "The requested resource was not found.",
    ):
        super().__init__(
            message=message,
            code="RESOURCE_NOT_FOUND",
            status_code=404,
        )


# =========================================================
# 3. AUTHENTICATION EXCEPTIONS
# =========================================================

class AuthenticationException(AppException):
    """
    Raised when authentication fails.
    """

    def __init__(
        self,
        message: str = "Authentication is required or has failed.",
    ):
        super().__init__(
            message=message,
            code="AUTHENTICATION_FAILED",
            status_code=401,
        )


# =========================================================
# 4. AUTHORIZATION EXCEPTIONS
# =========================================================

class AuthorizationException(AppException):
    """
    Raised when a user lacks permission to perform an action.
    """

    def __init__(
        self,
        message: str = "You do not have permission to perform this action.",
    ):
        super().__init__(
            message=message,
            code="FORBIDDEN",
            status_code=403,
        )


# =========================================================
# 5. CONFLICT EXCEPTIONS
# =========================================================

class ResourceConflictException(AppException):
    """
    Raised when an operation conflicts with existing data.
    """

    def __init__(
        self,
        message: str = "The requested operation conflicts with existing data.",
    ):
        super().__init__(
            message=message,
            code="RESOURCE_CONFLICT",
            status_code=409,
        )


# =========================================================
# 6. BUSINESS VALIDATION EXCEPTIONS
# =========================================================

class BusinessValidationException(AppException):
    """
    Raised when a business rule is violated.
    """

    def __init__(
        self,
        message: str = "The requested operation violates a business rule.",
    ):
        super().__init__(
            message=message,
            code="BUSINESS_VALIDATION_ERROR",
            status_code=422,
        )
