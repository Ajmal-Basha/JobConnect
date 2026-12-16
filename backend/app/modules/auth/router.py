
"""
JobConnect - Authentication API Router

Purpose:
    Expose authentication-related HTTP endpoints.

Responsibilities:
    1. Register candidates and recruiters.
    2. Authenticate users and issue tokens.
    3. Refresh and rotate authentication tokens.
    4. Revoke refresh tokens during logout.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db

from app.modules.auth.schemas.auth import (
    RegisterRequest,
    RegisterResponse,
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    RefreshResponse,
    LogoutRequest,
    LogoutResponse,
    RegisteredUserResponse,
    VerifyEmailRequest,
    VerifyEmailResponse,
    ResendVerificationRequest,
    ResendVerificationResponse,
)

from app.modules.auth.services.registration import register_user
from app.modules.auth.services.login import login_user
from app.modules.auth.services.tokens import refresh_tokens, logout_user
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import Role, User
from app.modules.auth.services.email_verification import (
    verify_email as verify_email_service,
    resend_verification_email,
)


auth_router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@auth_router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new candidate or recruiter",
)
def register(
    registration_data: RegisterRequest,
    db: Session = Depends(get_db),
):
    user = register_user(
        db=db,
        registration_data=registration_data,
    )

    return {
        "success": True,
        "message": (
            "Account created successfully. Email verification is required "
            "before you can log in. If you do not receive a verification "
            "email, request a new one."
        ),
        "data": user,
    }


@auth_router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate a user",
)
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
):
    return login_user(
        db=db,
        login_data=login_data,
    )


@auth_router.post(
    "/refresh",
    response_model=RefreshResponse,
    status_code=status.HTTP_200_OK,
    summary="Refresh authentication tokens",
)
def refresh_authentication_tokens(
    request: RefreshRequest,
    db: Session = Depends(get_db),
):
    return refresh_tokens(
        db=db,
        raw_refresh_token=request.refresh_token,
    )


@auth_router.post(
    "/logout",
    response_model=LogoutResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout and revoke refresh token",
)
def logout(
    request: LogoutRequest,
    db: Session = Depends(get_db),
):
    return logout_user(
        db=db,
        raw_refresh_token=request.refresh_token,
    )


@auth_router.get(
    "/me",
    response_model=RegisteredUserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get the currently authenticated user",
)
def get_authenticated_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return the profile of the authenticated user."""
    role = db.get(Role, current_user.role_id)
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "phone": current_user.phone,
        "role_name": role.name if role is not None else None,
        "is_email_verified": current_user.is_email_verified,
        "created_at": current_user.created_at,
    }



@auth_router.post(
    "/verify-email",
    response_model=VerifyEmailResponse,
    status_code=status.HTTP_200_OK,
    summary="Verify a user's email address",
)
def verify_user_email(
    request: VerifyEmailRequest,
    db: Session = Depends(get_db),
):
    """
    Verify a user's email address using the supplied token.
    """

    verify_email_service(
        db=db,
        raw_token=request.token,
    )

    return {
        "success": True,
        "message": "Email address verified successfully.",
    }


@auth_router.post(
    "/resend-verification",
    response_model=ResendVerificationResponse,
    status_code=status.HTTP_200_OK,
    summary="Resend an email verification link",
)
def resend_user_verification_email(
    request: ResendVerificationRequest,
    db: Session = Depends(get_db),
):
    """
    Request a new email verification link.
    """

    resend_verification_email(
        db=db,
        email=str(request.email),
    )

    return {
        "success": True,
        "message": (
            "If an eligible unverified account exists, "
            "a verification request has been processed. "
            "Check your inbox if email delivery is configured."
        ),
    }
