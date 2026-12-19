from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    AuthorizationException,
    BusinessValidationException,
    ResourceNotFoundException,
)
from app.modules.audit_logs.models import AuditLog
from app.modules.companies.models import (
    Company,
    CompanyMember,
    JobCategory,
    RecruiterProfile,
    Skill,
)
from app.modules.jobs.models import Job, JobSkill
from app.modules.notifications.services import create_notification

VALID_EMPLOYMENT_TYPES = {"FULL_TIME", "PART_TIME", "CONTRACT", "INTERNSHIP", "TEMPORARY"}
VALID_WORK_MODES = {"ON_SITE", "REMOTE", "HYBRID"}


def _validate_job_data(data: dict) -> None:
    experience_min = data.get("experience_min")
    experience_max = data.get("experience_max")
    if (
        experience_min is not None
        and experience_max is not None
        and Decimal(str(experience_min)) > Decimal(str(experience_max))
    ):
        raise BusinessValidationException(
            "Minimum experience cannot exceed maximum experience."
        )

    salary_min = data.get("salary_min")
    salary_max = data.get("salary_max")
    if (
        salary_min is not None
        and salary_max is not None
        and Decimal(str(salary_min)) > Decimal(str(salary_max))
    ):
        raise BusinessValidationException(
            "Minimum salary cannot exceed maximum salary."
        )

    deadline = data.get("application_deadline")
    if deadline is not None and deadline < date.today():
        raise BusinessValidationException(
            "Application deadline cannot be in the past."
        )


def _recruiter_profile(db: Session, user_id: int) -> RecruiterProfile:
    profile = db.scalar(
        select(RecruiterProfile).where(RecruiterProfile.user_id == user_id)
    )
    if profile is None:
        raise ResourceNotFoundException("Recruiter profile was not found.")
    return profile


def _require_company_manager(
    db: Session,
    company_id: int,
    recruiter_id: int,
) -> None:
    membership = db.scalar(
        select(CompanyMember).where(
            CompanyMember.company_id == company_id,
            CompanyMember.recruiter_id == recruiter_id,
            CompanyMember.membership_status == "ACTIVE",
        )
    )
    if membership is None or membership.company_role not in {"OWNER", "ADMIN", "MEMBER"}:
        raise AuthorizationException(
            "You must be an active member of this company."
        )


def _validate_category(db: Session, category_id: int) -> JobCategory:
    category = db.get(JobCategory, category_id)
    if category is None or not category.is_active:
        raise ResourceNotFoundException("Active job category was not found.")
    return category


def _replace_job_skills(
    db: Session,
    job: Job,
    skill_requests: list[dict],
) -> None:
    db.query(JobSkill).filter(JobSkill.job_id == job.id).delete()

    seen: set[int] = set()
    for skill_request in skill_requests:
        skill_id = skill_request["skill_id"]
        if skill_id in seen:
            raise BusinessValidationException(
                "A job cannot contain duplicate skills."
            )
        seen.add(skill_id)

        if db.get(Skill, skill_id) is None:
            raise ResourceNotFoundException("One or more job skills were not found.")

        db.add(
            JobSkill(
                job_id=job.id,
                skill_id=skill_id,
                is_mandatory=skill_request.get("is_mandatory", True),
            )
        )


def list_categories(db: Session) -> list[JobCategory]:
    return list(
        db.scalars(
            select(JobCategory)
            .where(JobCategory.is_active.is_(True))
            .order_by(JobCategory.name)
        )
    )


def list_skills(db: Session) -> list[Skill]:
    return list(db.scalars(select(Skill).order_by(Skill.category, Skill.name)))


def create_job(db: Session, user_id: int, create_data: dict) -> Job:
    recruiter = _recruiter_profile(db, user_id)
    _require_company_manager(db, create_data["company_id"], recruiter.id)

    company = db.get(Company, create_data["company_id"])
    if company is None:
        raise ResourceNotFoundException("Company was not found.")

    _validate_category(db, create_data["category_id"])
    _validate_job_data(create_data)

    skill_requests = create_data.pop("skills", [])
    salary_currency = create_data.pop("salary_currency", "INR")
    job = Job(
        **create_data,
        posted_by=user_id,
        status="DRAFT",
        salary_currency=salary_currency.upper(),
    )

    try:
        db.add(job)
        db.flush()
        _replace_job_skills(db, job, skill_requests)
        db.commit()
        db.refresh(job)
    except ResourceNotFoundException:
        db.rollback()
        raise
    except IntegrityError as exc:
        db.rollback()
        raise BusinessValidationException(
            "Unable to create job posting."
        ) from exc
    except Exception:
        db.rollback()
        raise
    return job


def _get_job_for_recruiter(db: Session, user_id: int, job_id: int) -> tuple[Job, RecruiterProfile]:
    job = db.get(Job, job_id)
    if job is None:
        raise ResourceNotFoundException("Job was not found.")

    recruiter = _recruiter_profile(db, user_id)
    _require_company_manager(db, job.company_id, recruiter.id)
    return job, recruiter


