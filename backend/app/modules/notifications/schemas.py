from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int | None
    application_id: int | None
    interview_id: int | None
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: datetime


class NotificationListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[NotificationResponse]


class UnreadCountData(BaseModel):
    unread_count: int


class UnreadCountEnvelope(BaseModel):
    success: bool = True
    message: str
    data: UnreadCountData


class NotificationEnvelope(BaseModel):
    success: bool = True
    message: str
    data: NotificationResponse


class NotificationActionEnvelope(BaseModel):
    success: bool = True
    message: str
