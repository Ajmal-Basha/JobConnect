from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessValidationException,
    ResourceConflictException,
    ResourceNotFoundException,
)
from app.modules.applications.models import Application
from app.modules.audit_logs.models import AuditLog
from app.modules.auth.models import Role, User
from app.modules.candidates.models import CandidateProfile
from app.modules.companies.models import Company, CompanyMember, RecruiterProfile
from app.modules.interviews.models import Interview, InterviewExperience
from app.modules.jobs.models import Job
from app.modules.notifications.services import create_notification
from app.modules.reviews.models import Review


def _record_admin_action(
    db: Session,
    user_id: int,
    action: str,
    entity_type: str,
    entity_id: int,
    details: dict,
) -> None:
    db.add(
        AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
        )
    )


def get_admin_dashboard(db: Session) -> dict:
    role_counts = dict(
        db.execute(
            select(Role.name, func.count(User.id))
            .join(User, User.role_id == Role.id)
            .group_by(Role.name)
        ).all()
    )
    return {
        "users_total": sum(role_counts.values()),
        "candidates_total": role_counts.get("CANDIDATE", 0),
        "recruiters_total": role_counts.get("RECRUITER", 0),
        "active_users": db.scalar(
            select(func.count(User.id)).where(User.is_active.is_(True))
        )
        or 0,
        "pending_companies": db.scalar(
            select(func.count(Company.id)).where(
                Company.verification_status == "PENDING"
            )
        )
        or 0,
        "pending_jobs": db.scalar(
            select(func.count(Job.id)).where(Job.status == "PENDING_APPROVAL")
        )
        or 0,
        "applications_total": db.scalar(select(func.count(Application.id))) or 0,
        "pending_reviews": db.scalar(
            select(func.count(Review.id)).where(
                Review.moderation_status == "PENDING"
            )
        )
        or 0,
        "pending_interview_experiences": db.scalar(
            select(func.count(InterviewExperience.id)).where(
                InterviewExperience.moderation_status == "PENDING"
            )
        )
        or 0,
    }


def list_admin_users(
    db: Session,
    role_name: str | None,
    is_active: bool | None,
    limit: int,
    offset: int,
) -> list[dict]:
    statement = (
        select(User, Role.name)
        .join(Role, Role.id == User.role_id)
        .order_by(User.created_at.desc(), User.id.desc())
        .limit(limit)
        .offset(offset)
    )
    if role_name is not None:
        statement = statement.where(Role.name == role_name)
    if is_active is not None:
        statement = statement.where(User.is_active.is_(is_active))

    return [
        {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role_name": role_name_value,
            "is_active": user.is_active,
            "is_email_verified": user.is_email_verified,
            "created_at": user.created_at,
        }
        for user, role_name_value in db.execute(statement)
    ]


def set_user_active_status(
    db: Session,
    admin_id: int,
    target_user_id: int,
    is_active: bool,
) -> dict:
    target = db.get(User, target_user_id)
    if target is None:
        raise ResourceNotFoundException("User was not found.")
    if target.id == admin_id and not is_active:
        raise BusinessValidationException(
            "You cannot deactivate your own administrator account."
        )

    role = db.get(Role, target.role_id)
    if role is None:
        raise ResourceNotFoundException("User role was not found.")
    if role.name == "ADMIN" and target.is_active and not is_active:
        active_admins = db.scalar(
            select(func.count(User.id))
            .join(Role, Role.id == User.role_id)
            .where(
                Role.name == "ADMIN",
                User.is_active.is_(True),
            )
        )
        if active_admins <= 1:
            raise BusinessValidationException(
                "The last active administrator cannot be deactivated."
            )

    if target.is_active != is_active:
        previous_status = target.is_active
        target.is_active = is_active
        target.updated_at = datetime.now(UTC)
        _record_admin_action(
            db,
            admin_id,
            "USER_ACTIVATED" if is_active else "USER_DEACTIVATED",
            "USER",
            target.id,
            {"previous_is_active": previous_status, "is_active": is_active},
        )
        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

    return {
        "id": target.id,
        "full_name": target.full_name,
        "email": target.email,
        "role_name": role.name,
        "is_active": target.is_active,
        "is_email_verified": target.is_email_verified,
        "created_at": target.created_at,
    }


def list_companies_for_review(
    db: Session,
    verification_status: str,
    limit: int,
) -> list[Company]:
    return list(
        db.scalars(
            select(Company)
            .where(Company.verification_status == verification_status)
            .order_by(Company.created_at.asc())
            .limit(limit)
        )
    )


