"""Create the first JobConnect administrator from a trusted local shell."""

import getpass
import re

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.modules.auth.models import Role, User
from app.modules.auth.utils.password import hash_password


def create_admin_account(
    db: Session,
    full_name: str,
    email: str,
    password: str,
) -> User:
    try:
        normalized_email = str(
            TypeAdapter(EmailStr).validate_python(email.strip().lower())
        )
    except ValidationError as exc:
        raise ValueError("A valid administrator email address is required.") from exc
    if len(full_name.strip()) < 2:
        raise ValueError("Full name must contain at least two characters.")
    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")
    if not (
        re.search(r"[A-Z]", password)
        and re.search(r"[a-z]", password)
        and re.search(r"\d", password)
        and re.search(r"[^A-Za-z0-9]", password)
    ):
        raise ValueError(
            "Password must include uppercase, lowercase, numeric, "
            "and special characters."
        )

    existing_user = db.scalar(
        select(User).where(func.lower(User.email) == normalized_email)
    )
    if existing_user is not None:
        raise ValueError(
            "An account with this email already exists; no account was changed."
        )

    admin_role = db.scalar(select(Role).where(Role.name == "ADMIN"))
    if admin_role is None:
        raise ValueError("ADMIN role is missing. Run the database seed command.")

    user = User(
        role_id=admin_role.id,
        full_name=full_name.strip(),
        email=normalized_email,
        password_hash=hash_password(password),
        is_email_verified=True,
        is_active=True,
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("Unable to create administrator account.") from exc
    except Exception:
        db.rollback()
        raise
    return user


def main() -> None:
    full_name = input("Administrator full name: ").strip()
    email = input("Administrator email: ").strip()
    password = getpass.getpass("Administrator password: ")
    password_confirmation = getpass.getpass("Confirm password: ")
    if password != password_confirmation:
        raise ValueError("Passwords do not match.")

    with SessionLocal() as db:
        user = create_admin_account(db, full_name, email, password)

    print(f"Administrator account created for {user.email}.")


if __name__ == "__main__":
    main()
