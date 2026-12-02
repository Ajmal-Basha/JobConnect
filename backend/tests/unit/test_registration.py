
"""
JobConnect - User Registration Service Tests

Purpose:
    Verify candidate and recruiter registration business logic.

Test coverage:
    1. Successful candidate registration.
    2. Successful recruiter registration.
    3. Duplicate email rejection.
    4. Case-insensitive duplicate email rejection.
    5. Duplicate phone rejection.
    6. Missing role rejection.
    7. Password hashing verification.
    8. Transaction rollback when profile creation fails.
"""

import pytest
from sqlalchemy import func, select

from app.core.exceptions import (
    ResourceConflictException,
    ResourceNotFoundException,
)
from app.modules.auth.models import User
from app.modules.auth.schemas.auth import RegisterRequest
from app.modules.auth.services.registration import register_user
from app.modules.auth.utils.password import verify_password
from app.modules.candidates.models import CandidateProfile
from app.modules.companies.models import RecruiterProfile


VALID_PASSWORD = "StrongPassword123!"


def create_registration_data(
    *,
    full_name="Test User",
    email="test@example.com",
    phone=None,
    role="CANDIDATE",
):
    """Create validated registration request data."""

    return RegisterRequest(
        full_name=full_name,
        email=email,
        phone=phone,
        password=VALID_PASSWORD,
        role=role,
    )


def test_candidate_registration(db_session, seeded_roles):
    """Candidate registration should create a user and candidate profile."""

    registration_data = create_registration_data(
        full_name="Candidate User",
        email="candidate@example.com",
        role="CANDIDATE",
    )

    user = register_user(db_session, registration_data)

    assert user.id is not None
    assert user.full_name == "Candidate User"
    assert user.email == "candidate@example.com"
    assert user.role_id == seeded_roles["CANDIDATE"].id

    profile = db_session.scalar(
        select(CandidateProfile).where(
            CandidateProfile.user_id == user.id
        )
    )

    assert profile is not None
    assert profile.user_id == user.id


def test_recruiter_registration(db_session, seeded_roles):
    """Recruiter registration should create a user and recruiter profile."""

    registration_data = create_registration_data(
        full_name="Recruiter User",
        email="recruiter@example.com",
        role="RECRUITER",
    )

    user = register_user(db_session, registration_data)

    assert user.id is not None
    assert user.full_name == "Recruiter User"
    assert user.email == "recruiter@example.com"
    assert user.role_id == seeded_roles["RECRUITER"].id

    profile = db_session.scalar(
        select(RecruiterProfile).where(
            RecruiterProfile.user_id == user.id
        )
    )

    assert profile is not None
    assert profile.user_id == user.id


def test_duplicate_email_is_rejected(db_session, seeded_roles):
    """Registration should reject an already registered email."""

    first_registration = create_registration_data(
        email="duplicate@example.com",
    )

    register_user(db_session, first_registration)

    second_registration = create_registration_data(
        email="duplicate@example.com",
    )

    with pytest.raises(ResourceConflictException):
        register_user(db_session, second_registration)


def test_case_insensitive_duplicate_email_is_rejected(
    db_session,
    seeded_roles,
):
    """Registration should reject emails regardless of letter case."""

    first_registration = create_registration_data(
        email="duplicate@example.com",
    )

    register_user(db_session, first_registration)

    second_registration = create_registration_data(
        email="DUPLICATE@EXAMPLE.COM",
    )

    with pytest.raises(ResourceConflictException):
        register_user(db_session, second_registration)


def test_duplicate_phone_is_rejected(db_session, seeded_roles):
    """Registration should reject an already registered phone number."""

    first_registration = create_registration_data(
        email="first@example.com",
        phone="+919876543210",
    )

    register_user(db_session, first_registration)

    second_registration = create_registration_data(
        email="second@example.com",
        phone="+919876543210",
    )

    with pytest.raises(ResourceConflictException):
        register_user(db_session, second_registration)


def test_missing_role_is_rejected(db_session, seeded_roles):
    """Registration should fail if the requested role is not configured."""

    db_session.delete(seeded_roles["CANDIDATE"])
    db_session.flush()

    registration_data = create_registration_data(
        email="missing-role@example.com",
        role="CANDIDATE",
    )

    with pytest.raises(ResourceNotFoundException):
        register_user(db_session, registration_data)


def test_password_is_stored_as_hash(db_session, seeded_roles):
    """The stored password should be hashed, not plaintext."""

    registration_data = create_registration_data(
        email="password@example.com",
    )

    user = register_user(db_session, registration_data)

    assert user.password_hash != VALID_PASSWORD
    assert verify_password(
        VALID_PASSWORD,
        user.password_hash,
    )


def test_registration_rolls_back_if_profile_creation_fails(
    db_session,
    seeded_roles,
    monkeypatch,
):
    """A failed profile creation should not leave a partial user."""

    def fail_profile_creation(*args, **kwargs):
        raise RuntimeError("Simulated profile creation failure")

    monkeypatch.setattr(
        "app.modules.auth.services.registration.CandidateProfile",
        fail_profile_creation,
    )

    registration_data = create_registration_data(
        email="rollback@example.com",
        role="CANDIDATE",
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated profile creation failure",
    ):
        register_user(db_session, registration_data)

    user_count = db_session.scalar(
        select(func.count()).select_from(User).where(
            User.email == "rollback@example.com"
        )
    )

    assert user_count == 0
