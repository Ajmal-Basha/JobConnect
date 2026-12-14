# JobConnect – Full-Stack Job Portal

**Connecting Talent with Opportunities.**

JobConnect is a full-stack job portal application designed to connect job seekers, recruiters and companies through a centralized recruitment platform.

The goal is to simplify the recruitment process by providing dedicated workflows for candidates, recruiters and administrators.

> **Development status:** The project foundation, database integration and authentication workflow have been implemented. Candidate, job, application and other recruitment workflows are being developed incrementally.

## Project Overview

JobConnect is designed around three primary user roles:

- **Candidates:** Manage professional profiles, upload resumes, search for jobs and apply for opportunities.
- **Recruiters:** Manage company information, publish job openings and review applications.
- **Administrators:** Manage users and oversee platform operations.

The application follows a modular monolith architecture, with the frontend and backend maintained in a single repository.

## Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| React | User interface development |
| JavaScript | Frontend programming |
| HTML5 | Page structure |
| CSS3 | Styling and responsive layouts |
| Vite | Frontend development and build tool |
| Axios | HTTP communication |
| React Router DOM | Client-side routing |

### Backend

| Technology | Purpose |
|---|---|
| Python 3.14 | Backend programming |
| FastAPI | REST API development |
| Uvicorn | ASGI application server |
| SQLAlchemy 2.0 | Database ORM |
| Pydantic | Data validation and serialization |
| Pydantic Settings | Environment configuration |
| Psycopg 3 | PostgreSQL connectivity |
| Alembic | Database migrations |
| PyJWT | JWT authentication |
| pwdlib with Argon2 | Password hashing |

### Database and Development Tools

| Technology | Purpose |
|---|---|
| PostgreSQL 18 | Relational database |
| uv | Python dependency and environment management |
| npm | Frontend package management |
| pytest | Automated testing |
| HTTPX | API testing |
| Ruff | Python linting |
| Docker Compose | Application orchestration |
| Git and GitHub | Version control and source hosting |
| draw.io | Database ER diagram design |

## Architecture

JobConnect follows a **Modular Monolith Architecture**.

The frontend and backend are maintained in a monorepo.

```text
                    JobConnect
                        |
              ---------------------
              |                   |
           Frontend             Backend
              |                   |
         React + Vite           FastAPI
              |                   |
          Axios Client ------> REST API
                                  |
                             SQLAlchemy
                                  |
                              PostgreSQL
```

The backend is organized into functional modules. This keeps related models, schemas, services and API endpoints together while allowing the application to run as a single backend service.

## Application Modules

The planned application is divided into the following modules:

| No. | Module | Responsibility |
|---:|---|---|
| 1 | Authentication and Authorization | Registration, login, token management and access control |
| 2 | Candidate Management | Candidate profiles, skills, education, experience and resumes |
| 3 | Recruiter Management | Recruiter profiles and recruiter operations |
| 4 | Company Management | Company information and memberships |
| 5 | Job Management | Job creation, publishing, updating and searching |
| 6 | Application Management | Job applications and application tracking |
| 7 | Interview Management | Interview scheduling and recruitment workflows |
| 8 | Notifications | Platform notifications and updates |
| 9 | Administration | Administrative operations |

These modules represent the planned application scope; implementation is progressing module by module.

## Database Design

The relational database was designed using **Crow's Foot Notation**.

The approved database design contains:

- 26 application tables.
- 43 relationships.
- 6 Entity Relationship Diagrams.

The database covers authentication, candidate profiles, companies, jobs, applications, interviews, notifications and administration.

### Database Tools

- PostgreSQL for relational data storage.
- SQLAlchemy 2.0 for ORM mapping.
- Alembic for database schema migrations.

The current SQLAlchemy metadata registers all 26 tables. Alembic's schema check reports no new upgrade operations against the configured development database.

### ER Diagram Documentation

Database design files are maintained under:

`docs/database/erd/files/`

The documentation includes the master ERD, module-specific diagrams and supporting database design files.

## Implemented Features

### 1. Authentication and Authorization

The authentication module currently supports:

