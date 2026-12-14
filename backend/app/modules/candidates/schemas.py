"""
Pydantic schemas for candidate profile and resume APIs.
"""

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator


class CandidateProfileUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    headline: str | None = Field(default=None, max_length=255)
    date_of_birth: date | None = None
    location: str | None = Field(default=None, max_length=255)
    bio: str | None = Field(default=None, max_length=5000)
    linkedin_url: HttpUrl | None = None
    github_url: HttpUrl | None = None
    portfolio_url: HttpUrl | None = None
    total_experience: Decimal = Field(
        default=Decimal(0),
        ge=Decimal(0),
        le=Decimal("999.9"),
    )

    @field_validator("date_of_birth")
    @classmethod
    def date_of_birth_must_be_in_the_past(cls, value: date | None) -> date | None:
        if value is not None and value >= date.today():
            raise ValueError("Date of birth must be in the past.")
        return value


class CandidateProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    headline: str | None
    date_of_birth: date | None
    location: str | None
    bio: str | None
    linkedin_url: str | None
    github_url: str | None
    portfolio_url: str | None
    total_experience: Decimal
    created_at: datetime
    updated_at: datetime


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    file_name: str
    mime_type: str
    file_size: int
    is_default: bool
    uploaded_at: datetime


class CandidateProfileEnvelope(BaseModel):
    success: bool = True
    message: str
    data: CandidateProfileResponse


class ResumeListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[ResumeResponse]


class ResumeEnvelope(BaseModel):
    success: bool = True
    message: str
    data: ResumeResponse


class ResumeActionEnvelope(BaseModel):
    success: bool = True
    message: str
