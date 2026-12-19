from app.modules.auth.models import User
from app.modules.auth.utils.jwt import create_access_token
from app.modules.companies.models import (
    Company,
    CompanyMember,
    JobCategory,
    RecruiterProfile,
    Skill,
)


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def create_recruiter(db_session, seeded_roles, email):
    user = User(
        role_id=seeded_roles["RECRUITER"].id,
        full_name="Recruiter Test",
        email=email,
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()
    profile = RecruiterProfile(user_id=user.id)
    db_session.add(profile)
    db_session.flush()
    token = create_access_token(user_id=user.id, role="RECRUITER")
    return user, profile, token


def create_admin(db_session, seeded_roles):
    user = User(
        role_id=seeded_roles["ADMIN"].id,
        full_name="Admin Test",
        email="admin@example.com",
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()
    token = create_access_token(user_id=user.id, role="ADMIN")
    return user, token


def test_job_create_submit_admin_review_search_and_detail(
    client,
    db_session,
    seeded_roles,
):
    _, recruiter_profile, recruiter_token = create_recruiter(
        db_session,
        seeded_roles,
        "job-recruiter@example.com",
    )
    _, admin_token = create_admin(db_session, seeded_roles)

    company = Company(
        company_name="Verified Labs",
        industry="Software",
        verification_status="VERIFIED",
    )
    db_session.add(company)
    db_session.flush()
    db_session.add(
        CompanyMember(
            company_id=company.id,
            recruiter_id=recruiter_profile.id,
            company_role="OWNER",
            membership_status="ACTIVE",
        )
    )

    category = JobCategory(name="Engineering", is_active=True)
    db_session.add(category)
    skill = Skill(name="Python", category="Programming")
    db_session.add(skill)
    db_session.flush()

    create_response = client.post(
        "/api/v1/jobs",
        headers=auth_headers(recruiter_token),
        json={
            "company_id": company.id,
            "category_id": category.id,
            "title": "Backend Engineer",
            "description": "Build reliable APIs and services for JobConnect.",
            "employment_type": "FULL_TIME",
            "work_mode": "HYBRID",
            "experience_min": "2.0",
            "experience_max": "5.0",
            "salary_min": "600000",
            "salary_max": "1200000",
            "location": "Chennai",
            "vacancies": 2,
            "skills": [
                {
                    "skill_id": skill.id,
                    "is_mandatory": True,
                }
            ],
        },
    )
    assert create_response.status_code == 200
    job = create_response.json()["data"]
    assert job["status"] == "DRAFT"

    submit_response = client.post(
        f"/api/v1/jobs/{job['id']}/submit",
        headers=auth_headers(recruiter_token),
    )
    assert submit_response.status_code == 200
    assert submit_response.json()["data"]["status"] == "PENDING_APPROVAL"

    pending_response = client.get(
        "/api/v1/jobs/admin/pending",
        headers=auth_headers(admin_token),
    )
    assert pending_response.status_code == 200
    assert len(pending_response.json()["data"]) == 1

    review_response = client.post(
        f"/api/v1/jobs/{job['id']}/review",
        headers=auth_headers(admin_token),
        json={"approved": True},
    )
    assert review_response.status_code == 200
    assert review_response.json()["data"]["status"] == "PUBLISHED"

    recruiter_notifications = client.get(
        "/api/v1/notifications/me",
        headers=auth_headers(recruiter_token),
    )
    assert recruiter_notifications.status_code == 200
    assert (
        recruiter_notifications.json()["data"][0]["notification_type"]
        == "JOB_APPROVED"
    )

    search_response = client.get(
        "/api/v1/jobs",
        params={
            "keyword": "Backend",
            "location": "Chennai",
            "category_id": category.id,
            "employment_type": "FULL_TIME",
            "work_mode": "HYBRID",
        },
    )
    assert search_response.status_code == 200
    assert len(search_response.json()["data"]) == 1

    detail_response = client.get(f"/api/v1/jobs/{job['id']}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["title"] == "Backend Engineer"


def test_job_update_reject_and_close_rules(
    client,
    db_session,
    seeded_roles,
):
    _, recruiter_profile, recruiter_token = create_recruiter(
        db_session,
        seeded_roles,
        "rules-recruiter@example.com",
    )
    _, admin_token = create_admin(db_session, seeded_roles)

    company = Company(
        company_name="Rule Labs",
        verification_status="VERIFIED",
    )
    db_session.add(company)
    db_session.flush()
    db_session.add(
        CompanyMember(
            company_id=company.id,
            recruiter_id=recruiter_profile.id,
            company_role="ADMIN",
            membership_status="ACTIVE",
        )
    )
    category = JobCategory(name="Operations", is_active=True)
    db_session.add(category)
    db_session.flush()

    create_response = client.post(
        "/api/v1/jobs",
        headers=auth_headers(recruiter_token),
        json={
            "company_id": company.id,
            "category_id": category.id,
            "title": "Operations Manager",
            "description": "Manage reliable operational processes and workflows.",
            "employment_type": "FULL_TIME",
            "work_mode": "ON_SITE",
            "location": "Mumbai",
        },
    )
    assert create_response.status_code == 200
    job = create_response.json()["data"]

    update_response = client.put(
        f"/api/v1/jobs/{job['id']}",
        headers=auth_headers(recruiter_token),
        json={
            "title": "Senior Operations Manager",
            "experience_min": "5",
            "experience_max": "2",
        },
    )
    assert update_response.status_code == 422

    client.post(
        f"/api/v1/jobs/{job['id']}/submit",
        headers=auth_headers(recruiter_token),
    )
    reject_response = client.post(
        f"/api/v1/jobs/{job['id']}/review",
        headers=auth_headers(admin_token),
        json={"approved": False},
    )
    assert reject_response.status_code == 200
    assert reject_response.json()["data"]["status"] == "REJECTED"

    edit_response = client.put(
        f"/api/v1/jobs/{job['id']}",
        headers=auth_headers(recruiter_token),
        json={"location": "Pune"},
    )
    assert edit_response.status_code == 200
    assert edit_response.json()["data"]["location"] == "Pune"
