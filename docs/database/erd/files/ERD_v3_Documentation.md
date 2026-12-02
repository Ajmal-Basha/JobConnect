# Job Portal ERD — Version 3 documentation

Source: `*_erd_v1_3.drawio` (the `_1` uploads are byte-identical). All names, types and constraints are verbatim from the source. Cardinality is derived from FK nullability and uniqueness and matches the source arrows for all 43 relationships.

## Diagrams and entities

### Master ERD — `job_portal_master_erd_v3` (2376×1746 px, 43 relationships, 43 connector crossings)
All 26 tables: `roles`, `email_verification_tokens`, `refresh_tokens`, `audit_logs`, `recruiter_profiles`, `candidate_profiles`, `jobs`, `notifications`, `interviews`, `application_status_history`, `company_members`, `companies`, `reviews`, `education`, `experience`, `candidate_skills`, `resumes`, `applications`, `saved_jobs`, `job_skills`, `job_categories`, `skills`, `users`, `employment_verifications`, `interview_experiences`, `recruitment_feedback`

### Authentication ERD — `job_portal_auth_erd_v3` (1188×576 px, 4 relationships, 0 connector crossings)
Module tables: `roles`, `users`, `email_verification_tokens`, `refresh_tokens`

Reference tables (owned elsewhere, PK only): none

### Company & Job ERD — `job_portal_company_job_erd_v3` (1782×828 px, 9 relationships, 1 connector crossings)
Module tables: `companies`, `recruiter_profiles`, `company_members`, `job_categories`, `skills`, `jobs`, `job_skills`

Reference tables (owned elsewhere, PK only): `users`

### Candidate ERD — `job_portal_candidate_erd_v3` (1782×765 px, 9 relationships, 0 connector crossings)
Module tables: `candidate_profiles`, `education`, `experience`, `resumes`, `candidate_skills`, `employment_verifications`

Reference tables (owned elsewhere, PK only): `companies`, `skills`, `users`

### Application & Recruitment ERD — `job_portal_application_erd_v3` (1782×846 px, 12 relationships, 4 connector crossings)
Module tables: `applications`, `saved_jobs`, `application_status_history`, `interviews`, `interview_experiences`, `recruitment_feedback`

Reference tables (owned elsewhere, PK only): `candidate_profiles`, `jobs`, `resumes`, `users`

### Communication & Administration ERD — `job_portal_communication_admin_erd_v3` (1188×819 px, 9 relationships, 0 connector crossings)
Module tables: `notifications`, `audit_logs`, `reviews`

Reference tables (owned elsewhere, PK only): `applications`, `candidate_profiles`, `companies`, `employment_verifications`, `interviews`, `jobs`, `users`

Rule: each relationship is drawn in the module that owns the FK (child) table; its parent appears there as a reference stub. The master shows all 43.

## Relationship summary

| # | Parent (referenced PK) | Child (FK) | Cardinality | Parent end | Module diagram |
|---|---|---|---|---|---|
| 1 | `roles.id` | `users.role_id` | 1:N | mandatory (FK NN) | Authentication |
| 2 | `users.id` | `email_verification_tokens.user_id` | 1:N | mandatory (FK NN) | Authentication |
| 3 | `users.id` | `refresh_tokens.user_id` | 1:N | mandatory (FK NN) | Authentication |
| 4 | `refresh_tokens.id` | `refresh_tokens.replaced_by_token_id` | 1:N | optional (FK NULL) | Authentication |
| 5 | `users.id` | `candidate_profiles.user_id` | 1:1 | mandatory (FK NN) | Candidate |
| 6 | `users.id` | `recruiter_profiles.user_id` | 1:1 | mandatory (FK NN) | Company & Job |
| 7 | `candidate_profiles.id` | `education.candidate_id` | 1:N | mandatory (FK NN) | Candidate |
| 8 | `candidate_profiles.id` | `experience.candidate_id` | 1:N | mandatory (FK NN) | Candidate |
| 9 | `candidate_profiles.id` | `resumes.candidate_id` | 1:N | mandatory (FK NN) | Candidate |
| 10 | `candidate_profiles.id` | `candidate_skills.candidate_id` | 1:N | mandatory (FK NN) | Candidate |
| 11 | `skills.id` | `candidate_skills.skill_id` | 1:N | mandatory (FK NN) | Candidate |
| 12 | `companies.id` | `company_members.company_id` | 1:N | mandatory (FK NN) | Company & Job |
| 13 | `recruiter_profiles.id` | `company_members.recruiter_id` | 1:N | mandatory (FK NN) | Company & Job |
| 14 | `companies.id` | `jobs.company_id` | 1:N | mandatory (FK NN) | Company & Job |
| 15 | `users.id` | `jobs.posted_by` | 1:N | mandatory (FK NN) | Company & Job |
| 16 | `users.id` | `jobs.approved_by` | 1:N | optional (FK NULL) | Company & Job |
| 17 | `job_categories.id` | `jobs.category_id` | 1:N | mandatory (FK NN) | Company & Job |
| 18 | `jobs.id` | `job_skills.job_id` | 1:N | mandatory (FK NN) | Company & Job |
| 19 | `skills.id` | `job_skills.skill_id` | 1:N | mandatory (FK NN) | Company & Job |
| 20 | `jobs.id` | `applications.job_id` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 21 | `candidate_profiles.id` | `applications.candidate_id` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 22 | `resumes.id` | `applications.resume_id` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 23 | `applications.id` | `application_status_history.application_id` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 24 | `users.id` | `application_status_history.changed_by` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 25 | `applications.id` | `interviews.application_id` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 26 | `users.id` | `interviews.scheduled_by` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 27 | `candidate_profiles.id` | `saved_jobs.candidate_id` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 28 | `jobs.id` | `saved_jobs.job_id` | 1:N | mandatory (FK NN) | Application & Recruitment |
| 29 | `users.id` | `notifications.user_id` | 1:N | mandatory (FK NN) | Communication & Administration |
| 30 | `jobs.id` | `notifications.job_id` | 1:N | optional (FK NULL) | Communication & Administration |
| 31 | `applications.id` | `notifications.application_id` | 1:N | optional (FK NULL) | Communication & Administration |
| 32 | `interviews.id` | `notifications.interview_id` | 1:N | optional (FK NULL) | Communication & Administration |
| 33 | `companies.id` | `reviews.company_id` | 1:N | mandatory (FK NN) | Communication & Administration |
| 34 | `candidate_profiles.id` | `reviews.candidate_id` | 1:N | mandatory (FK NN) | Communication & Administration |
| 35 | `users.id` | `audit_logs.user_id` | 1:N | optional (FK NULL) | Communication & Administration |
| 36 | `candidate_profiles.id` | `employment_verifications.candidate_id` | 1:N | mandatory (FK NN) | Candidate |
| 37 | `companies.id` | `employment_verifications.company_id` | 1:N | mandatory (FK NN) | Candidate |
| 38 | `users.id` | `employment_verifications.verified_by` | 1:N | optional (FK NULL) | Candidate |
| 39 | `employment_verifications.id` | `reviews.employment_verification_id` | 1:1 | mandatory (FK NN) | Communication & Administration |
| 40 | `users.id` | `reviews.moderated_by` | 1:N | optional (FK NULL) | Communication & Administration |
| 41 | `interviews.id` | `interview_experiences.interview_id` | 1:1 | mandatory (FK NN) | Application & Recruitment |
| 42 | `users.id` | `interview_experiences.moderated_by` | 1:N | optional (FK NULL) | Application & Recruitment |
| 43 | `applications.id` | `recruitment_feedback.application_id` | 1:1 | mandatory (FK NN) | Application & Recruitment |

