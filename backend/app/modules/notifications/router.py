from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User
from app.modules.notifications.schemas import (
    NotificationActionEnvelope,
    NotificationEnvelope,
    NotificationListEnvelope,
    UnreadCountEnvelope,
)
from app.modules.notifications.services import (
    count_unread_notifications,
    list_notifications,
    mark_all_notifications_read,
    mark_notification_read,
)

notifications_router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


@notifications_router.get(
    "/me",
    response_model=NotificationListEnvelope,
)
def get_my_notifications(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    unread_only: bool = Query(default=False),
    limit: int = Query(default=50, ge=1, le=100),
):
    notifications = list_notifications(
        db,
        current_user.id,
        unread_only=unread_only,
        limit=limit,
    )
    return {
        "success": True,
        "message": "Notifications retrieved successfully.",
        "data": notifications,
    }


@notifications_router.get(
    "/me/unread-count",
    response_model=UnreadCountEnvelope,
)
def get_unread_notification_count(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return {
        "success": True,
        "message": "Unread notification count retrieved successfully.",
        "data": {
            "unread_count": count_unread_notifications(db, current_user.id),
        },
    }


@notifications_router.patch(
    "/me/{notification_id}/read",
    response_model=NotificationEnvelope,
)
def mark_my_notification_read(
    notification_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    notification = mark_notification_read(
        db,
        current_user.id,
        notification_id,
    )
    return {
        "success": True,
        "message": "Notification marked as read.",
        "data": notification,
    }


@notifications_router.post(
    "/me/read-all",
    response_model=NotificationActionEnvelope,
)
def mark_all_my_notifications_read(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    count = mark_all_notifications_read(db, current_user.id)
    return {
        "success": True,
        "message": f"{count} notification(s) marked as read.",
    }