- Candidate and recruiter registration.
- Password hashing using Argon2.
- Password verification.
- JWT access-token generation and validation.
- Refresh-token generation and rotation.
- Refresh-token revocation during logout.
- Detection of refresh-token reuse.
- Email verification using secure, time-limited tokens.
- Resending email verification requests.
- Rejection of login attempts from unverified or inactive accounts.
- Authenticated-user dependency and role-based access checks.

### 2. Database Integration

- PostgreSQL database configuration.
- SQLAlchemy engine and session management.
- Centralized database session dependency.
- SQLAlchemy models for the application database.
- Alembic migration configuration.
- Development and test database support.

### 3. Candidate Profile and Resume Management

- Candidate profile retrieval and update.
- Professional headline, location, biography, date of birth and experience fields.
- LinkedIn, GitHub and portfolio URL validation.
- Resume upload for PDF, DOC and DOCX files.
- Configurable resume storage and upload-size limit.
- Resume listing, download, deletion and default-resume selection.
- Candidate-role authorization for all candidate endpoints.
- React candidate workspace with login, registration, profile editing and resume management.
- Frontend authentication-token persistence and automatic refresh-token rotation.

### 4. Backend Foundation

- FastAPI application initialization.
- Central API router.
- Environment-based application configuration.
- CORS configuration.
- Centralized logging.
- Custom application exceptions.
- Consistent API error responses.
- Application health-check endpoints.

### 5. Automated Testing

The backend uses pytest for unit and integration testing.

**Latest verified result: 114 tests passed.**

Run the test suite from the `backend` directory:

```powershell
uv run python -m pytest -q
```

## Development Progress

| Area | Status |
|---|---|
| Physical database design and ER diagrams | Completed |
| Frontend and backend initialization | Completed |
| FastAPI foundation | Completed |
| Application configuration | Completed |
| PostgreSQL integration | Completed |
| SQLAlchemy model registration | Completed |
| Alembic migration setup | Completed |
| Authentication and authorization | Implemented |
| Email verification | Implemented |
| Candidate profile and resume APIs | Implemented |
| Candidate profile/resume frontend | Implemented |
| Remaining recruitment modules | Planned |
| Remaining frontend/backend integration | Planned |
| Docker-based deployment | Planned |
| Production hosting | Planned |

## Getting Started

### Prerequisites

Install the following tools:

- Python 3.14
- uv
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the Repository

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd JobConnect
```

### 2. Configure Environment Variables

Create a local environment file from the example:

```powershell
Copy-Item .env.example .env
```

Update the local `.env` file with your PostgreSQL credentials and a secure JWT secret.

Do not commit `.env` to version control.

### 3. Set Up the Backend

```powershell
cd backend
uv sync
```

### 4. Apply Database Migrations

Ensure PostgreSQL is running and the configured database exists.

```powershell
uv run python -m alembic upgrade head
```

### 5. Start the Backend

```powershell
uv run uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

### 6. API Documentation

FastAPI Swagger UI:

`http://127.0.0.1:8000/docs`

ReDoc:

`http://127.0.0.1:8000/redoc`

Health check:

`http://127.0.0.1:8000/health`

### 7. Frontend

The React and Vite frontend has been initialized. Full application workflows and backend integration are part of the ongoing development.

## Security Considerations

- Passwords are stored using Argon2 hashing.
- JWT secrets and database credentials are managed through environment variables.
- Refresh tokens and email verification tokens are stored as hashes.
- Email verification is required before login.
- Refresh-token rotation and revocation are implemented.
- Sensitive configuration files are excluded through `.gitignore`.

## Planned Development

The remaining development work includes:

1. Recruiter and company management workflows.
2. Job posting and search APIs.
3. Job application workflows.
4. Interview scheduling.
5. Notification management.
6. Administrative functionality.
7. Remaining React frontend development and API integration.
8. Additional automated testing and security reviews.
9. Docker Compose configuration.
10. CI/CD pipeline.
11. Cloud deployment and production hosting.

## Development Approach

The project is being developed incrementally, with emphasis on:

- Modular and maintainable code.
- Database normalization and integrity.
- Secure authentication and authorization.
- API-driven application design.
- Automated testing.
- Version control and documentation.
- Deployment readiness.

---

**JobConnect – Connecting Talent with Opportunities.**