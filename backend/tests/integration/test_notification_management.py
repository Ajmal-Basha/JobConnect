from app.modules.auth.models import User
from app.modules.auth.utils.jwt import create_access_token
from app.modules.notifications.models import Notification


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_notification_list_unread_count_and_read_actions(
    client,
    db_session,
    seeded_roles,
):
    user = User(
        role_id=seeded_roles["CANDIDATE"].id,
        full_name="Notification User",
        email="notification-user@example.com",
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    other_user = User(
        role_id=seeded_roles["CANDIDATE"].id,
        full_name="Other Notification User",
        email="other-notification-user@example.com",
        password_hash="test-password-hash",
        is_email_verified=True,
        is_active=True,
    )
    db_session.add_all([user, other_user])
    db_session.flush()
    notification = Notification(
        user_id=user.id,
        title="Interview scheduled",
        message="An interview has been scheduled.",
        notification_type="INTERVIEW_SCHEDULED",
    )
    db_session.add(notification)
    db_session.flush()

    token = create_access_token(user_id=user.id, role="CANDIDATE")
    other_token = create_access_token(user_id=other_user.id, role="CANDIDATE")

    list_response = client.get(
        "/api/v1/notifications/me",
        headers=auth_headers(token),
    )
    assert list_response.status_code == 200
    assert len(list_response.json()["data"]) == 1
    assert list_response.json()["data"][0]["is_read"] is False

    unread_count_response = client.get(
        "/api/v1/notifications/me/unread-count",
        headers=auth_headers(token),
    )
    assert unread_count_response.status_code == 200
    assert unread_count_response.json()["data"]["unread_count"] == 1

    unread_list_response = client.get(
        "/api/v1/notifications/me?unread_only=true",
        headers=auth_headers(token),
    )
    assert len(unread_list_response.json()["data"]) == 1

    forbidden_read_response = client.patch(
        f"/api/v1/notifications/me/{notification.id}/read",
        headers=auth_headers(other_token),
    )
    assert forbidden_read_response.status_code == 404

    mark_response = client.patch(
        f"/api/v1/notifications/me/{notification.id}/read",
        headers=auth_headers(token),
    )
    assert mark_response.status_code == 200
    assert mark_response.json()["data"]["is_read"] is True

    second_notification = Notification(
        user_id=user.id,
        title="Application received",
        message="A recruiter received your application.",
        notification_type="APPLICATION_RECEIVED",
    )
    db_session.add(second_notification)
    db_session.flush()

    mark_all_response = client.post(
        "/api/v1/notifications/me/read-all",
        headers=auth_headers(token),
    )
    assert mark_all_response.status_code == 200

    final_count_response = client.get(
        "/api/v1/notifications/me/unread-count",
        headers=auth_headers(token),
    )
    assert final_count_response.json()["data"]["unread_count"] == 0
