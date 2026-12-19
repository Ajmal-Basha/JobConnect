from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessValidationException,
    ResourceConflictException,
    ResourceNotFoundException,
)
from app.modules.applications.models import (
    Application,
    ApplicationStatusHistory,
    SavedJob,
)
from app.modules.candidates.models import CandidateProfile, Resume
from app.modules.companies.models import CompanyMember, RecruiterProfile
from app.modules.jobs.models import Job
from app.modules.notifications.services import create_notification

VALID_APPLICATION_STATUSES = {
    "SUBMITTED",
    "SCREENING",
    "SHORTLISTED",
    "INTERVIEW",
    "OFFERED",
    "HIRED",
    "REJECTED",
    "WITHDRAWN",
}


def _candidate_profile(db: Session, user_id: int) -> CandidateProfile:
    profile = db.scalar(
        select(CandidateProfile).where(CandidateProfile.user_id == user_id)
    )
    if profile is None:
        raise ResourceNotFoundException("Candidate profile was not found.")
    return profile


def _application_response(db: Session, application: Application) -> dict:
    job = db.get(Job, application.job_id)
    if job is None:
        raise ResourceNotFoundException("Job was not found.")
    return {
        "id": application.id,
        "job_id": application.job_id,
        "resume_id": application.resume_id,
        "cover_letter": application.cover_letter,
        "status": application.status,
        "applied_at": application.applied_at,
        "updated_at": application.updated_at,
        "job_title": job.title,
        "job_location": job.location,
    }


def apply_for_job(
    db: Session,
    user_id: int,
    application_data: dict,
) -> dict:
    profile = _candidate_profile(db, user_id)
    job = db.get(Job, application_data["job_id"])
    if job is None or job.status != "PUBLISHED":
        raise ResourceNotFoundException("Published job was not found.")

    if job.application_deadline is not None and job.application_deadline < date.today():
        raise BusinessValidationException(
            "The application deadline for this job has passed."
        )

    resume = db.scalar(
        select(Resume).where(
            Resume.id == application_data["resume_id"],
            Resume.candidate_id == profile.id,
        )
    )
    if resume is None:
        raise ResourceNotFoundException("Candidate-owned resume was not found.")

    existing = db.scalar(
        select(Application).where(
            Application.job_id == job.id,
            Application.candidate_id == profile.id,
        )
    )
    if existing is not None:
        raise ResourceConflictException(
            "You have already applied for this job."
        )

    application = Application(
        job_id=job.id,
        candidate_id=profile.id,
        resume_id=resume.id,
        cover_letter=application_data.get("cover_letter"),
        status="SUBMITTED",
    )

    try:
        db.add(application)
        db.flush()
        db.add(
            ApplicationStatusHistory(
                application_id=application.id,
                old_status=None,
                new_status="SUBMITTED",
                changed_by=user_id,
                remarks="Application submitted.",
            )
        )
        create_notification(
            db,
            user_id=user_id,
            title="Application submitted",
            message=f"Your application for {job.title} was submitted.",
            notification_type="APPLICATION_SUBMITTED",
            application_id=application.id,
        )
        recruiter_user_ids = db.scalars(
            select(RecruiterProfile.user_id)
            .join(
                CompanyMember,
                CompanyMember.recruiter_id == RecruiterProfile.id,
            )
            .where(
                CompanyMember.company_id == job.company_id,
                CompanyMember.membership_status == "ACTIVE",
            )
            .distinct()
        )
        for recruiter_user_id in recruiter_user_ids:
            create_notification(
                db,
                user_id=recruiter_user_id,
                title="New job application",
                message=f"A candidate applied for {job.title}.",
                notification_type="APPLICATION_RECEIVED",
                application_id=application.id,
            )
        db.commit()
        db.refresh(application)
    except IntegrityError as exc:
        db.rollback()
        raise ResourceConflictException(
            "You could not apply for this job."
        ) from exc
    except Exception:
        db.rollback()
        raise

    return _application_response(db, application)


def list_candidate_applications(db: Session, user_id: int) -> list[dict]:
    profile = _candidate_profile(db, user_id)
    applications = list(
        db.scalars(
            select(Application)
            .where(Application.candidate_id == profile.id)
            .order_by(Application.applied_at.desc())
        )
    )
    return [_application_response(db, application) for application in applications]


