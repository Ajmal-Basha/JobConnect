from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class RecruiterProfileUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    designation: str | None = Field(default=None, max_length=150)
    department: str | None = Field(default=None, max_length=150)


class RecruiterProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    designation: str | None
    department: str | None


class RecruiterProfileEnvelope(BaseModel):
    success: bool = True
    message: str
    data: RecruiterProfileResponse


class CompanyCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    company_name: str = Field(min_length=2, max_length=255)
    website: HttpUrl | None = None
    industry: str | None = Field(default=None, max_length=150)
    company_size: str | None = Field(default=None, max_length=50)
    description: str | None = None
    headquarters: str | None = Field(default=None, max_length=255)


class CompanyUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    company_name: str | None = Field(default=None, min_length=2, max_length=255)
    website: HttpUrl | None = None
    industry: str | None = Field(default=None, max_length=150)
    company_size: str | None = Field(default=None, max_length=50)
    description: str | None = None
    headquarters: str | None = Field(default=None, max_length=255)


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_name: str
    website: str | None
    industry: str | None
    company_size: str | None
    description: str | None
    headquarters: str | None
    logo_path: str | None
    verification_status: str
    created_at: datetime
    updated_at: datetime


class CompanyEnvelope(BaseModel):
    success: bool = True
    message: str
    data: CompanyResponse


class CompanyListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[CompanyResponse]


class CompanyMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    recruiter_id: int
    company_role: Literal["OWNER", "ADMIN", "MEMBER"]
    membership_status: str
    joined_at: datetime | None


class CompanyMemberEnvelope(BaseModel):
    success: bool = True
    message: str
    data: CompanyMemberResponse


class CompanyMemberListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[CompanyMemberResponse]


class AddCompanyMemberRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    recruiter_profile_id: int = Field(gt=0)
    company_role: Literal["ADMIN", "MEMBER"] = "MEMBER"
