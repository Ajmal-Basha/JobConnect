from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

InterviewType = Literal["PHONE", "VIDEO", "IN_PERSON", "ASSESSMENT"]
InterviewStatus = Literal["SCHEDULED", "RESCHEDULED", "COMPLETED", "CANCELLED", "NO_SHOW"]
Difficulty = Literal["EASY", "MEDIUM", "HARD", "VERY_HARD"]


class InterviewCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    interview_round: str | None = Field(default=None, max_length=100)
    interview_type: InterviewType
    scheduled_at: datetime
    duration_minutes: int = Field(default=60, gt=0, le=1440)
    meeting_link: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=255)


class InterviewStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: InterviewStatus
    feedback: str | None = Field(default=None, max_length=5000)


class InterviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    interview_round: str | None
    interview_type: str
    scheduled_at: datetime
    duration_minutes: int
    meeting_link: str | None
    location: str | None
    status: str
    feedback: str | None
    created_at: datetime


class InterviewEnvelope(BaseModel):
    success: bool = True
    message: str
    data: InterviewResponse


class InterviewListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[InterviewResponse]


class InterviewExperienceCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    overall_rating: int = Field(ge=1, le=5)
    interview_difficulty: Difficulty
    experience_summary: str = Field(min_length=10, max_length=5000)
    interview_questions: str | None = Field(default=None, max_length=5000)
    candidate_advice: str | None = Field(default=None, max_length=5000)


class InterviewExperienceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    interview_id: int
    overall_rating: int
    interview_difficulty: str
    experience_summary: str
    interview_questions: str | None
    candidate_advice: str | None
    moderation_status: str
    submitted_at: datetime


class RecruitmentFeedbackCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    communication_rating: int | None = Field(default=None, ge=1, le=5)
    process_clarity_rating: int | None = Field(default=None, ge=1, le=5)
    timeliness_rating: int | None = Field(default=None, ge=1, le=5)
    overall_rating: int = Field(ge=1, le=5)
    comments: str | None = Field(default=None, max_length=5000)


class RecruitmentFeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    communication_rating: int | None
    process_clarity_rating: int | None
    timeliness_rating: int | None
    overall_rating: int
    comments: str | None
    submitted_at: datetime


class RecruitmentFeedbackEnvelope(BaseModel):
    success: bool = True
    message: str
    data: RecruitmentFeedbackResponse


class InterviewExperienceEnvelope(BaseModel):
    success: bool = True
    message: str
    data: InterviewExperienceResponse