Many-to-many relationships are resolved by junction tables: `company_members` (companies ↔ recruiter_profiles); `candidate_skills` (candidate_profiles ↔ skills); `job_skills` (jobs ↔ skills); `saved_jobs` (candidate_profiles ↔ jobs).

## Items to verify in the source (not changed or invented)

1. `reviews`: the composite FK to `employment_verifications` is described only as "composite FK"; member columns are not listed (only `employment_verification_id` is tagged `CFK1`). Likely (employment_verification_id, candidate_id, company_id) → employment_verifications(id, candidate_id, company_id) — confirm.
2. ON DELETE actions are stated for only a few FKs (RESTRICT / SET NULL); all others are unspecified in the source.
3. Status/type columns (e.g. `jobs.status`, `applications.status`) show no allowed-value domains in the diagrams.
4. `users.email` carries no UQ marker because uniqueness is a functional index on LOWER(email); kept as in source.
5. Source titles say "Phase 1.1" while README says Phase 1.2; the old master also carried a stale "23 entities / v1.2" note (dropped).

## Layout notes

- Table-level notes/constraints under each table are kept verbatim from the source.
- Relationship verb labels are omitted from the diagrams to keep them clean; they are in the CSV.
- The master has 43 connector crossings (no overlaps, none through tables). `users` is referenced by 14 relationships, which drives most of them.
- PDF/PNG are rendered by a custom renderer matching the .drawio geometry; draw.io draws its own native crow’s-foot markers, so symbol shapes may differ slightly when opened there.


## Employment Verification Status Specification

The `employment_verifications.verification_status` column
supports the following values:

| Status | Description |
|---|---|
| PENDING | Verification is awaiting administrator review. |
| VERIFIED | Employment details have been approved by an administrator. |
| REJECTED | Employment details have been rejected by an administrator. |

- Data type: VARCHAR(30)
- Nullable: NOT NULL
- Default: PENDING
- Database validation: CHECK constraint
- Authorization: Only ADMIN users can approve or reject verification records.

These status values are an approved application-level specification
decision made during implementation. They were not explicitly enumerated
in the original ERD.




## Database Design Revision History

### Version 3.1 — Employment Verification Status

Affected table: employment_verifications

Affected column: verification_status

Original Version 3:
- Data type: VARCHAR(30)
- Nullable: NOT NULL
- Default: PENDING
- Allowed status values were not explicitly listed.

Version 3.1:
- PENDING
- VERIFIED
- REJECTED

Database CHECK constraint:

CHECK (
    verification_status IN (
        'PENDING',
        'VERIFIED',
        'REJECTED'
    )
)

Unchanged:
- Total tables: 26
- Total relationships: 43
- Column names and data types
- Primary keys and foreign keys
- Relationship cardinalities
- Default value: PENDING

Reason:
The original ERD referred to a status domain in the specification
but did not explicitly list its allowed values. These values
were finalized during application implementation.

Updated diagrams:
- job_portal_candidate_erd_v3_1.drawio
- job_portal_master_erd_v3_1.drawio
