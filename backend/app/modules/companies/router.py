from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.companies.schemas import (
    AddCompanyMemberRequest,
    CompanyCreate,
    CompanyEnvelope,
    CompanyListEnvelope,
    CompanyMemberEnvelope,
    CompanyMemberListEnvelope,
    CompanyUpdate,
    RecruiterProfileEnvelope,
    RecruiterProfileUpdate,
)
from app.modules.companies.services import (
    add_company_member,
    create_company,
    get_recruiter_company,
    get_recruiter_profile,
    list_company_members,
    list_recruiter_companies,
    remove_company_member,
    update_company,
    update_recruiter_profile,
)


companies_router = APIRouter(prefix="/companies", tags=["Companies"])
recruiter_role_dependency = require_roles("RECRUITER")


@companies_router.get(
    "/me/profile",
    response_model=RecruiterProfileEnvelope,
)
def get_profile(
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    profile = get_recruiter_profile(db, current_user.id)
    return {
        "success": True,
        "message": "Recruiter profile retrieved successfully.",
        "data": profile,
    }


@companies_router.put(
    "/me/profile",
    response_model=RecruiterProfileEnvelope,
)
def put_profile(
    profile_data: RecruiterProfileUpdate,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    profile = update_recruiter_profile(
        db,
        current_user.id,
        profile_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Recruiter profile updated successfully.",
        "data": profile,
    }


@companies_router.post(
    "",
    response_model=CompanyEnvelope,
    status_code=status.HTTP_201_CREATED,
)
def create_recruiter_company(
    company_data: CompanyCreate,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    company = create_company(
        db,
        current_user.id,
        company_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Company created successfully.",
        "data": company,
    }


@companies_router.get(
    "",
    response_model=CompanyListEnvelope,
)
def get_recruiter_companies(
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    companies = list_recruiter_companies(db, current_user.id)
    return {
        "success": True,
        "message": "Companies retrieved successfully.",
        "data": companies,
    }


@companies_router.get(
    "/{company_id}",
    response_model=CompanyEnvelope,
)
def get_company(
    company_id: int,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    company = get_recruiter_company(db, current_user.id, company_id)
    return {
        "success": True,
        "message": "Company retrieved successfully.",
        "data": company,
    }


@companies_router.put(
    "/{company_id}",
    response_model=CompanyEnvelope,
)
def put_company(
    company_id: int,
    company_data: CompanyUpdate,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    company = update_company(
        db,
        current_user.id,
        company_id,
        company_data.model_dump(exclude_unset=True),
    )
    return {
        "success": True,
        "message": "Company updated successfully.",
        "data": company,
    }


@companies_router.get(
    "/{company_id}/members",
    response_model=CompanyMemberListEnvelope,
)
def get_company_members(
    company_id: int,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    members = list_company_members(db, current_user.id, company_id)
    return {
        "success": True,
        "message": "Company members retrieved successfully.",
        "data": members,
    }


@companies_router.post(
    "/{company_id}/members",
    response_model=CompanyMemberEnvelope,
    status_code=status.HTTP_201_CREATED,
)
def add_member(
    company_id: int,
    member_data: AddCompanyMemberRequest,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    member = add_company_member(
        db,
        current_user.id,
        company_id,
        member_data.recruiter_profile_id,
        member_data.company_role,
    )
    return {
        "success": True,
        "message": "Company member added successfully.",
        "data": member,
    }


@companies_router.delete(
    "/{company_id}/members/{member_id}",
)
def remove_member(
    company_id: int,
    member_id: int,
    current_user: Annotated[User, Depends(recruiter_role_dependency)],
    db: Annotated[Session, Depends(get_db)],
):
    remove_company_member(db, current_user.id, company_id, member_id)
    return {
        "success": True,
        "message": "Company member removed successfully.",
    }
