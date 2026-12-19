from app.modules.auth.models import User
from app.modules.auth.utils.jwt import create_access_token
from app.modules.candidates.models import CandidateProfile, Resume
from app.modules.companies.models import (
    Company,
    CompanyMember,
    JobCategory,
    RecruiterProfile,
)
from app.modules.jobs.models import Job


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def create_candidate(db_session, seeded_roles, email):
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
    resume = Resume(
        candidate_id=profile.id,
        file_name="resume.pdf",
        storage_path="resume.pdf",
        mime_type="application/pdf",
        file_size=1024,
        is_default=True,
    )
    db_session.add(resume)
    db_session.flush()
    token = create_access_token(user_id=user.id, role="CANDIDATE")
    return profile, resume, token


def create_published_job(db_session, posted_by):
    company = Company(
        company_name="Application Labs",
        verification_status="VERIFIED",
    )
    category = JobCategory(name="Engineering", is_active=True)
    db_session.add_all([company, category])
    db_session.flush()
    job = Job(
        company_id=company.id,
        posted_by=posted_by,
        category_id=category.id,
        title="Python Developer",
        description="Build production APIs and maintain backend services.",
        employment_type="FULL_TIME",
        work_mode="REMOTE",
        location="Chennai",
        status="PUBLISHED",
    )
    db_session.add(job)
    db_session.flush()
    return job


def test_candidate_apply_duplicate_detail_withdraw_and_saved_job(
    client,
    db_session,
    seeded_roles,
):
    _profile, resume, candidate_token = create_candidate(
        db_session,
        seeded_roles,
        "application-candidate@example.com",
    )
    recruiter_user = User(
        role_id=seeded_roles["RECRUITER"].id,
        full_name="Application Recruiter",
        email="application-recruiter@example.com",
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    db_session.add(recruiter_user)
    db_session.flush()
    recruiter_profile = RecruiterProfile(user_id=recruiter_user.id)
    db_session.add(recruiter_profile)
    db_session.flush()
    recruiter_token = create_access_token(
        user_id=recruiter_user.id,
        role="RECRUITER",
    )
    job = create_published_job(db_session, recruiter_user.id)
    db_session.add(
        CompanyMember(
            company_id=job.company_id,
            recruiter_id=recruiter_profile.id,
            company_role="OWNER",
            membership_status="ACTIVE",
        )
    )

    apply_response = client.post(
        "/api/v1/applications",
        headers=auth_headers(candidate_token),
        json={
            "job_id": job.id,
            "resume_id": resume.id,
            "cover_letter": "I would like to contribute to your engineering team.",
        },
    )
    assert apply_response.status_code == 200
    application = apply_response.json()["data"]
    assert application["status"] == "SUBMITTED"
    assert application["job_title"] == "Python Developer"

    notifications_response = client.get(
        "/api/v1/notifications/me",
        headers=auth_headers(candidate_token),
    )
    assert notifications_response.status_code == 200
    assert notifications_response.json()["data"][0]["notification_type"] == (
        "APPLICATION_SUBMITTED"
    )
    recruiter_notifications = client.get(
        "/api/v1/notifications/me",
        headers=auth_headers(recruiter_token),
    )
    assert recruiter_notifications.status_code == 200
    assert (
        recruiter_notifications.json()["data"][0]["notification_type"]
        == "APPLICATION_RECEIVED"
    )

    duplicate_response = client.post(
        "/api/v1/applications",
        headers=auth_headers(candidate_token),
        json={
            "job_id": job.id,
            "resume_id": resume.id,
        },
    )
    assert duplicate_response.status_code == 409

    detail_response = client.get(
        f"/api/v1/applications/me/{application['id']}",
        headers=auth_headers(candidate_token),
    )
    assert detail_response.status_code == 200
    assert len(detail_response.json()["data"]["status_history"]) == 1

    save_response = client.post(
        f"/api/v1/saved-jobs/{job.id}",
        headers=auth_headers(candidate_token),
    )
    assert save_response.status_code == 200
    assert save_response.json()["data"]["job_title"] == "Python Developer"

    duplicate_save_response = client.post(
        f"/api/v1/saved-jobs/{job.id}",
        headers=auth_headers(candidate_token),
    )
    assert duplicate_save_response.status_code == 409

    saved_response = client.get(
        "/api/v1/saved-jobs",
        headers=auth_headers(candidate_token),
    )
    assert saved_response.status_code == 200
    assert len(saved_response.json()["data"]) == 1

    withdraw_response = client.post(
        f"/api/v1/applications/me/{application['id']}/withdraw",
        headers=auth_headers(candidate_token),
    )
    assert withdraw_response.status_code == 200
    assert withdraw_response.json()["data"]["status"] == "WITHDRAWN"

    remove_saved_response = client.delete(
        f"/api/v1/saved-jobs/{job.id}",
        headers=auth_headers(candidate_token),
    )
    assert remove_saved_response.status_code == 200

    saved_after_remove = client.get(
        "/api/v1/saved-jobs",
        headers=auth_headers(candidate_token),
    )
    assert saved_after_remove.json()["data"] == []
