from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    AuthorizationException,
    BusinessValidationException,
    ResourceConflictException,
    ResourceNotFoundException,
)
from app.modules.applications.models import Application, ApplicationStatusHistory
from app.modules.candidates.models import CandidateProfile
from app.modules.companies.models import (
    CompanyMember,
    RecruiterProfile,
)
from app.modules.interviews.models import (
    Interview,
    InterviewExperience,
    RecruitmentFeedback,
)
from app.modules.jobs.models import Job
from app.modules.notifications.services import create_notification

VALID_INTERVIEW_TYPES = {"PHONE", "VIDEO", "IN_PERSON", "ASSESSMENT"}
VALID_INTERVIEW_STATUSES = {
    "SCHEDULED",
    "RESCHEDULED",
    "COMPLETED",
    "CANCELLED",
    "NO_SHOW",
}


def _candidate_profile(db: Session, user_id: int) -> CandidateProfile:
    profile = db.scalar(
        select(CandidateProfile).where(CandidateProfile.user_id == user_id)
    )
    if profile is None:
        raise ResourceNotFoundException("Candidate profile was not found.")
    return profile


def _recruiter_profile(db: Session, user_id: int) -> RecruiterProfile:
    profile = db.scalar(
        select(RecruiterProfile).where(RecruiterProfile.user_id == user_id)
    )
    if profile is None:
        raise ResourceNotFoundException("Recruiter profile was not found.")
    return profile


def _require_application_access(
    db: Session,
    recruiter_profile_id: int,
    application: Application,
) -> Job:
    job = db.get(Job, application.job_id)
    if job is None:
        raise ResourceNotFoundException("Job was not found.")
    membership = db.scalar(
        select(CompanyMember).where(
            CompanyMember.company_id == job.company_id,
            CompanyMember.recruiter_id == recruiter_profile_id,
            CompanyMember.membership_status == "ACTIVE",
        )
    )
    if membership is None:
        raise AuthorizationException(
            "You must be an active member of this job's company."
        )
    return job


def schedule_interview(
    db: Session,
    user_id: int,
    application_id: int,
    data: dict,
) -> Interview:
    recruiter = _recruiter_profile(db, user_id)
    application = db.get(Application, application_id)
    if application is None:
        raise ResourceNotFoundException("Application was not found.")
    job = _require_application_access(db, recruiter.id, application)
    if application.status in {"WITHDRAWN", "REJECTED", "HIRED"}:
        raise BusinessValidationException(
            "An interview cannot be scheduled for this application."
        )

    scheduled_at = data["scheduled_at"]
    if scheduled_at <= datetime.now(UTC):
        raise BusinessValidationException(
            "Interview scheduled time must be in the future."
        )
    if data["interview_type"] not in VALID_INTERVIEW_TYPES:
        raise BusinessValidationException("Interview type is not supported.")

    old_status = application.status
    interview = Interview(
        application_id=application.id,
        scheduled_by=user_id,
        status="SCHEDULED",
        **data,
    )
    application.status = "INTERVIEW"
    application.updated_at = datetime.now(UTC)

    try:
        db.add(interview)
        db.flush()
        db.add(
            ApplicationStatusHistory(
                application_id=application.id,
                old_status=old_status,
                new_status="INTERVIEW",
                changed_by=user_id,
                remarks="Interview scheduled.",
            )
        )
        candidate = db.get(CandidateProfile, application.candidate_id)
        if candidate is None:
            raise ResourceNotFoundException("Candidate profile was not found.")
        create_notification(
            db,
            user_id=candidate.user_id,
            title="Interview scheduled",
            message=f"An interview for {job.title} has been scheduled.",
            notification_type="INTERVIEW_SCHEDULED",
            interview_id=interview.id,
        )
        db.commit()
        db.refresh(interview)
    except Exception:
        db.rollback()
        raise
    return interview


def list_recruiter_interviews(db: Session, user_id: int) -> list[Interview]:
    recruiter = _recruiter_profile(db, user_id)
    return list(
        db.scalars(
            select(Interview)
            .join(Application, Application.id == Interview.application_id)
            .join(Job, Job.id == Application.job_id)
            .join(
                CompanyMember,
                CompanyMember.company_id == Job.company_id,
            )
            .where(
                CompanyMember.recruiter_id == recruiter.id,
                CompanyMember.membership_status == "ACTIVE",
            )
            .order_by(Interview.scheduled_at.desc())
            .distinct()
        )
    )


