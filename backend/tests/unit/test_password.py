
"""
JobConnect - Password Utility Unit Tests

Purpose:
    Verify secure password hashing and verification.
"""

from app.modules.auth.utils.password import (
    hash_password,
    verify_password,
)


def test_password_hash_is_generated():
    password = "JobConnect-Test-Password-123!"

    hashed_password = hash_password(password)

    assert isinstance(hashed_password, str)
    assert hashed_password
    assert hashed_password != password


def test_same_password_generates_different_hashes():
    password = "JobConnect-Test-Password-123!"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash


def test_correct_password_is_verified():
    password = "JobConnect-Test-Password-123!"

    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_incorrect_password_is_rejected():
    hashed_password = hash_password(
        "JobConnect-Test-Password-123!"
    )

    assert verify_password(
        "Wrong-Password",
        hashed_password,
    ) is False


def test_plaintext_password_is_not_stored_in_hash():
    password = "JobConnect-Test-Password-123!"

    hashed_password = hash_password(password)

    assert password not in hashed_password
