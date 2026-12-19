from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.modules.applications.schemas import (
    ActionEnvelope,
    ApplicationCreate,
    ApplicationDetailEnvelope,
    ApplicationEnvelope,
    ApplicationListEnvelope,
    SavedJobEnvelope,
    SavedJobListEnvelope,
)
from app.modules.applications.services import (
    apply_for_job,
    get_candidate_application,
    list_candidate_applications,
    list_saved_jobs,
    save_job,
    unsave_job,
    withdraw_application,
)
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User

applications_router = APIRouter(tags=["Applications"])
candidate_role_dependency = require_roles("CANDIDATE")


@applications_router.post(
    "/applications",
    response_model=ApplicationEnvelope,
)
def submit_application(
    application_data: ApplicationCreate,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    application = apply_for_job(
        db,
        current_user.id,
        application_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Application submitted successfully.",
        "data": application,
    }


@applications_router.get(
    "/applications/me",
    response_model=ApplicationListEnvelope,
)
def get_applications(
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    applications = list_candidate_applications(db, current_user.id)
    return {
        "success": True,
        "message": "Applications retrieved successfully.",
        "data": applications,
    }


@applications_router.get(
    "/applications/me/{application_id}",
    response_model=ApplicationDetailEnvelope,
)
def get_application(
    application_id: int,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    application = get_candidate_application(
        db,
        current_user.id,
        application_id,
    )
    return {
        "success": True,
        "message": "Application retrieved successfully.",
        "data": application,
    }


@applications_router.post(
    "/applications/me/{application_id}/withdraw",
    response_model=ApplicationEnvelope,
)
def withdraw_candidate_application(
    application_id: int,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    application = withdraw_application(
        db,
        current_user.id,
        application_id,
    )
    return {
        "success": True,
        "message": "Application withdrawn successfully.",
        "data": application,
    }


@applications_router.post(
    "/saved-jobs/{job_id}",
    response_model=SavedJobEnvelope,
)
def save_published_job(
    job_id: int,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    saved_job = save_job(db, current_user.id, job_id)
    return {
        "success": True,
        "message": "Job saved successfully.",
        "data": saved_job,
    }


@applications_router.get(
    "/saved-jobs",
    response_model=SavedJobListEnvelope,
)
def get_saved_jobs(
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    saved_jobs = list_saved_jobs(db, current_user.id)
    return {
        "success": True,
        "message": "Saved jobs retrieved successfully.",
        "data": saved_jobs,
    }


@applications_router.delete(
    "/saved-jobs/{job_id}",
    response_model=ActionEnvelope,
)
def remove_saved_job(
    job_id: int,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    unsave_job(db, current_user.id, job_id)
    return {
        "success": True,
        "message": "Saved job removed successfully.",
    }