def moderate_company(
    db: Session,
    admin_id: int,
    company_id: int,
    verification_status: str,
    reason: str | None,
) -> Company:
    company = db.get(Company, company_id)
    if company is None:
        raise ResourceNotFoundException("Company was not found.")
    if verification_status == "REJECTED" and not reason:
        raise BusinessValidationException(
            "A reason is required when rejecting a company."
        )
    if company.verification_status == verification_status:
        raise ResourceConflictException(
            "The company already has this verification status."
        )

    previous_status = company.verification_status
    now = datetime.now(UTC)
    company.verification_status = verification_status
    company.verification_reviewed_by = admin_id
    company.verification_reviewed_at = now
    company.verification_reason = reason
    company.updated_at = now
    _record_admin_action(
        db,
        admin_id,
        f"COMPANY_{verification_status}",
        "COMPANY",
        company.id,
        {
            "previous_status": previous_status,
            "verification_status": verification_status,
            "reason": reason,
        },
    )

    members = db.scalars(
        select(RecruiterProfile.user_id)
        .join(CompanyMember, CompanyMember.recruiter_id == RecruiterProfile.id)
        .where(
            CompanyMember.company_id == company.id,
            CompanyMember.membership_status == "ACTIVE",
        )
        .distinct()
    )
    for member_user_id in members:
        create_notification(
            db,
            user_id=member_user_id,
            title="Company verification updated",
            message=(
                f"{company.company_name} has been "
                f"{verification_status.lower()}."
            ),
            notification_type="COMPANY_VERIFICATION_UPDATED",
        )

    try:
        db.commit()
        db.refresh(company)
    except Exception:
        db.rollback()
        raise
    return company


def list_reviews_for_moderation(
    db: Session,
    moderation_status: str,
    limit: int,
) -> list[Review]:
    return list(
        db.scalars(
            select(Review)
            .where(Review.moderation_status == moderation_status)
            .order_by(Review.created_at.asc())
            .limit(limit)
        )
    )


def moderate_review(
    db: Session,
    admin_id: int,
    review_id: int,
    moderation_status: str,
    reason: str | None,
) -> Review:
    review = db.get(Review, review_id)
    if review is None:
        raise ResourceNotFoundException("Review was not found.")
    if moderation_status == "REJECTED" and not reason:
        raise BusinessValidationException(
            "A reason is required when rejecting a review."
        )
    if review.moderation_status != "PENDING":
        raise ResourceConflictException("Only pending reviews can be moderated.")

    now = datetime.now(UTC)
    review.moderation_status = moderation_status
    review.moderated_by = admin_id
    review.moderated_at = now
    review.moderation_reason = reason
    _record_admin_action(
        db,
        admin_id,
        f"REVIEW_{moderation_status}",
        "REVIEW",
        review.id,
        {"moderation_status": moderation_status, "reason": reason},
    )

    profile = db.get(CandidateProfile, review.candidate_id)
    if profile is not None:
        create_notification(
            db,
            user_id=profile.user_id,
            title="Company review moderated",
            message=f"Your company review was {moderation_status.lower()}.",
            notification_type="REVIEW_MODERATED",
        )
    try:
        db.commit()
        db.refresh(review)
    except Exception:
        db.rollback()
        raise
    return review


def list_interview_experiences_for_moderation(
    db: Session,
    moderation_status: str,
    limit: int,
) -> list[InterviewExperience]:
    return list(
        db.scalars(
            select(InterviewExperience)
            .where(InterviewExperience.moderation_status == moderation_status)
            .order_by(InterviewExperience.submitted_at.asc())
            .limit(limit)
        )
    )


def moderate_interview_experience(
    db: Session,
    admin_id: int,
    experience_id: int,
    moderation_status: str,
    reason: str | None,
) -> InterviewExperience:
    experience = db.get(InterviewExperience, experience_id)
    if experience is None:
        raise ResourceNotFoundException("Interview experience was not found.")
    if moderation_status == "REJECTED" and not reason:
        raise BusinessValidationException(
            "A reason is required when rejecting interview experience."
        )
    if experience.moderation_status != "PENDING":
        raise ResourceConflictException(
            "Only pending interview experiences can be moderated."
        )

    now = datetime.now(UTC)
    experience.moderation_status = moderation_status
    experience.moderated_by = admin_id
    experience.moderated_at = now
    experience.moderation_reason = reason
    _record_admin_action(
        db,
        admin_id,
        f"INTERVIEW_EXPERIENCE_{moderation_status}",
        "INTERVIEW_EXPERIENCE",
        experience.id,
        {"moderation_status": moderation_status, "reason": reason},
    )

    interview = db.get(Interview, experience.interview_id)
    if interview is not None:
        application = db.get(Application, interview.application_id)
        candidate = (
            db.get(CandidateProfile, application.candidate_id)
            if application is not None
            else None
        )
        if candidate is not None:
            create_notification(
                db,
                user_id=candidate.user_id,
                title="Interview experience moderated",
                message=(
                    "Your interview experience was "
                    f"{moderation_status.lower()}."
                ),
                notification_type="INTERVIEW_EXPERIENCE_MODERATED",
                interview_id=interview.id,
            )

    try:
        db.commit()
        db.refresh(experience)
    except Exception:
        db.rollback()
        raise
    return experience
