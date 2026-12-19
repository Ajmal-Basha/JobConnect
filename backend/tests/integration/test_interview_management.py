from datetime import UTC, datetime, timedelta

from app.modules.applications.models import Application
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


def test_interview_scheduling_status_and_candidate_feedback(
    client,
    db_session,
    seeded_roles,
):
    recruiter_user = User(
        role_id=seeded_roles["RECRUITER"].id,
        full_name="Interview Recruiter",
        email="interview-recruiter@example.com",
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    candidate_user = User(
        role_id=seeded_roles["CANDIDATE"].id,
        full_name="Interview Candidate",
        email="interview-candidate@example.com",
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    db_session.add_all([recruiter_user, candidate_user])
    db_session.flush()

    recruiter_profile = RecruiterProfile(user_id=recruiter_user.id)
    candidate_profile = CandidateProfile(user_id=candidate_user.id)
    db_session.add_all([recruiter_profile, candidate_profile])
    db_session.flush()

    resume = Resume(
        candidate_id=candidate_profile.id,
        file_name="candidate.pdf",
        storage_path="candidate.pdf",
        mime_type="application/pdf",
        file_size=1024,
        is_default=True,
    )
    company = Company(
        company_name="Interview Labs",
        verification_status="VERIFIED",
    )
    category = JobCategory(name="Engineering", is_active=True)
    db_session.add_all([resume, company, category])
    db_session.flush()

    db_session.add(
        CompanyMember(
            company_id=company.id,
            recruiter_id=recruiter_profile.id,
            company_role="OWNER",
            membership_status="ACTIVE",
        )
    )
    job = Job(
        company_id=company.id,
        posted_by=recruiter_user.id,
        category_id=category.id,
        title="Platform Engineer",
        description="Build reliable platform services and APIs.",
        employment_type="FULL_TIME",
        work_mode="REMOTE",
        location="Chennai",
        status="PUBLISHED",
    )
    db_session.add(job)
    db_session.flush()

    application = Application(
        job_id=job.id,
        candidate_id=candidate_profile.id,
        resume_id=resume.id,
        status="SUBMITTED",
    )
    db_session.add(application)
    db_session.flush()

    recruiter_token = create_access_token(
        user_id=recruiter_user.id,
        role="RECRUITER",
    )
    candidate_token = create_access_token(
        user_id=candidate_user.id,
        role="CANDIDATE",
    )
    scheduled_at = datetime.now(UTC) + timedelta(days=2)

    schedule_response = client.post(
        f"/api/v1/interviews/applications/{application.id}",
        headers=auth_headers(recruiter_token),
        json={
            "interview_round": "Technical",
            "interview_type": "VIDEO",
            "scheduled_at": scheduled_at.isoformat(),
            "duration_minutes": 60,
            "meeting_link": "https://meet.example.com/interview",
        },
    )
    assert schedule_response.status_code == 200
    interview = schedule_response.json()["data"]
    assert interview["status"] == "SCHEDULED"
    scheduled_notifications = client.get(
        "/api/v1/notifications/me",
        headers=auth_headers(candidate_token),
    )
    assert scheduled_notifications.status_code == 200
    assert scheduled_notifications.json()["data"][0]["notification_type"] == (
        "INTERVIEW_SCHEDULED"
    )

    recruiter_list = client.get(
        "/api/v1/interviews/recruiter/me",
        headers=auth_headers(recruiter_token),
    )
    assert recruiter_list.status_code == 200
    assert len(recruiter_list.json()["data"]) == 1

    candidate_list = client.get(
        "/api/v1/interviews/candidate/me",
        headers=auth_headers(candidate_token),
    )
    assert candidate_list.status_code == 200
    assert len(candidate_list.json()["data"]) == 1

    complete_response = client.patch(
        f"/api/v1/interviews/{interview['id']}/status",
        headers=auth_headers(recruiter_token),
        json={
            "status": "COMPLETED",
            "feedback": "Strong technical discussion.",
        },
    )
    assert complete_response.status_code == 200
    assert complete_response.json()["data"]["status"] == "COMPLETED"
    updated_notifications = client.get(
        "/api/v1/notifications/me",
        headers=auth_headers(candidate_token),
    )
    assert [
        item["notification_type"]
        for item in updated_notifications.json()["data"]
    ] == ["INTERVIEW_STATUS_UPDATED", "INTERVIEW_SCHEDULED"]

    experience_response = client.post(
        f"/api/v1/interviews/{interview['id']}/experience",
        headers=auth_headers(candidate_token),
        json={
            "overall_rating": 5,
            "interview_difficulty": "MEDIUM",
            "experience_summary": "The interview was structured and professional.",
            "interview_questions": "Asked about API design and databases.",
        },
    )
    assert experience_response.status_code == 200
    assert experience_response.json()["data"]["moderation_status"] == "PENDING"

    feedback_response = client.post(
        f"/api/v1/interviews/applications/{application.id}/feedback",
        headers=auth_headers(candidate_token),
        json={
            "communication_rating": 5,
            "process_clarity_rating": 4,
            "timeliness_rating": 5,
            "overall_rating": 5,
            "comments": "The process was clear and timely.",
        },
    )
    assert feedback_response.status_code == 200
    assert feedback_response.json()["data"]["overall_rating"] == 5
