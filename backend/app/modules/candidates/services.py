"""
Candidate profile and resume business logic.
"""

import logging
import secrets
from datetime import UTC, datetime
from pathlib import Path

from fastapi import UploadFile
from pydantic import HttpUrl
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import (
    BusinessValidationException,
    ResourceNotFoundException,
)
from app.modules.candidates.models import CandidateProfile, Resume

logger = logging.getLogger(__name__)

ALLOWED_RESUME_TYPES = {
    "application/pdf": ".pdf",
    "application/msword": ".doc",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
}


def get_candidate_profile(db: Session, user_id: int) -> CandidateProfile:
    profile = db.scalar(
        select(CandidateProfile).where(CandidateProfile.user_id == user_id)
    )
    if profile is None:
        raise ResourceNotFoundException("Candidate profile was not found.")
    return profile


def update_candidate_profile(
    db: Session,
    user_id: int,
    update_data: dict,
) -> CandidateProfile:
    profile = get_candidate_profile(db, user_id)

    for field_name, value in update_data.items():
        if isinstance(value, HttpUrl):
            value = str(value)
        setattr(profile, field_name, value)

    profile.updated_at = datetime.now(UTC)

    try:
        db.commit()
        db.refresh(profile)
    except Exception:
        db.rollback()
        raise

    return profile


def _storage_root() -> Path:
    root = Path(settings.resume_storage_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _safe_storage_path(mime_type: str) -> tuple[Path, str]:
    extension = ALLOWED_RESUME_TYPES.get(mime_type)
    if extension is None:
        raise BusinessValidationException(
            "Resume file type is not supported. Upload PDF, DOC or DOCX."
        )

    stored_name = f"{secrets.token_hex(16)}{extension}"
    return _storage_root() / stored_name, stored_name


async def upload_resume(
    db: Session,
    user_id: int,
    upload: UploadFile,
) -> Resume:
    profile = get_candidate_profile(db, user_id)

    if upload.content_type not in ALLOWED_RESUME_TYPES:
        raise BusinessValidationException(
            "Resume file type is not supported. Upload PDF, DOC or DOCX."
        )

    max_size = settings.resume_max_file_size_mb * 1024 * 1024
    content = await upload.read(max_size + 1)

    if not content:
        raise BusinessValidationException("Resume file cannot be empty.")
    if len(content) > max_size:
        raise BusinessValidationException(
            f"Resume file exceeds the {settings.resume_max_file_size_mb} MB limit."
        )

    safe_name = Path(upload.filename or "resume").name
    storage_path, stored_name = _safe_storage_path(upload.content_type)
    is_default = db.scalar(
        select(Resume.id)
        .where(Resume.candidate_id == profile.id)
        .limit(1)
    ) is None

    try:
        storage_path.write_bytes(content)
    except OSError as exc:
        logger.exception("Unable to store uploaded resume.")
        raise BusinessValidationException(
            "Resume file could not be stored."
        ) from exc

    resume = Resume(
        candidate_id=profile.id,
        file_name=safe_name,
        storage_path=stored_name,
        mime_type=upload.content_type,
        file_size=len(content),
        is_default=is_default,
    )

    try:
        db.add(resume)
        db.commit()
        db.refresh(resume)
    except Exception:
        db.rollback()
        storage_path.unlink(missing_ok=True)
        raise

    return resume


def list_resumes(db: Session, user_id: int) -> list[Resume]:
    profile = get_candidate_profile(db, user_id)
    return list(
        db.scalars(
            select(Resume)
            .where(Resume.candidate_id == profile.id)
            .order_by(Resume.is_default.desc(), Resume.uploaded_at.desc())
        )
    )


def get_resume(db: Session, user_id: int, resume_id: int) -> Resume:
    profile = get_candidate_profile(db, user_id)
    resume = db.scalar(
        select(Resume).where(
            Resume.id == resume_id,
            Resume.candidate_id == profile.id,
        )
    )
    if resume is None:
        raise ResourceNotFoundException("Resume was not found.")
    return resume


def set_default_resume(db: Session, user_id: int, resume_id: int) -> Resume:
    resume = get_resume(db, user_id, resume_id)

    try:
        db.execute(
            update(Resume)
            .where(Resume.candidate_id == resume.candidate_id)
            .values(is_default=False)
        )
        resume.is_default = True
        db.commit()
        db.refresh(resume)
    except IntegrityError as exc:
        db.rollback()
        raise BusinessValidationException(
            "Unable to set the default resume."
        ) from exc
    except Exception:
        db.rollback()
        raise

    return resume


def delete_resume(db: Session, user_id: int, resume_id: int) -> None:
    resume = get_resume(db, user_id, resume_id)
    storage_path = _storage_root() / resume.storage_path
    was_default = resume.is_default

    try:
        db.delete(resume)
        db.flush()

        if was_default:
            replacement = db.scalar(
                select(Resume)
                .where(Resume.candidate_id == resume.candidate_id)
                .order_by(Resume.uploaded_at.desc())
                .limit(1)
            )
            if replacement is not None:
                replacement.is_default = True

        db.commit()
    except Exception:
        db.rollback()
        raise

    try:
        storage_path.unlink(missing_ok=True)
    except OSError:
        logger.exception("Resume database record deleted but file cleanup failed.")


def resume_file_path(resume: Resume) -> Path:
    path = (_storage_root() / resume.storage_path).resolve()
    root = _storage_root()

    if path.parent != root:
        raise ResourceNotFoundException("Resume file was not found.")
    if not path.is_file():
        raise ResourceNotFoundException("Resume file was not found.")

    return path
