"""
Candidate profile and resume HTTP endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.candidates.schemas import (
    CandidateProfileEnvelope,
    CandidateProfileUpdate,
    ResumeActionEnvelope,
    ResumeEnvelope,
    ResumeListEnvelope,
)
from app.modules.candidates.services import (
    delete_resume,
    get_candidate_profile,
    get_resume,
    list_resumes,
    resume_file_path,
    set_default_resume,
    update_candidate_profile,
    upload_resume,
)

candidates_router = APIRouter(
    prefix="/candidates",
    tags=["Candidates"],
)

candidate_role_dependency = require_roles("CANDIDATE")


@candidates_router.get(
    "/me/profile",
    response_model=CandidateProfileEnvelope,
)
def get_profile(
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    profile = get_candidate_profile(db, current_user.id)
    return {
        "success": True,
        "message": "Candidate profile retrieved successfully.",
        "data": profile,
    }


@candidates_router.put(
    "/me/profile",
    response_model=CandidateProfileEnvelope,
)
def put_profile(
    profile_data: CandidateProfileUpdate,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    profile = update_candidate_profile(
        db=db,
        user_id=current_user.id,
        update_data=profile_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Candidate profile updated successfully.",
        "data": profile,
    }


@candidates_router.post(
    "/me/resumes",
    response_model=ResumeEnvelope,
    status_code=status.HTTP_201_CREATED,
)
async def upload_candidate_resume(
    file: Annotated[UploadFile, File()],
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    resume = await upload_resume(db, current_user.id, file)
    return {
        "success": True,
        "message": "Resume uploaded successfully.",
        "data": resume,
    }


@candidates_router.get(
    "/me/resumes",
    response_model=ResumeListEnvelope,
)
def get_resumes(
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    resumes = list_resumes(db, current_user.id)
    return {
        "success": True,
        "message": "Resumes retrieved successfully.",
        "data": resumes,
    }


@candidates_router.get(
    "/me/resumes/{resume_id}/download",
)
def download_resume(
    resume_id: int,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    resume = get_resume(db, current_user.id, resume_id)
    return FileResponse(
        resume_file_path(resume),
        media_type=resume.mime_type,
        filename=resume.file_name,
    )


@candidates_router.patch(
    "/me/resumes/{resume_id}/default",
    response_model=ResumeEnvelope,
)
def make_resume_default(
    resume_id: int,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    resume = set_default_resume(db, current_user.id, resume_id)
    return {
        "success": True,
        "message": "Default resume updated successfully.",
        "data": resume,
    }


@candidates_router.delete(
    "/me/resumes/{resume_id}",
    response_model=ResumeActionEnvelope,
)
def remove_resume(
    resume_id: int,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    delete_resume(db, current_user.id, resume_id)
    return {
        "success": True,
        "message": "Resume deleted successfully.",
    }
