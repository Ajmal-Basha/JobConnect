# JobConnect

**A full-stack job portal built with React, FastAPI, and PostgreSQL.**

JobConnect connects candidates, recruiters, and companies through a centralized recruitment platform. The project is being developed incrementally as a modular monolith, with a React frontend and a versioned FastAPI backend maintained in one repository.

> **Current development stage:** Project foundation, PostgreSQL integration, authentication, candidate profile/resume management, recruiter/company management, job posting/discovery, candidate applications/saved jobs, interview scheduling/feedback, in-app notifications, and administrative operations are implemented.

## Table of Contents

- [Project Goals](#project-goals)
- [Current Features](#current-features)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Repository Structure](#repository-structure)
- [Database Design](#database-design)
- [API Overview](#api-overview)
- [Getting Started](#getting-started)
- [Environment Configuration](#environment-configuration)
- [Testing and Quality Checks](#testing-and-quality-checks)
- [Development Status](#development-status)
- [Roadmap](#roadmap)
- [Security Notes](#security-notes)

## Project Goals

JobConnect is designed around three primary roles:

| Role | Responsibilities |
|---|---|
| Candidate | Maintain a professional profile, manage resumes, discover jobs, and apply for opportunities |
| Recruiter | Manage a company profile, publish jobs, and review candidates |
| Administrator | Manage platform users and oversee recruitment operations |

The application emphasizes:

- Secure authentication and authorization
- Normalized relational database design
- Modular backend services
- API-driven frontend development
- Automated backend testing
- Incremental, maintainable delivery

## Current Features

### Authentication and Authorization

- Candidate and recruiter registration
- Argon2 password hashing
- Email verification with secure, expiring tokens
- Verification-email resend
- JWT access-token authentication
- Refresh-token generation, rotation, and revocation
- Refresh-token reuse detection
- Login restrictions for inactive or unverified accounts
- Authenticated-user lookup
- Role-based endpoint authorization

### Candidate Profile Management

- Retrieve the authenticated candidate profile
- Update professional headline, location, biography, and date of birth
- Store total experience
- Validate LinkedIn, GitHub, and portfolio URLs
- Restrict profile operations to candidate users

### Resume Management

- Upload PDF, DOC, and DOCX resumes
- Configurable storage location and upload-size limit
- List candidate resumes
- Download a candidate-owned resume
- Set a default resume
- Delete a resume
- Automatically promote another resume when the default resume is deleted

### Candidate Frontend

- Candidate registration and sign-in
- Authentication-token persistence
- Automatic refresh-token rotation
- Responsive candidate dashboard
- Profile editing
- Resume upload, download, default selection, and deletion

### Recruiter and Company Management

- Recruiter registration and role-based workspace access
- Recruiter profile retrieval and updates
- Company creation with an automatic active owner membership
- Company listing, retrieval, and updates
- Company owner and administrator authorization
- Active company member listing
- Recruiter member assignment and removal
- Company verification status tracking

### Recruiter Frontend

- Account-type selection during registration
- Automatic role-based workspace routing
- Recruiter profile editing
- Company creation
- Recruiter company and verification-status overview

### Job Posting and Discovery

- Active job-category and professional-skill reference data
- Recruiter job creation and editing
- Draft, pending, published, rejected, and closed job statuses
- Job submission for administrator approval
- Administrator approval and rejection workflows
- Verified-company requirement before publication
- Public keyword, location, category, employment-type, and work-mode search
- Published job-detail retrieval
- Recruiter job overview and approval-status visibility

### Candidate Applications and Saved Jobs

- Apply to published jobs using a candidate-owned resume
- Prevent duplicate applications for the same job
- List candidate applications and their current status
- Record and retrieve application status history
- Withdraw submitted or active applications
- Save and unsave published jobs
- Prevent duplicate saved-job entries
- Candidate frontend controls for applying, saving, withdrawing, applications, and saved jobs

### Interview Scheduling and Feedback

- Recruiters schedule interviews for applications linked to their company
- Recruiters list interviews and update interview status
- Candidates list their scheduled and completed interviews
- Candidate interview experience submission with moderation
- Candidate recruitment-process feedback submission
- Interview completion updates application status history

### Notifications

- In-app notifications for submitted applications, recruiter application receipts, and application withdrawals
- Candidate notifications for interview scheduling and status changes
- Per-user notification listing, unread counts, and read/unread actions
- Candidate and recruiter notification panels

### Administrative Operations

- Admin overview metrics and user account activation/deactivation
- Company verification decisions with review metadata
- Existing pending-job approval and rejection workflow
- Moderation of company reviews and interview experiences
- Audit records for administrative decisions and user status changes
- Secure interactive command to provision an administrator account

### Backend Foundation

- FastAPI application initialization
- Versioned API routing
- PostgreSQL and SQLAlchemy integration
- Alembic migration support
- Environment-based configuration
- CORS configuration
- Centralized logging
- Consistent JSON error responses
- Application, database, and API health endpoints

## Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| React 19 | Component-based user interface |
| Vite | Development server and production build tool |
| JavaScript | Frontend application language |
| CSS3 | Responsive layout and component styling |
| Fetch API | Backend HTTP communication |
| React Router DOM | Routing dependency prepared for future page navigation |

### Backend

| Technology | Purpose |
|---|---|
| Python 3.12+ | Backend runtime (3.12–3.14) |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| SQLAlchemy 2.0 | Database ORM |
| Pydantic and Pydantic Settings | Validation and configuration |
| Psycopg 3 | PostgreSQL connectivity |
| Alembic | Database migrations |
| PyJWT | JWT creation and validation |
| pwdlib with Argon2 | Password hashing |
| python-multipart | Multipart resume uploads |

### Database and Development

| Technology | Purpose |
|---|---|
| PostgreSQL | Relational data storage |
| uv | Python dependency and environment management |
| npm | Frontend package management |
| pytest | Unit and integration testing |
| HTTPX | FastAPI test client transport |
| Ruff | Backend linting |
| ESLint | Frontend linting |
| Git and GitHub | Version control and source hosting |
| draw.io | Database ER diagram design |

## Architecture

JobConnect follows a modular monolith architecture:

```text
JobConnect
├── frontend/                 React and Vite application
└── backend/
    ├── app/
    │   ├── api/v1/           Versioned API registration
    │   ├── core/             Configuration, logging, exceptions
    │   ├── db/               Database session and model base
    │   └── modules/
    │       ├── auth/         Authentication and authorization
    │       ├── candidates/   Candidate profile and resume workflows
    │       ├── companies/    Recruiter profiles and company management
    │       └── jobs/         Job posting, approval, and discovery
    ├── alembic/              Database migrations
    └── tests/                Unit and integration tests
```

Request flow:

```text
React frontend
    → REST API (/api/v1)
    → FastAPI routers and services
    → SQLAlchemy ORM
    → PostgreSQL
```

The backend keeps models, schemas, services, and routes grouped by business module while running as one FastAPI service.

## Repository Structure

```text
JobConnect/
├── backend/
│   ├── app/
│   │   ├── api/v1/router.py
│   │   ├── core/
│   │   ├── db/
│   │   └── modules/
│   ├── alembic/
│   ├── tests/
│   ├── pyproject.toml
│   └── uv.lock
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── App.css
│   ├── package.json
│   └── .env.example
├── docs/database/erd/files/
├── .env.example
└── README.md
```

## Database Design

The database is designed using Crow's Foot notation and covers:

- Authentication and role management
- Candidate profiles and career history
- Recruiter profiles
- Companies and memberships
- Jobs and skills
- Applications and status history
- Interviews and feedback
- Notifications
- Reviews
- Audit logs

The design contains:

- 26 application tables
- 43 relationships
- 6 module-specific ER diagrams
- Alembic migrations for the initial schema and later phase constraints

Database documentation and editable diagram files are available under:

```text
docs/database/erd/files/
```

## API Overview

The backend is available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### Authentication endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Register a candidate or recruiter |
| POST | `/api/v1/auth/login` | Authenticate and receive tokens |
| POST | `/api/v1/auth/refresh` | Rotate refresh tokens |
| POST | `/api/v1/auth/logout` | Revoke a refresh token |
| GET | `/api/v1/auth/me` | Retrieve the authenticated user |
| POST | `/api/v1/auth/verify-email` | Verify an email address |
| POST | `/api/v1/auth/resend-verification` | Request a new verification email |

### Candidate endpoints

All candidate endpoints require a valid candidate access token.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/candidates/me/profile` | Retrieve candidate profile |
| PUT | `/api/v1/candidates/me/profile` | Update candidate profile |
| POST | `/api/v1/candidates/me/resumes` | Upload a resume |
| GET | `/api/v1/candidates/me/resumes` | List resumes |
| GET | `/api/v1/candidates/me/resumes/{id}/download` | Download a resume |
| PATCH | `/api/v1/candidates/me/resumes/{id}/default` | Set the default resume |
| DELETE | `/api/v1/candidates/me/resumes/{id}` | Delete a resume |

### Recruiter and company endpoints

All recruiter endpoints require a valid recruiter access token.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/companies/me/profile` | Retrieve recruiter profile |
| PUT | `/api/v1/companies/me/profile` | Update recruiter profile |
| POST | `/api/v1/companies` | Create a company |
| GET | `/api/v1/companies` | List the recruiter's companies |
| GET | `/api/v1/companies/{id}` | Retrieve a company |
| PUT | `/api/v1/companies/{id}` | Update a company |
| GET | `/api/v1/companies/{id}/members` | List active company members |
| POST | `/api/v1/companies/{id}/members` | Add a recruiter to a company |
| DELETE | `/api/v1/companies/{id}/members/{member_id}` | Remove a company member |

### Job endpoints

Public endpoints support published-job discovery. Recruiter and administrator endpoints require the matching access-token role.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/jobs/categories` | List active job categories |
| GET | `/api/v1/jobs/skills` | List professional skills |
| GET | `/api/v1/jobs` | Search published jobs |
| GET | `/api/v1/jobs/{id}` | Retrieve a published job |
| POST | `/api/v1/jobs` | Create a recruiter job draft |
| GET | `/api/v1/jobs/recruiter/me` | List recruiter company jobs |
| PUT | `/api/v1/jobs/{id}` | Edit a draft or rejected job |
| POST | `/api/v1/jobs/{id}/submit` | Submit a job for approval |
| POST | `/api/v1/jobs/{id}/close` | Close a pending or published job |
| GET | `/api/v1/jobs/admin/pending` | List jobs awaiting approval |
| POST | `/api/v1/jobs/{id}/review` | Approve or reject a pending job |

### Candidate application endpoints

All application and saved-job endpoints require a valid candidate access token.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/applications` | Apply to a published job |
| GET | `/api/v1/applications/me` | List candidate applications |
| GET | `/api/v1/applications/me/{id}` | Retrieve an application and status history |
| POST | `/api/v1/applications/me/{id}/withdraw` | Withdraw an application |
| POST | `/api/v1/saved-jobs/{job_id}` | Save a published job |
| GET | `/api/v1/saved-jobs` | List saved jobs |
| DELETE | `/api/v1/saved-jobs/{job_id}` | Remove a saved job |

### Interview endpoints

Recruiter endpoints require recruiter-role authorization. Candidate endpoints require candidate-role authorization.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/interviews/applications/{application_id}` | Schedule an application interview |
| GET | `/api/v1/interviews/recruiter/me` | List recruiter company interviews |
| PATCH | `/api/v1/interviews/{id}/status` | Update interview status and feedback |
| GET | `/api/v1/interviews/candidate/me` | List candidate interviews |
| POST | `/api/v1/interviews/{id}/experience` | Submit candidate interview experience |
| POST | `/api/v1/interviews/applications/{application_id}/feedback` | Submit recruitment-process feedback |

### Notification endpoints

All notification endpoints require an authenticated user and only return or modify that user's notifications.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/notifications/me` | List notifications; optional `unread_only` and `limit` query parameters |
| GET | `/api/v1/notifications/me/unread-count` | Retrieve unread notification count |
| PATCH | `/api/v1/notifications/me/{notification_id}/read` | Mark one notification as read |
| POST | `/api/v1/notifications/me/read-all` | Mark all notifications as read |

### Administration endpoints

All administration endpoints require an authenticated administrator account.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/admin/overview` | Retrieve platform counts and moderation queues |
| GET | `/api/v1/admin/users` | List accounts with optional role and active-status filters |
| PATCH | `/api/v1/admin/users/{user_id}/status` | Activate or deactivate an account |
| GET | `/api/v1/admin/companies` | List companies by verification status |
| PATCH | `/api/v1/admin/companies/{company_id}/verification` | Verify or reject a company |
| GET | `/api/v1/admin/reviews` | List company reviews by moderation status |
| PATCH | `/api/v1/admin/reviews/{review_id}/moderation` | Approve or reject a review |
| GET | `/api/v1/admin/interview-experiences` | List interview experiences by moderation status |
| PATCH | `/api/v1/admin/interview-experiences/{id}/moderation` | Approve or reject interview experience |

Create the initial admin account from the backend directory after migrations and role seeding:

```powershell
uv run python -m app.db.create_admin
```

The command prompts for the admin name, email, and password without exposing the password in shell history. Public registration does not permit the ADMIN role.

### Health endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome response |
| GET | `/health` | Application health |
| GET | `/db-health` | Database connectivity |

## Getting Started

### Prerequisites

Install:

- Python 3.12, 3.13, or 3.14
- uv
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the repository

```powershell
git clone https://github.com/Ajmal-Basha/JobConnect.git
cd JobConnect
```

### 2. Configure the backend

Create the project-root `.env` file:

```powershell
Copy-Item .env.example .env
```

Update database credentials, JWT secret, frontend origin, and resume storage settings.

### 3. Set up PostgreSQL

Create the development database configured in `.env`, for example:

```text
jobconnect_db
```

The database user must have permission to create and modify tables.

### 4. Install backend dependencies

```powershell
cd backend
uv sync
```

### 5. Apply database migrations

```powershell
uv run python -m alembic upgrade head
```

### 6. Seed roles and job reference data

```powershell
uv run python -m app.db.seeds.run
```

### 7. Start the backend

```powershell
uv run uvicorn app.main:app --reload
```

The backend will be available at `http://127.0.0.1:8000`.

### 8. Configure the frontend

In a new terminal:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
```

The default frontend API URL is:

```text
http://localhost:8000/api/v1
```

### 9. Start the frontend

```powershell
npm run dev
```

The Vite development server normally runs at `http://localhost:5173`.

## Environment Configuration

### Backend `.env`

The backend loads configuration from the project-root `.env` file.

| Variable | Purpose |
|---|---|
| `APP_NAME` | Application name |
| `APP_ENV` | `development`, `testing`, or `production` |
| `DEBUG` | Enable development debugging |
| `DB_HOST` | PostgreSQL host |
| `DB_PORT` | PostgreSQL port |
| `DB_NAME` | Development database name |
| `DB_USER` | PostgreSQL user |
| `DB_PASSWORD` | PostgreSQL password |
| `JWT_SECRET_KEY` | JWT signing secret |
| `JWT_ALGORITHM` | JWT algorithm (`HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh-token lifetime |
| `FRONTEND_URL` | Allowed frontend origin |
| `RESUME_STORAGE_DIR` | Resume file storage directory |
| `RESUME_MAX_FILE_SIZE_MB` | Maximum resume upload size |
| `SMTP_*` | Optional email delivery configuration |

### Frontend `.env`

| Variable | Purpose |
|---|---|
| `VITE_API_URL` | Base URL for the FastAPI v1 API |

Never commit `.env` files or credentials.

## Testing and Quality Checks

### Backend tests

Run from the `backend` directory:

```powershell
uv run python -m pytest -q
```

Current verified result:

```text
128 passed
```

### Backend lint

```powershell
uv run ruff check .
```

### Frontend lint

```powershell
npm run lint
```

### Frontend production build

```powershell
npm run build
```

## Development Status

| Area | Status |
|---|---|
| Repository and project setup | Completed |
| Database design and ER diagrams | Completed |
| PostgreSQL and SQLAlchemy integration | Completed |
| Alembic migration setup | Completed |
| FastAPI foundation | Completed |
| Authentication and authorization | Completed |
| Email verification | Completed |
| Candidate profile APIs | Completed |
| Resume upload and management APIs | Completed |
| Candidate frontend workspace | Completed |
| Recruiter profile APIs | Completed |
| Company creation and management APIs | Completed |
| Company membership APIs | Completed |
| Recruiter frontend workspace | Completed |
| Job category and skill APIs | Completed |
| Recruiter job creation and editing | Completed |
| Job approval and publishing workflows | Completed |
| Public job search and detail APIs | Completed |
| Candidate and recruiter job frontend views | Completed |
| Candidate applications and saved jobs | Completed |
| Interviews and feedback | Completed |
| Notifications | Completed |
| Administration | Completed |
| Docker Compose | Planned |
| CI/CD | Planned |
| Cloud deployment | Planned |

## Roadmap

Job posting, discovery, candidate applications, saved jobs, interview scheduling/feedback, notifications, and administrative operations are complete.

Following phases:

1. Docker Compose and CI/CD
2. Production deployment and monitoring

## Security Notes

- Passwords are hashed using Argon2.
- JWT secrets and database credentials are loaded from environment variables.
- Refresh tokens and email verification tokens are stored as hashes.
- Email verification is required before login.
- Refresh-token rotation and reuse detection are implemented.
- Candidate endpoints require candidate-role authorization.
- Resume files are stored with generated names and restricted file types.
- Environment files and sensitive configuration are excluded by `.gitignore`.

## License

License information has not yet been added to this repository.

---

**JobConnect — Connecting Talent with Opportunities.**