def list_candidate_interviews(db: Session, user_id: int) -> list[Interview]:
    profile = _candidate_profile(db, user_id)
    return list(
        db.scalars(
            select(Interview)
            .join(Application, Application.id == Interview.application_id)
            .where(Application.candidate_id == profile.id)
            .order_by(Interview.scheduled_at.desc())
        )
    )


def update_interview_status(
    db: Session,
    user_id: int,
    interview_id: int,
    data: dict,
) -> Interview:
    recruiter = _recruiter_profile(db, user_id)
    interview = db.get(Interview, interview_id)
    if interview is None:
        raise ResourceNotFoundException("Interview was not found.")
    application = db.get(Application, interview.application_id)
    if application is None:
        raise ResourceNotFoundException("Application was not found.")
    _require_application_access(db, recruiter.id, application)

    status = data["status"]
    if status not in VALID_INTERVIEW_STATUSES:
        raise BusinessValidationException("Interview status is not supported.")
    old_interview_status = interview.status
    interview.status = status
    interview.feedback = data.get("feedback")

    if status == "COMPLETED" and application.status != "HIRED":
        application.status = "SHORTLISTED"
        application.updated_at = datetime.now(UTC)
        db.add(
            ApplicationStatusHistory(
                application_id=application.id,
                old_status="INTERVIEW",
                new_status="SHORTLISTED",
                changed_by=user_id,
                remarks="Interview completed.",
            )
        )

    if status != old_interview_status:
        candidate = db.get(CandidateProfile, application.candidate_id)
        job = db.get(Job, application.job_id)
        if candidate is None:
            raise ResourceNotFoundException("Candidate profile was not found.")
        if job is None:
            raise ResourceNotFoundException("Job was not found.")
        create_notification(
            db,
            user_id=candidate.user_id,
            title="Interview status updated",
            message=f"Your interview for {job.title} is now {status.lower().replace('_', ' ')}.",
            notification_type="INTERVIEW_STATUS_UPDATED",
            interview_id=interview.id,
        )

    try:
        db.commit()
        db.refresh(interview)
    except Exception:
        db.rollback()
        raise
    return interview


def submit_interview_experience(
    db: Session,
    user_id: int,
    interview_id: int,
    data: dict,
) -> InterviewExperience:
    profile = _candidate_profile(db, user_id)
    interview = db.get(Interview, interview_id)
    if interview is None:
        raise ResourceNotFoundException("Interview was not found.")
    application = db.get(Application, interview.application_id)
    if application is None or application.candidate_id != profile.id:
        raise AuthorizationException(
            "You can only submit feedback for your own interviews."
        )
    if interview.status != "COMPLETED":
        raise BusinessValidationException(
            "Interview experience can only be submitted after completion."
        )

    existing = db.scalar(
        select(InterviewExperience).where(
            InterviewExperience.interview_id == interview.id
        )
    )
    if existing is not None:
        raise ResourceConflictException(
            "Interview experience has already been submitted."
        )

    experience = InterviewExperience(
        interview_id=interview.id,
        moderation_status="PENDING",
        **data,
    )
    try:
        db.add(experience)
        db.commit()
        db.refresh(experience)
    except IntegrityError as exc:
        db.rollback()
        raise ResourceConflictException(
            "Interview experience could not be submitted."
        ) from exc
    except Exception:
        db.rollback()
        raise
    return experience


def submit_recruitment_feedback(
    db: Session,
    user_id: int,
    application_id: int,
    data: dict,
) -> RecruitmentFeedback:
    profile = _candidate_profile(db, user_id)
    application = db.get(Application, application_id)
    if application is None or application.candidate_id != profile.id:
        raise AuthorizationException(
            "You can only submit feedback for your own applications."
        )

    existing = db.scalar(
        select(RecruitmentFeedback).where(
            RecruitmentFeedback.application_id == application.id
        )
    )
    if existing is not None:
        raise ResourceConflictException(
            "Recruitment feedback has already been submitted."
        )

    feedback = RecruitmentFeedback(application_id=application.id, **data)
    try:
        db.add(feedback)
        db.commit()
        db.refresh(feedback)
    except IntegrityError as exc:
        db.rollback()
        raise ResourceConflictException(
            "Recruitment feedback could not be submitted."
        ) from exc
    except Exception:
        db.rollback()
        raise
    return feedback
