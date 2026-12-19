
"""
JobConnect - Version 1 API Router

Purpose:
    Centralize all version-one API routes.

Responsibilities:
    1. Define the main API router.
    2. Register version-one endpoints.
    3. Include routers from individual business modules
       as they are implemented.
"""

from fastapi import APIRouter

from app.modules.admin.router import admin_router
from app.modules.applications.router import applications_router
from app.modules.auth.router import auth_router
from app.modules.candidates.router import candidates_router
from app.modules.companies.router import companies_router
from app.modules.interviews.router import interviews_router
from app.modules.jobs.router import jobs_router
from app.modules.notifications.router import notifications_router

# =========================================================
# 1. CREATE CENTRAL API ROUTER
# =========================================================

api_router = APIRouter()


# =========================================================
# 2. API VERSION INFORMATION
# =========================================================

@api_router.get(
    "/",
    tags=["API Information"],
    summary="Get API version information",
)
def api_version():
    """
    Return information about the current API version.
    """

    return {
        "success": True,
        "message": "Welcome to JobConnect API",
        "version": "v1",
        "status": "active",
    }


# =========================================================
# 3. BUSINESS MODULE ROUTERS
# =========================================================

# Individual module routers will be registered here later.
#
# Planned integrations:
#
# Authentication
api_router.include_router(auth_router)
api_router.include_router(candidates_router)
api_router.include_router(companies_router)
api_router.include_router(jobs_router)
api_router.include_router(interviews_router)
api_router.include_router(notifications_router)
api_router.include_router(admin_router)
api_router.include_router(applications_router)

# Other module routers will be integrated as they are implemented.
# Candidates
# Recruiters
# Companies
# Jobs
# Applications
# Interviews
# Notifications
# Reviews
# Administration
