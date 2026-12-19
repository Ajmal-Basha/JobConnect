from datetime import UTC, date, datetime, timedelta

from app.db.create_admin import create_admin_account
from app.modules.applications.models import Application
from app.modules.auth.models import User
from app.modules.auth.utils.jwt import create_access_token
from app.modules.candidates.models import (
    CandidateProfile,
    EmploymentVerification,
    Resume,
)
from app.modules.companies.models import (
    Company,
    CompanyMember,
    JobCategory,
    RecruiterProfile,
)
from app.modules.interviews.models import Interview, InterviewExperience
from app.modules.jobs.models import Job
from app.modules.reviews.models import Review


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_admin_overview_moderation_user_management_and_audit(
    client,
    db_session,
    seeded_roles,
):
    admin = create_admin_account(
        db_session,
        "Platform Admin",
        "platform-admin@example.com",
        "SecureAdmin123!",
    )
    candidate_user = User(
        role_id=seeded_roles["CANDIDATE"].id,
        full_name="Admin Test Candidate",
        email="admin-test-candidate@example.com",
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    recruiter_user = User(
        role_id=seeded_roles["RECRUITER"].id,
        full_name="Admin Test Recruiter",
        email="admin-test-recruiter@example.com",
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    db_session.add_all([candidate_user, recruiter_user])
    db_session.flush()

    candidate = CandidateProfile(user_id=candidate_user.id)
    recruiter = RecruiterProfile(user_id=recruiter_user.id)
    company = Company(
        company_name="Admin Review Labs",
        verification_status="PENDING",
    )
    category = JobCategory(name="Admin Test Engineering", is_active=True)
    db_session.add_all([candidate, recruiter, company, category])
    db_session.flush()
    db_session.add(
        CompanyMember(
            company_id=company.id,
            recruiter_id=recruiter.id,
            company_role="OWNER",
            membership_status="ACTIVE",
        )
    )

    resume = Resume(
        candidate_id=candidate.id,
        file_name="candidate.pdf",
        storage_path="candidate.pdf",
        mime_type="application/pdf",
        file_size=512,
        is_default=True,
    )
    db_session.add(resume)
    db_session.flush()
    job = Job(
        company_id=company.id,
        posted_by=recruiter_user.id,
        category_id=category.id,
        title="Admin Test Engineer",
        description="Build dependable services for a growing product team.",
        employment_type="FULL_TIME",
        work_mode="REMOTE",
        status="PUBLISHED",
    )
    db_session.add(job)
    db_session.flush()
    application = Application(
        job_id=job.id,
        candidate_id=candidate.id,
        resume_id=resume.id,
        status="SHORTLISTED",
    )
    verification = EmploymentVerification(
        candidate_id=candidate.id,
        company_id=company.id,
        employment_status="FORMER",
        employment_start_date=date(2020, 1, 1),
        employment_end_date=date(2022, 1, 1),
        verification_method="ADMIN_DOCUMENT_REVIEW",
        verification_status="VERIFIED",
        evidence_reference="private-test-evidence",
    )
    db_session.add_all([application, verification])
    db_session.flush()

    review = Review(
        company_id=company.id,
        candidate_id=candidate.id,
        employment_verification_id=verification.id,
        rating=4,
        review="A supportive and well-organized workplace.",
        moderation_status="PENDING",
    )
    interview = Interview(
        application_id=application.id,
        scheduled_by=recruiter_user.id,
        interview_type="VIDEO",
        scheduled_at=datetime.now(UTC) - timedelta(days=1),
        status="COMPLETED",
    )
    db_session.add_all([review, interview])
    db_session.flush()
    experience = InterviewExperience(
        interview_id=interview.id,
        overall_rating=4,
        interview_difficulty="MEDIUM",
        experience_summary="The interview process was clear and professional.",
        moderation_status="PENDING",
    )
    db_session.add(experience)
    db_session.flush()

    admin_token = create_access_token(user_id=admin.id, role="ADMIN")
    candidate_token = create_access_token(
        user_id=candidate_user.id,
        role="CANDIDATE",
    )
    recruiter_token = create_access_token(
        user_id=recruiter_user.id,
        role="RECRUITER",
    )

    overview = client.get(
        "/api/v1/admin/overview",
        headers=auth_headers(admin_token),
    )
    assert overview.status_code == 200
    assert overview.json()["data"]["pending_companies"] == 1
    assert overview.json()["data"]["pending_reviews"] == 1
    assert overview.json()["data"]["pending_interview_experiences"] == 1

    denied_overview = client.get(
        "/api/v1/admin/overview",
        headers=auth_headers(candidate_token),
    )
    assert denied_overview.status_code == 403

    company_response = client.patch(
        f"/api/v1/admin/companies/{company.id}/verification",
        headers=auth_headers(admin_token),
        json={"verification_status": "VERIFIED"},
    )
    assert company_response.status_code == 200
    assert company_response.json()["data"]["verification_reviewed_by"] == admin.id
    recruiter_notifications = client.get(
        "/api/v1/notifications/me",
        headers=auth_headers(recruiter_token),
    )
    assert (
        recruiter_notifications.json()["data"][0]["notification_type"]
        == "COMPANY_VERIFICATION_UPDATED"
    )

    missing_rejection_reason = client.patch(
        f"/api/v1/admin/reviews/{review.id}/moderation",
        headers=auth_headers(admin_token),
        json={"moderation_status": "REJECTED"},
    )
    assert missing_rejection_reason.status_code == 422

    review_response = client.patch(
        f"/api/v1/admin/reviews/{review.id}/moderation",
        headers=auth_headers(admin_token),
        json={"moderation_status": "APPROVED"},
    )
    assert review_response.status_code == 200
    assert review_response.json()["data"]["moderation_status"] == "APPROVED"

    experience_response = client.patch(
        f"/api/v1/admin/interview-experiences/{experience.id}/moderation",
        headers=auth_headers(admin_token),
        json={
            "moderation_status": "REJECTED",
            "reason": "Contains identifying information.",
        },
    )
    assert experience_response.status_code == 200
    assert experience_response.json()["data"]["moderation_status"] == "REJECTED"

    self_deactivation = client.patch(
        f"/api/v1/admin/users/{admin.id}/status",
        headers=auth_headers(admin_token),
        json={"is_active": False},
    )
    assert self_deactivation.status_code == 422

    deactivate_response = client.patch(
        f"/api/v1/admin/users/{candidate_user.id}/status",
        headers=auth_headers(admin_token),
        json={"is_active": False},
    )
    assert deactivate_response.status_code == 200
    assert deactivate_response.json()["data"]["is_active"] is False

    audit_response = client.get(
        "/api/v1/admin/users?role_name=ADMIN",
        headers=auth_headers(admin_token),
    )
    assert audit_response.status_code == 200
    assert audit_response.json()["data"][0]["email"] == "platform-admin@example.com"