def get_candidate_application(db: Session, user_id: int, application_id: int) -> dict:
    profile = _candidate_profile(db, user_id)
    application = db.scalar(
        select(Application).where(
            Application.id == application_id,
            Application.candidate_id == profile.id,
        )
    )
    if application is None:
        raise ResourceNotFoundException("Application was not found.")

    history = list(
        db.scalars(
            select(ApplicationStatusHistory)
            .where(ApplicationStatusHistory.application_id == application.id)
            .order_by(ApplicationStatusHistory.changed_at)
        )
    )
    response = _application_response(db, application)
    response["status_history"] = history
    return response


def withdraw_application(db: Session, user_id: int, application_id: int) -> dict:
    profile = _candidate_profile(db, user_id)
    application = db.scalar(
        select(Application).where(
            Application.id == application_id,
            Application.candidate_id == profile.id,
        )
    )
    if application is None:
        raise ResourceNotFoundException("Application was not found.")
    if application.status in {"WITHDRAWN", "HIRED", "REJECTED"}:
        raise BusinessValidationException(
            "This application can no longer be withdrawn."
        )

    old_status = application.status
    application.status = "WITHDRAWN"
    application.updated_at = datetime.now(UTC)
    db.add(
        ApplicationStatusHistory(
            application_id=application.id,
            old_status=old_status,
            new_status="WITHDRAWN",
            changed_by=user_id,
            remarks="Application withdrawn by candidate.",
        )
    )
    job = db.get(Job, application.job_id)
    if job is None:
        raise ResourceNotFoundException("Job was not found.")
    recruiter_user_ids = db.scalars(
        select(RecruiterProfile.user_id)
        .join(
            CompanyMember,
            CompanyMember.recruiter_id == RecruiterProfile.id,
        )
        .where(
            CompanyMember.company_id == job.company_id,
            CompanyMember.membership_status == "ACTIVE",
        )
        .distinct()
    )
    for recruiter_user_id in recruiter_user_ids:
        create_notification(
            db,
            user_id=recruiter_user_id,
            title="Application withdrawn",
            message=f"A candidate withdrew from {job.title}.",
            notification_type="APPLICATION_WITHDRAWN",
            application_id=application.id,
        )

    try:
        db.commit()
        db.refresh(application)
    except Exception:
        db.rollback()
        raise
    return _application_response(db, application)


def save_job(db: Session, user_id: int, job_id: int) -> dict:
    profile = _candidate_profile(db, user_id)
    job = db.get(Job, job_id)
    if job is None or job.status != "PUBLISHED":
        raise ResourceNotFoundException("Published job was not found.")

    existing = db.scalar(
        select(SavedJob).where(
            SavedJob.candidate_id == profile.id,
            SavedJob.job_id == job.id,
        )
    )
    if existing is not None:
        raise ResourceConflictException("This job is already saved.")

    saved = SavedJob(candidate_id=profile.id, job_id=job.id)
    try:
        db.add(saved)
        db.commit()
        db.refresh(saved)
    except IntegrityError as exc:
        db.rollback()
        raise ResourceConflictException("This job is already saved.") from exc
    except Exception:
        db.rollback()
        raise
    return _saved_job_response(saved, job)


def _saved_job_response(saved: SavedJob, job: Job) -> dict:
    return {
        "job_id": job.id,
        "job_title": job.title,
        "job_location": job.location,
        "employment_type": job.employment_type,
        "work_mode": job.work_mode,
        "saved_at": saved.saved_at,
    }


def list_saved_jobs(db: Session, user_id: int) -> list[dict]:
    profile = _candidate_profile(db, user_id)
    saved_jobs = list(
        db.scalars(
            select(SavedJob)
            .where(SavedJob.candidate_id == profile.id)
            .order_by(SavedJob.saved_at.desc())
        )
    )

    response = []
    for saved in saved_jobs:
        job = db.get(Job, saved.job_id)
        if job is not None:
            response.append(_saved_job_response(saved, job))
    return response


def unsave_job(db: Session, user_id: int, job_id: int) -> None:
    profile = _candidate_profile(db, user_id)
    saved = db.scalar(
        select(SavedJob).where(
            SavedJob.candidate_id == profile.id,
            SavedJob.job_id == job_id,
        )
    )
    if saved is None:
        raise ResourceNotFoundException("Saved job was not found.")

    try:
        db.delete(saved)
        db.commit()
    except Exception:
        db.rollback()
        raise
