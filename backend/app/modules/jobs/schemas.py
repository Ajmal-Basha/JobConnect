from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EmploymentType = Literal["FULL_TIME", "PART_TIME", "CONTRACT", "INTERNSHIP", "TEMPORARY"]
WorkMode = Literal["ON_SITE", "REMOTE", "HYBRID"]
JobStatus = Literal["DRAFT", "PENDING_APPROVAL", "PUBLISHED", "REJECTED", "CLOSED"]


class JobSkillRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill_id: int = Field(gt=0)
    is_mandatory: bool = True


class JobCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    company_id: int = Field(gt=0)
    category_id: int = Field(gt=0)
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=20)
    employment_type: EmploymentType
    work_mode: WorkMode
    experience_min: Decimal | None = Field(default=None, ge=0)
    experience_max: Decimal | None = Field(default=None, ge=0)
    salary_min: Decimal | None = Field(default=None, ge=0)
    salary_max: Decimal | None = Field(default=None, ge=0)
    salary_currency: str = Field(default="INR", min_length=3, max_length=3)
    location: str | None = Field(default=None, max_length=255)
    vacancies: int = Field(default=1, gt=0)
    application_deadline: date | None = None
    skills: list[JobSkillRequest] = Field(default_factory=list)


class JobUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    category_id: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, min_length=20)
    employment_type: EmploymentType | None = None
    work_mode: WorkMode | None = None
    experience_min: Decimal | None = Field(default=None, ge=0)
    experience_max: Decimal | None = Field(default=None, ge=0)
    salary_min: Decimal | None = Field(default=None, ge=0)
    salary_max: Decimal | None = Field(default=None, ge=0)
    salary_currency: str | None = Field(default=None, min_length=3, max_length=3)
    location: str | None = Field(default=None, max_length=255)
    vacancies: int | None = Field(default=None, gt=0)
    application_deadline: date | None = None
    skills: list[JobSkillRequest] | None = None


class JobSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    skill_id: int
    is_mandatory: bool


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    posted_by: int
    category_id: int
    title: str
    description: str
    employment_type: str
    work_mode: str
    experience_min: Decimal | None
    experience_max: Decimal | None
    salary_min: Decimal | None
    salary_max: Decimal | None
    salary_currency: str
    location: str | None
    vacancies: int
    application_deadline: date | None
    status: JobStatus
    approved_by: int | None
    approved_at: datetime | None
    created_at: datetime
    updated_at: datetime


class JobEnvelope(BaseModel):
    success: bool = True
    message: str
    data: JobResponse


class JobListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[JobResponse]


class JobApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    approved: bool


class JobCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    is_active: bool


class JobCategoryListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[JobCategoryResponse]


class SkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str | None


class SkillListEnvelope(BaseModel):
    success: bool = True
    message: str
    data: list[SkillResponse]