def list_recruiter_jobs(db: Session, user_id: int) -> list[Job]:
    recruiter = _recruiter_profile(db, user_id)
    return list(
        db.scalars(
            select(Job)
            .join(
                CompanyMember,
                CompanyMember.company_id == Job.company_id,
            )
            .where(
                CompanyMember.recruiter_id == recruiter.id,
                CompanyMember.membership_status == "ACTIVE",
            )
            .order_by(Job.updated_at.desc())
            .distinct()
        )
    )


def update_job(
    db: Session,
    user_id: int,
    job_id: int,
    update_data: dict,
) -> Job:
    job, _ = _get_job_for_recruiter(db, user_id, job_id)
    if job.status not in {"DRAFT", "REJECTED"}:
        raise BusinessValidationException(
            "Only draft or rejected jobs can be edited."
        )

    data = dict(update_data)
    if "category_id" in data:
        _validate_category(db, data["category_id"])

    combined = {
        "experience_min": data.get("experience_min", job.experience_min),
        "experience_max": data.get("experience_max", job.experience_max),
        "salary_min": data.get("salary_min", job.salary_min),
        "salary_max": data.get("salary_max", job.salary_max),
        "application_deadline": data.get("application_deadline", job.application_deadline),
    }
    _validate_job_data(combined)

    skill_requests = data.pop("skills", None)
    for field_name, value in data.items():
        if field_name == "salary_currency" and value is not None:
            value = value.upper()
        setattr(job, field_name, value)

    job.updated_at = datetime.now(UTC)

    try:
        if skill_requests is not None:
            _replace_job_skills(db, job, skill_requests)
        db.commit()
        db.refresh(job)
    except ResourceNotFoundException:
        db.rollback()
        raise
    except IntegrityError as exc:
        db.rollback()
        raise BusinessValidationException("Unable to update job posting.") from exc
    except Exception:
        db.rollback()
        raise
    return job


def submit_job(db: Session, user_id: int, job_id: int) -> Job:
    job, _ = _get_job_for_recruiter(db, user_id, job_id)
    if job.status not in {"DRAFT", "REJECTED"}:
        raise BusinessValidationException(
            "Only draft or rejected jobs can be submitted for approval."
        )
    job.status = "PENDING_APPROVAL"
    job.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(job)
    return job


def close_job(db: Session, user_id: int, job_id: int) -> Job:
    job, _ = _get_job_for_recruiter(db, user_id, job_id)
    if job.status not in {"PUBLISHED", "PENDING_APPROVAL"}:
        raise BusinessValidationException(
            "Only published or pending jobs can be closed."
        )
    job.status = "CLOSED"
    job.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(job)
    return job


def approve_or_reject_job(
    db: Session,
    user_id: int,
    job_id: int,
    approved: bool,
) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise ResourceNotFoundException("Job was not found.")
    if job.status != "PENDING_APPROVAL":
        raise BusinessValidationException(
            "Only pending jobs can be approved or rejected."
        )

    now = datetime.now(UTC)
    if approved:
        company = db.get(Company, job.company_id)
        if company is None or company.verification_status != "VERIFIED":
            raise BusinessValidationException(
                "The company must be verified before jobs can be published."
            )
        job.status = "PUBLISHED"
        job.approved_by = user_id
        job.approved_at = now
    else:
        job.status = "REJECTED"
        job.approved_by = user_id
        job.approved_at = now

    job.updated_at = now
    db.add(
        AuditLog(
            user_id=user_id,
            action="JOB_APPROVED" if approved else "JOB_REJECTED",
            entity_type="JOB",
            entity_id=job.id,
            details={"approved": approved},
        )
    )
    recruiter_user_ids = db.scalars(
        select(RecruiterProfile.user_id)
        .join(CompanyMember, CompanyMember.recruiter_id == RecruiterProfile.id)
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
            title="Job posting reviewed",
            message=(
                f"Your job posting '{job.title}' was "
                f"{'approved' if approved else 'rejected'}."
            ),
            notification_type="JOB_APPROVED" if approved else "JOB_REJECTED",
            job_id=job.id,
        )
    db.commit()
    db.refresh(job)
    return job


def list_pending_jobs(db: Session) -> list[Job]:
    return list(
        db.scalars(
            select(Job)
            .where(Job.status == "PENDING_APPROVAL")
            .order_by(Job.created_at)
        )
    )


def search_jobs(
    db: Session,
    keyword: str | None = None,
    location: str | None = None,
    category_id: int | None = None,
    employment_type: str | None = None,
    work_mode: str | None = None,
) -> list[Job]:
    statement = select(Job).where(Job.status == "PUBLISHED")

    if keyword:
        pattern = f"%{keyword.strip()}%"
        statement = statement.where(
            Job.title.ilike(pattern) | Job.description.ilike(pattern)
        )
    if location:
        statement = statement.where(Job.location.ilike(f"%{location.strip()}%"))
    if category_id is not None:
        statement = statement.where(Job.category_id == category_id)
    if employment_type:
        statement = statement.where(Job.employment_type == employment_type)
    if work_mode:
        statement = statement.where(Job.work_mode == work_mode)

    statement = statement.order_by(Job.approved_at.desc(), Job.created_at.desc())
    return list(db.scalars(statement))


def get_published_job(db: Session, job_id: int) -> Job:
    job = db.get(Job, job_id)
    if job is None or job.status != "PUBLISHED":
        raise ResourceNotFoundException("Published job was not found.")
    return job
