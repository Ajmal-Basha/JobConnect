from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.jobs.schemas import (
    JobApprovalRequest,
    JobCategoryListEnvelope,
    JobCreate,
    JobEnvelope,
    JobListEnvelope,
    JobUpdate,
    SkillListEnvelope,
)
from app.modules.jobs.services import (
    approve_or_reject_job,
    close_job,
    create_job,
    get_published_job,
    list_categories,
    list_pending_jobs,
    list_recruiter_jobs,
    list_skills,
    search_jobs,
    submit_job,
    update_job,
)


jobs_router = APIRouter(prefix="/jobs", tags=["Jobs"])
recruiter_role_dependency = require_roles("RECRUITER")
admin_role_dependency = require_roles("ADMIN")


@jobs_router.get(
    "/categories",
    response_model=JobCategoryListEnvelope,
)
def get_categories(db: Annotated[Session, Depends(get_db)]):
    categories = list_categories(db)
    return {
        "success": True,
        "message": "Job categories retrieved successfully.",
        "data": categories,
    }


@jobs_router.get(
    "/skills",
    response_model=SkillListEnvelope,
)
def get_skills(db: Annotated[Session, Depends(get_db)]):
    skills = list_skills(db)
    return {
        "success": True,
        "message": "Skills retrieved successfully.",
        "data": skills,
    }


@jobs_router.post(
    "",
    response_model=JobEnvelope,
)
def create_recruiter_job(
    job_data: JobCreate,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    job = create_job(db, current_user.id, job_data.model_dump(exclude_unset=True))
    return {
        "success": True,
        "message": "Job created successfully.",
        "data": job,
    }


@jobs_router.get(
    "/recruiter/me",
    response_model=JobListEnvelope,
)
def get_recruiter_jobs(
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    jobs = list_recruiter_jobs(db, current_user.id)
    return {
        "success": True,
        "message": "Recruiter jobs retrieved successfully.",
        "data": jobs,
    }


@jobs_router.put(
    "/{job_id}",
    response_model=JobEnvelope,
)
def update_recruiter_job(
    job_id: int,
    job_data: JobUpdate,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    job = update_job(
        db,
        current_user.id,
        job_id,
        job_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Job updated successfully.",
        "data": job,
    }


@jobs_router.post(
    "/{job_id}/submit",
    response_model=JobEnvelope,
)
def submit_recruiter_job(
    job_id: int,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    job = submit_job(db, current_user.id, job_id)
    return {
        "success": True,
        "message": "Job submitted for approval successfully.",
        "data": job,
    }


@jobs_router.post(
    "/{job_id}/close",
    response_model=JobEnvelope,
)
def close_recruiter_job(
    job_id: int,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    job = close_job(db, current_user.id, job_id)
    return {
        "success": True,
        "message": "Job closed successfully.",
        "data": job,
    }


@jobs_router.get(
    "/admin/pending",
    response_model=JobListEnvelope,
)
def get_pending_jobs(
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    jobs = list_pending_jobs(db)
    return {
        "success": True,
        "message": "Pending jobs retrieved successfully.",
        "data": jobs,
    }


@jobs_router.post(
    "/{job_id}/review",
    response_model=JobEnvelope,
)
def review_job(
    job_id: int,
    review: JobApprovalRequest,
    current_user: Annotated[User, Depends(admin_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    job = approve_or_reject_job(
        db,
        current_user.id,
        job_id,
        review.approved,
    )
    message = "Job approved and published." if review.approved else "Job rejected."
    return {
        "success": True,
        "message": message,
        "data": job,
    }


@jobs_router.get(
    "",
    response_model=JobListEnvelope,
)
def search_public_jobs(
    keyword: str | None = Query(default=None, max_length=255),
    location: str | None = Query(default=None, max_length=255),
    category_id: int | None = Query(default=None, gt=0),
    employment_type: str | None = Query(default=None),
    work_mode: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    jobs = search_jobs(
        db,
        keyword=keyword,
        location=location,
        category_id=category_id,
        employment_type=employment_type,
        work_mode=work_mode,
    )
    return {
        "success": True,
        "message": "Jobs retrieved successfully.",
        "data": jobs,
    }


@jobs_router.get(
    "/{job_id}",
    response_model=JobEnvelope,
)
def get_public_job(
    job_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    job = get_published_job(db, job_id)
    return {
        "success": True,
        "message": "Job retrieved successfully.",
        "data": job,
    }
