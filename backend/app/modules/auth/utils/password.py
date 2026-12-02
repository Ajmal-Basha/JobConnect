
"""
JobConnect - Password Security Utilities

Purpose:
    Provide secure password hashing and verification.

Responsibilities:
    1. Hash plaintext passwords using Argon2.
    2. Verify passwords against previously stored hashes.
    3. Keep plaintext passwords out of database storage.
"""

from pwdlib import PasswordHash


# Initialize the recommended password hashing configuration.
#
# pwdlib's recommended configuration uses Argon2.
# The hasher is initialized once and reused.
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Generate a secure Argon2 hash for a plaintext password.

    Args:
        password: The original plaintext password.

    Returns:
        A secure password hash suitable for database storage.
    """

    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verify a plaintext password against a stored password hash.

    Args:
        plain_password: The password supplied during login.
        hashed_password: The previously stored password hash.

    Returns:
        True if the password matches; otherwise, False.
    """

    return password_hasher.verify(
        plain_password,
        hashed_password,
    )
