from app.modules.auth.models import User
from app.modules.auth.utils.jwt import create_access_token
from app.modules.companies.models import RecruiterProfile


def create_recruiter(db_session, seeded_roles, email="recruiter@example.com"):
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

    profile = RecruiterProfile(
        user_id=user.id,
        designation="Talent Lead",
    )
    db_session.add(profile)
    db_session.flush()

    token = create_access_token(user_id=user.id, role="RECRUITER")
    return user, profile, token


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_recruiter_profile_get_and_update(client, db_session, seeded_roles):
    _, _, token = create_recruiter(db_session, seeded_roles)

    get_response = client.get(
        "/api/v1/companies/me/profile",
        headers=auth_headers(token),
    )
    assert get_response.status_code == 200
    assert get_response.json()["data"]["designation"] == "Talent Lead"

    update_response = client.put(
        "/api/v1/companies/me/profile",
        headers=auth_headers(token),
        json={
            "designation": "Senior Recruiter",
            "department": "People Operations",
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["data"]["designation"] == "Senior Recruiter"
    assert update_response.json()["data"]["department"] == "People Operations"


def test_company_create_list_update_and_member_management(
    client,
    db_session,
    seeded_roles,
):
    _, owner_profile, owner_token = create_recruiter(
        db_session,
        seeded_roles,
        "owner@example.com",
    )
    _, member_profile, member_token = create_recruiter(
        db_session,
        seeded_roles,
        "member@example.com",
    )

    create_response = client.post(
        "/api/v1/companies",
        headers=auth_headers(owner_token),
        json={
            "company_name": "Northwind Labs",
            "website": "https://northwind.example.com",
            "industry": "Software",
            "company_size": "51-200",
            "headquarters": "Chennai",
        },
    )
    assert create_response.status_code == 201
    company = create_response.json()["data"]
    assert company["verification_status"] == "PENDING"

    list_response = client.get(
        "/api/v1/companies",
        headers=auth_headers(owner_token),
    )
    assert list_response.status_code == 200
    assert len(list_response.json()["data"]) == 1

    update_response = client.put(
        f"/api/v1/companies/{company['id']}",
        headers=auth_headers(owner_token),
        json={
            "company_name": "Northwind Technologies",
            "description": "Building modern developer tools.",
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["data"]["company_name"] == "Northwind Technologies"

    add_response = client.post(
        f"/api/v1/companies/{company['id']}/members",
        headers=auth_headers(owner_token),
        json={
            "recruiter_profile_id": member_profile.id,
            "company_role": "MEMBER",
        },
    )
    assert add_response.status_code == 201

    members_response = client.get(
        f"/api/v1/companies/{company['id']}/members",
        headers=auth_headers(member_token),
    )
    assert members_response.status_code == 200
    assert len(members_response.json()["data"]) == 2

    owner_member = next(
        member
        for member in members_response.json()["data"]
        if member["recruiter_id"] == owner_profile.id
    )
    remove_owner_response = client.delete(
        f"/api/v1/companies/{company['id']}/members/{owner_member['id']}",
        headers=auth_headers(owner_token),
    )
    assert remove_owner_response.status_code == 422
