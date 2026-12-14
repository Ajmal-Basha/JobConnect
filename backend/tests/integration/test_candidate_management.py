"""
Integration tests for candidate profile and resume management.
"""

from sqlalchemy import select

from app.core.config import settings
from app.modules.auth.models import User
from app.modules.auth.utils.jwt import create_access_token
from app.modules.candidates.models import CandidateProfile, Resume


def create_candidate(db_session, seeded_roles, email="candidate@example.com"):
    user = User(
        role_id=seeded_roles["CANDIDATE"].id,
        full_name="Candidate Test",
        email=email,
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    profile = CandidateProfile(user_id=user.id)
    db_session.add(profile)
    db_session.flush()

    token = create_access_token(user_id=user.id, role="CANDIDATE")
    return user, profile, token


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_candidate_profile_get_and_update(
    client,
    db_session,
    seeded_roles,
):
    _, _, token = create_candidate(db_session, seeded_roles)

    get_response = client.get(
        "/api/v1/candidates/me/profile",
        headers=auth_headers(token),
    )
    assert get_response.status_code == 200
    assert get_response.json()["data"]["total_experience"] == "0.0"

    update_response = client.put(
        "/api/v1/candidates/me/profile",
        headers=auth_headers(token),
        json={
            "headline": "Backend Developer",
            "location": "Chennai",
            "bio": "Building reliable APIs.",
            "linkedin_url": "https://linkedin.com/in/example",
            "total_experience": "4.5",
        },
    )

    assert update_response.status_code == 200
    data = update_response.json()["data"]
    assert data["headline"] == "Backend Developer"
    assert data["location"] == "Chennai"
    assert data["total_experience"] == "4.5"
    assert data["linkedin_url"] == "https://linkedin.com/in/example"


def test_candidate_profile_rejects_invalid_data(
    client,
    db_session,
    seeded_roles,
):
    _, _, token = create_candidate(db_session, seeded_roles)

    response = client.put(
        "/api/v1/candidates/me/profile",
        headers=auth_headers(token),
        json={
            "linkedin_url": "not-a-url",
            "total_experience": "-1",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_resume_upload_list_default_download_and_delete(
    client,
    db_session,
    seeded_roles,
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(settings, "resume_storage_dir", tmp_path)
    _, profile, token = create_candidate(db_session, seeded_roles)

    upload_response = client.post(
        "/api/v1/candidates/me/resumes",
        headers=auth_headers(token),
        files={
            "file": (
                "candidate-resume.pdf",
                b"%PDF-1.4 test resume",
                "application/pdf",
            )
        },
    )

    assert upload_response.status_code == 201
    uploaded = upload_response.json()["data"]
    assert uploaded["file_name"] == "candidate-resume.pdf"
    assert uploaded["is_default"] is True

    second_upload = client.post(
        "/api/v1/candidates/me/resumes",
        headers=auth_headers(token),
        files={
            "file": (
                "candidate-resume.docx",
                b"test docx content",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert second_upload.status_code == 201
    second_resume = second_upload.json()["data"]
    assert second_resume["is_default"] is False

    list_response = client.get(
        "/api/v1/candidates/me/resumes",
        headers=auth_headers(token),
    )
    assert list_response.status_code == 200
    assert len(list_response.json()["data"]) == 2

    default_response = client.patch(
        f"/api/v1/candidates/me/resumes/{second_resume['id']}/default",
        headers=auth_headers(token),
    )
    assert default_response.status_code == 200
    assert default_response.json()["data"]["is_default"] is True

    download_response = client.get(
        f"/api/v1/candidates/me/resumes/{second_resume['id']}/download",
        headers=auth_headers(token),
    )
    assert download_response.status_code == 200
    assert download_response.content == b"test docx content"

    delete_response = client.delete(
        f"/api/v1/candidates/me/resumes/{second_resume['id']}",
        headers=auth_headers(token),
    )
    assert delete_response.status_code == 200

    remaining = db_session.scalar(
        select(Resume).where(Resume.candidate_id == profile.id)
    )
    assert remaining is not None
    assert remaining.is_default is True


def test_resume_rejects_unsupported_file(
    client,
    db_session,
    seeded_roles,
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(settings, "resume_storage_dir", tmp_path)
    _, _, token = create_candidate(db_session, seeded_roles)

    response = client.post(
        "/api/v1/candidates/me/resumes",
        headers=auth_headers(token),
        files={
            "file": (
                "resume.txt",
                b"plain text",
                "text/plain",
            )
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "BUSINESS_VALIDATION_ERROR"
