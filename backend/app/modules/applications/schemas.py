from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApplicationCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    job_id: int = Field(gt=0)
    resume_id: int = Field(gt=0)
    cover_letter: str | None = Field(default=None, max_length=5000)


class ApplicationStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    old_status: str | None
    new_status: str
    changed_by: int
    remarks: str | None
    changed_at: datetime


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    resume_id: int
    cover_letter: str | None
    status: str
    applied_at: datetime
    updated_at: datetime
    job_title: str
    job_location: str | None


class ApplicationDetailResponse(ApplicationResponse):
    status_history: list[ApplicationStatusHistoryResponse]


class ApplicationEnvelope(BaseModel):
    success: bool = True
    message: str
    data: ApplicationResponse


class ApplicationDetailEnvelope(BaseModel):
    success: bool = True
    message: str
    data: ApplicationDetailResponse


class ApplicationListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[ApplicationResponse]


class SavedJobResponse(BaseModel):
    job_id: int
    job_title: str
    job_location: str | None
    employment_type: str
    work_mode: str
    saved_at: datetime


class SavedJobEnvelope(BaseModel):
    success: bool = True
    message: str
    data: SavedJobResponse


class SavedJobListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[SavedJobResponse]


class ActionEnvelope(BaseModel):
    success: bool = True
    message: str
