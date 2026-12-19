from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.interviews.schemas import (
    InterviewCreate,
    InterviewEnvelope,
    InterviewExperienceCreate,
    InterviewExperienceEnvelope,
    InterviewListEnvelope,
    InterviewStatusUpdate,
    RecruitmentFeedbackCreate,
    RecruitmentFeedbackEnvelope,
)
from app.modules.interviews.services import (
    list_candidate_interviews,
    list_recruiter_interviews,
    schedule_interview,
    submit_interview_experience,
    submit_recruitment_feedback,
    update_interview_status,
)

interviews_router = APIRouter(tags=["Interviews"])
recruiter_role_dependency = require_roles("RECRUITER")
candidate_role_dependency = require_roles("CANDIDATE")


@interviews_router.post(
    "/interviews/applications/{application_id}",
    response_model=InterviewEnvelope,
)
def schedule_application_interview(
    application_id: int,
    interview_data: InterviewCreate,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    interview = schedule_interview(
        db,
        current_user.id,
        application_id,
        interview_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Interview scheduled successfully.",
        "data": interview,
    }


@interviews_router.get(
    "/interviews/recruiter/me",
    response_model=InterviewListEnvelope,
)
def get_recruiter_interviews(
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    interviews = list_recruiter_interviews(db, current_user.id)
    return {
        "success": True,
        "message": "Recruiter interviews retrieved successfully.",
        "data": interviews,
    }


@interviews_router.patch(
    "/interviews/{interview_id}/status",
    response_model=InterviewEnvelope,
)
def change_interview_status(
    interview_id: int,
    status_data: InterviewStatusUpdate,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    interview = update_interview_status(
        db,
        current_user.id,
        interview_id,
        status_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Interview status updated successfully.",
        "data": interview,
    }


@interviews_router.get(
    "/interviews/candidate/me",
    response_model=InterviewListEnvelope,
)
def get_candidate_interviews(
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    interviews = list_candidate_interviews(db, current_user.id)
    return {
        "success": True,
        "message": "Candidate interviews retrieved successfully.",
        "data": interviews,
    }


@interviews_router.post(
    "/interviews/{interview_id}/experience",
    response_model=InterviewExperienceEnvelope,
)
def submit_candidate_interview_experience(
    interview_id: int,
    experience_data: InterviewExperienceCreate,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    experience = submit_interview_experience(
        db,
        current_user.id,
        interview_id,
        experience_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Interview experience submitted successfully.",
        "data": experience,
    }


@interviews_router.post(
    "/interviews/applications/{application_id}/feedback",
    response_model=RecruitmentFeedbackEnvelope,
)
def submit_application_recruitment_feedback(
    application_id: int,
    feedback_data: RecruitmentFeedbackCreate,
    current_user: Annotated[User, Depends(candidate_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    feedback = submit_recruitment_feedback(
        db,
        current_user.id,
        application_id,
        feedback_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Recruitment feedback submitted successfully.",
        "data": feedback,
    }
