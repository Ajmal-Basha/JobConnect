from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.modules.admin.schemas import (
    AdminDashboardEnvelope,
    AdminUserEnvelope,
    AdminUserListEnvelope,
    AdminUserStatusRequest,
    CompanyModerationEnvelope,
    CompanyModerationListEnvelope,
    CompanyModerationRequest,
    ContentModerationRequest,
    InterviewExperienceModerationEnvelope,
    InterviewExperienceModerationListEnvelope,
    ReviewModerationEnvelope,
    ReviewModerationListEnvelope,
)
from app.modules.admin.services import (
    get_admin_dashboard,
    list_admin_users,
    list_companies_for_review,
    list_interview_experiences_for_moderation,
    list_reviews_for_moderation,
    moderate_company,
    moderate_interview_experience,
    moderate_review,
    set_user_active_status,
)
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User

admin_router = APIRouter(prefix="/admin", tags=["Administration"])
admin_role_dependency = require_roles("ADMIN")


@admin_router.get(
    "/overview",
    response_model=AdminDashboardEnvelope,
)
def get_admin_overview(
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    return {
        "success": True,
        "message": "Administration overview retrieved successfully.",
        "data": get_admin_dashboard(db),
    }


@admin_router.get(
    "/users",
    response_model=AdminUserListEnvelope,
)
def get_users(
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
    role_name: Literal["ADMIN", "CANDIDATE", "RECRUITER"] | None = None,
    is_active: bool | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    users = list_admin_users(
        db,
        role_name=role_name,
        is_active=is_active,
        limit=limit,
        offset=offset,
    )
    return {
        "success": True,
        "message": "Users retrieved successfully.",
        "data": users,
    }


@admin_router.patch(
    "/users/{user_id}/status",
    response_model=AdminUserEnvelope,
)
def update_user_status(
    user_id: int,
    status_data: AdminUserStatusRequest,
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    user = set_user_active_status(
        db,
        current_user.id,
        user_id,
        status_data.is_active,
    )
    return {
        "success": True,
        "message": "User account status updated successfully.",
        "data": user,
    }


@admin_router.get(
    "/companies",
    response_model=CompanyModerationListEnvelope,
)
def get_companies_for_review(
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
    verification_status: Literal["PENDING", "VERIFIED", "REJECTED"] = "PENDING",
    limit: int = Query(default=50, ge=1, le=100),
):
    companies = list_companies_for_review(
        db,
        verification_status=verification_status,
        limit=limit,
    )
    return {
        "success": True,
        "message": "Companies retrieved successfully.",
        "data": companies,
    }


@admin_router.patch(
    "/companies/{company_id}/verification",
    response_model=CompanyModerationEnvelope,
)
def review_company_verification(
    company_id: int,
    review_data: CompanyModerationRequest,
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    company = moderate_company(
        db,
        current_user.id,
        company_id,
        review_data.verification_status,
        review_data.reason,
    )
    return {
        "success": True,
        "message": "Company verification status updated successfully.",
        "data": company,
    }


@admin_router.get(
    "/reviews",
    response_model=ReviewModerationListEnvelope,
)
def get_reviews_for_moderation(
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
    moderation_status: Literal["PENDING", "APPROVED", "REJECTED"] = "PENDING",
    limit: int = Query(default=50, ge=1, le=100),
):
    reviews = list_reviews_for_moderation(
        db,
        moderation_status=moderation_status,
        limit=limit,
    )
    return {
        "success": True,
        "message": "Reviews retrieved successfully.",
        "data": reviews,
    }


@admin_router.patch(
    "/reviews/{review_id}/moderation",
    response_model=ReviewModerationEnvelope,
)
def review_candidate_review(
    review_id: int,
    moderation_data: ContentModerationRequest,
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    review = moderate_review(
        db,
        current_user.id,
        review_id,
        moderation_data.moderation_status,
        moderation_data.reason,
    )
    return {
        "success": True,
        "message": "Company review moderated successfully.",
        "data": review,
    }


@admin_router.get(
    "/interview-experiences",
    response_model=InterviewExperienceModerationListEnvelope,
)
def get_interview_experiences_for_moderation(
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
    moderation_status: Literal["PENDING", "APPROVED", "REJECTED"] = "PENDING",
    limit: int = Query(default=50, ge=1, le=100),
):
    experiences = list_interview_experiences_for_moderation(
        db,
        moderation_status=moderation_status,
        limit=limit,
    )
    return {
        "success": True,
        "message": "Interview experiences retrieved successfully.",
        "data": experiences,
    }


@admin_router.patch(
    "/interview-experiences/{experience_id}/moderation",
    response_model=InterviewExperienceModerationEnvelope,
)
def review_interview_experience(
    experience_id: int,
    moderation_data: ContentModerationRequest,
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    experience = moderate_interview_experience(
        db,
        current_user.id,
        experience_id,
        moderation_data.moderation_status,
        moderation_data.reason,
    )
    return {
        "success": True,
        "message": "Interview experience moderated successfully.",
        "data": experience,
    }
