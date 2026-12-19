from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFoundException
from app.modules.notifications.models import Notification


def create_notification(
    db: Session,
    *,
    user_id: int,
    title: str,
    message: str,
    notification_type: str,
    job_id: int | None = None,
    application_id: int | None = None,
    interview_id: int | None = None,
) -> Notification:
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        job_id=job_id,
        application_id=application_id,
        interview_id=interview_id,
    )
    db.add(notification)
    return notification


def list_notifications(
    db: Session,
    user_id: int,
    unread_only: bool = False,
    limit: int = 50,
) -> list[Notification]:
    statement = select(Notification).where(Notification.user_id == user_id)
    if unread_only:
        statement = statement.where(Notification.is_read.is_(False))
    statement = statement.order_by(
        Notification.created_at.desc(),
        Notification.id.desc(),
    ).limit(limit)
    return list(db.scalars(statement))


def count_unread_notifications(db: Session, user_id: int) -> int:
    return db.scalar(
        select(func.count(Notification.id)).where(
            Notification.user_id == user_id,
            Notification.is_read.is_(False),
        )
    ) or 0


def mark_notification_read(
    db: Session,
    user_id: int,
    notification_id: int,
) -> Notification:
    notification = db.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        )
    )
    if notification is None:
        raise ResourceNotFoundException("Notification was not found.")
    if not notification.is_read:
        notification.is_read = True
        try:
            db.commit()
            db.refresh(notification)
        except Exception:
            db.rollback()
            raise
    return notification


def mark_all_notifications_read(db: Session, user_id: int) -> int:
    try:
        result = db.execute(
            update(Notification)
            .where(
                Notification.user_id == user_id,
                Notification.is_read.is_(False),
            )
            .values(is_read=True)
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    return result.rowcount or 0
