from datetime import UTC, datetime

from pydantic import HttpUrl
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    AuthorizationException,
    BusinessValidationException,
    ResourceConflictException,
    ResourceNotFoundException,
)
from app.modules.companies.models import (
    Company,
    CompanyMember,
    RecruiterProfile,
)


def get_recruiter_profile(db: Session, user_id: int) -> RecruiterProfile:
    profile = db.scalar(
        select(RecruiterProfile).where(RecruiterProfile.user_id == user_id)
    )
    if profile is None:
        raise ResourceNotFoundException("Recruiter profile was not found.")
    return profile


def update_recruiter_profile(
    db: Session,
    user_id: int,
    update_data: dict,
) -> RecruiterProfile:
    profile = get_recruiter_profile(db, user_id)

    for field_name, value in update_data.items():
        setattr(profile, field_name, value)

    try:
        db.commit()
        db.refresh(profile)
    except Exception:
        db.rollback()
        raise
    return profile


def _active_membership(
    db: Session,
    company_id: int,
    recruiter_id: int,
) -> CompanyMember | None:
    return db.scalar(
        select(CompanyMember).where(
            CompanyMember.company_id == company_id,
            CompanyMember.recruiter_id == recruiter_id,
            CompanyMember.membership_status == "ACTIVE",
        )
    )


def _require_company_manager(
    db: Session,
    company_id: int,
    recruiter_id: int,
) -> CompanyMember:
    membership = _active_membership(db, company_id, recruiter_id)
    if membership is None or membership.company_role not in {"OWNER", "ADMIN"}:
        raise AuthorizationException(
            "You must be an active owner or administrator of this company."
        )
    return membership


def _normalize_update_data(update_data: dict) -> dict:
    normalized = {}
    for field_name, value in update_data.items():
        normalized[field_name] = str(value) if isinstance(value, HttpUrl) else value
    return normalized


def create_company(
    db: Session,
    user_id: int,
    create_data: dict,
) -> Company:
    recruiter = get_recruiter_profile(db, user_id)
    data = _normalize_update_data(create_data)

    company = Company(
        **data,
        verification_status="PENDING",
    )

    try:
        db.add(company)
        db.flush()

        db.add(
            CompanyMember(
                company_id=company.id,
                recruiter_id=recruiter.id,
                company_role="OWNER",
                membership_status="ACTIVE",
                joined_at=datetime.now(UTC),
            )
        )
        db.commit()
        db.refresh(company)
    except IntegrityError as exc:
        db.rollback()
        raise ResourceConflictException(
            "A company with the supplied details already exists."
        ) from exc
    except Exception:
        db.rollback()
        raise
    return company


def list_recruiter_companies(db: Session, user_id: int) -> list[Company]:
    recruiter = get_recruiter_profile(db, user_id)
    return list(
        db.scalars(
            select(Company)
            .join(
                CompanyMember,
                CompanyMember.company_id == Company.id,
            )
            .where(
                CompanyMember.recruiter_id == recruiter.id,
                CompanyMember.membership_status == "ACTIVE",
            )
            .order_by(Company.updated_at.desc())
        )
    )


def get_recruiter_company(
    db: Session,
    user_id: int,
    company_id: int,
) -> Company:
    recruiter = get_recruiter_profile(db, user_id)
    company = db.get(Company, company_id)
    if company is None:
        raise ResourceNotFoundException("Company was not found.")
    if _active_membership(db, company_id, recruiter.id) is None:
        raise AuthorizationException(
            "You must be an active member of this company."
        )
    return company


def update_company(
    db: Session,
    user_id: int,
    company_id: int,
    update_data: dict,
) -> Company:
    recruiter = get_recruiter_profile(db, user_id)
    company = db.get(Company, company_id)
    if company is None:
        raise ResourceNotFoundException("Company was not found.")

    _require_company_manager(db, company_id, recruiter.id)

    for field_name, value in _normalize_update_data(update_data).items():
        setattr(company, field_name, value)
    company.updated_at = datetime.now(UTC)

    try:
        db.commit()
        db.refresh(company)
    except Exception:
        db.rollback()
        raise
    return company


def list_company_members(
    db: Session,
    user_id: int,
    company_id: int,
) -> list[CompanyMember]:
    recruiter = get_recruiter_profile(db, user_id)
    company = db.get(Company, company_id)
    if company is None:
        raise ResourceNotFoundException("Company was not found.")
    if _active_membership(db, company_id, recruiter.id) is None:
        raise AuthorizationException(
            "You must be an active member of this company."
        )

    return list(
        db.scalars(
            select(CompanyMember)
            .where(
                CompanyMember.company_id == company_id,
                CompanyMember.membership_status == "ACTIVE",
            )
            .order_by(CompanyMember.joined_at.desc())
        )
    )


def add_company_member(
    db: Session,
    user_id: int,
    company_id: int,
    recruiter_profile_id: int,
    company_role: str,
) -> CompanyMember:
    recruiter = get_recruiter_profile(db, user_id)
    company = db.get(Company, company_id)
    if company is None:
        raise ResourceNotFoundException("Company was not found.")

    _require_company_manager(db, company_id, recruiter.id)

    target = db.get(RecruiterProfile, recruiter_profile_id)
    if target is None:
        raise ResourceNotFoundException("Recruiter profile was not found.")

    existing = db.scalar(
        select(CompanyMember).where(
            CompanyMember.company_id == company_id,
            CompanyMember.recruiter_id == target.id,
        )
    )
    if existing is not None:
        if existing.membership_status == "ACTIVE":
            raise ResourceConflictException(
                "This recruiter is already an active company member."
            )
        existing.membership_status = "ACTIVE"
        existing.company_role = company_role
        existing.joined_at = datetime.now(UTC)
        member = existing
    else:
        member = CompanyMember(
            company_id=company_id,
            recruiter_id=target.id,
            company_role=company_role,
            membership_status="ACTIVE",
            joined_at=datetime.now(UTC),
        )
        db.add(member)

    try:
        db.commit()
        db.refresh(member)
    except IntegrityError as exc:
        db.rollback()
        raise BusinessValidationException(
            "Unable to add recruiter to company."
        ) from exc
    except Exception:
        db.rollback()
        raise
    return member


def remove_company_member(
    db: Session,
    user_id: int,
    company_id: int,
    member_id: int,
) -> None:
    recruiter = get_recruiter_profile(db, user_id)
    company = db.get(Company, company_id)
    if company is None:
        raise ResourceNotFoundException("Company was not found.")

    _require_company_manager(db, company_id, recruiter.id)

    member = db.get(CompanyMember, member_id)
    if (
        member is None
        or member.company_id != company_id
        or member.membership_status != "ACTIVE"
    ):
        raise ResourceNotFoundException("Company membership was not found.")
    if member.company_role == "OWNER":
        raise BusinessValidationException(
            "The company owner membership cannot be removed."
        )

    try:
        db.delete(member)
        db.commit()
    except Exception:
        db.rollback()
        raise
