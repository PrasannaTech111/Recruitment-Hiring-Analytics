# Data Dictionary — Recruitment Analytics Database

This documents every table so anyone on the team (not just the person who
built it) can use this data correctly. This exists because "keep our data
accurate, documented and easy for others to use" is a listed responsibility
for this role — not an afterthought.

## `jobs`
Job postings. One row per job.

| Column | Type | Description |
|---|---|---|
| `job_code` | TEXT (primary key) | Unique job identifier, e.g. `JOB-001` |
| `job_title` | TEXT | Role title |
| `department` | TEXT | Owning department |
| `posted_date` | DATE | When the job was posted |
| `is_technical` | BOOLEAN | True for Engineering/Data roles — used to check if AI screening behaves differently for technical vs non-technical roles |

## `candidates`
One row per unique person who applied (deduplicated across sources — see note below).

| Column | Type | Description |
|---|---|---|
| `candidate_id` | INTEGER (primary key) | Unique candidate identifier |
| `candidate_name` | TEXT | Candidate's name |
| `candidate_email` | TEXT | Contact email (backfilled from a generated placeholder where the job-board export had it blank) |

## `applications`
One row per job application. This is the central table most queries join through.

| Column | Type | Description |
|---|---|---|
| `application_id` | INTEGER (primary key) | Unique application identifier |
| `candidate_id` | INTEGER (foreign key → candidates) | Who applied |
| `job_code` | TEXT (foreign key → jobs) | Which job |
| `applied_date` | DATE | Date applied (standardized — source files used two different date formats) |
| `source` | TEXT | Where the applicant came from: LinkedIn, Referral, Job Board, Career Site, Agency, Campus Drive (standardized — source files spelled these inconsistently) |
| `ai_score` | REAL | AI screening score, 0–100 |
| `screened` | BOOLEAN | Whether the application passed initial screening |

## `interviews`
One row per application that reached the interview stage.

| Column | Type | Description |
|---|---|---|
| `application_id` | INTEGER (primary key, foreign key → applications) | Which application |
| `recruiter` | TEXT | Recruiter who ran the interview. `"Unknown"` means the internal tracking sheet had this blank — **not** that no recruiter was involved. |

## `offers`
One row per application that received an offer.

| Column | Type | Description |
|---|---|---|
| `application_id` | INTEGER (primary key, foreign key → applications) | Which application |
| `offer_accepted` | BOOLEAN | Whether the candidate accepted |
| `hired` | BOOLEAN | Whether they were ultimately hired (same as offer_accepted in this dataset, kept as a separate column intentionally — in a real system these could diverge, e.g. an accepted offer later falling through before day one) |
| `time_to_hire_days` | REAL | Days from application to hiring decision |

## Known data-quality notes (documented, not hidden)
- Source data combines three exports: `ats_export.csv`, `jobboard_leads.csv`, `internal_tracking.csv`. The job board file re-reports some applicants already present in the ATS export; **396 duplicate records were identified and removed** during cleaning (see `scripts/02_clean_and_build_db.py`).
- `recruiter = "Unknown"` and `source` values are standardized during cleaning; see that script for the exact mapping used, so the logic is auditable, not a black box.
- All data in this project is **synthetic** — generated to resemble realistic recruitment patterns, not any real company's data.

## How to regenerate everything
```bash
cd scripts
python3 01_generate_raw_data.py
python3 02_clean_and_build_db.py
python3 03_sql_queries.py
python3 04_charts.py
python3 05_build_excel.py
```
