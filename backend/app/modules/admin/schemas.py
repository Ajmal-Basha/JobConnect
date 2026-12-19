from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AdminDashboardData(BaseModel):
    users_total: int
    candidates_total: int
    recruiters_total: int
    active_users: int
    pending_companies: int
    pending_jobs: int
    applications_total: int
    pending_reviews: int
    pending_interview_experiences: int


class AdminDashboardEnvelope(BaseModel):
    success: bool = True
    message: str
    data: AdminDashboardData


class AdminUserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role_name: str
    is_active: bool
    is_email_verified: bool
    created_at: datetime


class AdminUserListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[AdminUserResponse]


class AdminUserStatusRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_active: bool


class AdminUserEnvelope(BaseModel):
    success: bool = True
    message: str
    data: AdminUserResponse


class CompanyModerationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    verification_status: Literal["VERIFIED", "REJECTED"]
    reason: str | None = Field(default=None, min_length=3, max_length=2000)


class CompanyModerationResponse(BaseModel):
    id: int
    company_name: str
    website: str | None
    industry: str | None
    verification_status: str
    verification_reviewed_by: int | None
    verification_reviewed_at: datetime | None
    verification_reason: str | None
    created_at: datetime


class CompanyModerationEnvelope(BaseModel):
    success: bool = True
    message: str
    data: CompanyModerationResponse


class CompanyModerationListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[CompanyModerationResponse]


class ContentModerationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    moderation_status: Literal["APPROVED", "REJECTED"]
    reason: str | None = Field(default=None, min_length=3, max_length=2000)


class ReviewModerationResponse(BaseModel):
    id: int
    company_id: int
    candidate_id: int
    rating: int
    review: str | None
    moderation_status: str
    moderation_reason: str | None
    created_at: datetime


class ReviewModerationEnvelope(BaseModel):
    success: bool = True
    message: str
    data: ReviewModerationResponse


class ReviewModerationListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[ReviewModerationResponse]


class InterviewExperienceModerationResponse(BaseModel):
    id: int
    interview_id: int
    overall_rating: int
    interview_difficulty: str
    experience_summary: str
    interview_questions: str | None
    candidate_advice: str | None
    moderation_status: str
    moderation_reason: str | None
    submitted_at: datetime


class InterviewExperienceModerationEnvelope(BaseModel):
    success: bool = True
    message: str
    data: InterviewExperienceModerationResponse


class InterviewExperienceModerationListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[InterviewExperienceModerationResponse]
