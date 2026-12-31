# Recruitment Intelligence & Hiring Analytics

A recruitment analytics project built on a simulated AI-recruitment-platform database — cleaning messy multi-source data, answering real hiring questions with SQL, and reporting results for both leadership and customers.

**[Live dashboard](#)** — open `dashboard.html`, or visit the GitHub Pages link once deployed.

> All data in this project is **synthetic** — generated to resemble realistic recruitment patterns, not any real company's data.

## The question this answers
*"Given a recruitment platform's hiring data, can I tell its team what's actually going on?"*

## What makes this different from a typical portfolio project
Most data projects start from one clean CSV. This one doesn't:

1. **Three messy, real-shaped raw sources** are merged and cleaned — an ATS export, a job-board export (different column names, DD/MM/YYYY dates, inconsistent spelling like "linkedin"/"LinkedIn "/"JobBoard"), and a recruiter's manual tracking sheet (missing values). 396 duplicate/overlapping records are identified and removed during cleaning — see [`scripts/02_clean_and_build_db.py`](scripts/02_clean_and_build_db.py).
2. **One normalized relational database**, not a flat table: `jobs → applications → candidates`, plus `interviews` and `offers`, with real foreign keys.
3. **SQL framed as actual stakeholder questions** (a PM, a salesperson, a recruiter manager, leadership) — not generic exploration. See [`sql/queries.sql`](sql/queries.sql).
4. **Two different audiences for the findings** — a [weekly hiring report](docs/WEEKLY_HIRING_REPORT.md) and a [customer-support example](docs/CUSTOMER_SUPPORT_EXAMPLE.md) — because explaining numbers to a founder and to a customer aren't the same task.
5. **Documented like a real system**, not just code — see the [data dictionary](docs/DATA_DICTIONARY.md).

## Recruitment Intelligence & Hiring Analytics

A recruitment analytics project built on a simulated AI-recruitment-platform database — cleaning messy multi-source data, answering real hiring questions with SQL, and reporting results for both leadership and customers.

**[Live dashboard](#)** — open `dashboard.html`, or visit the GitHub Pages link once deployed.

> All data in this project is **synthetic** — generated to resemble realistic recruitment patterns, not any real company's data.

## The question this answers
*"Given a recruitment platform's hiring data, can I tell its team what's actually going on?"*

## What makes this different from a typical portfolio project
Most data projects start from one clean CSV. This one doesn't:

1. **Three messy, real-shaped raw sources** are merged and cleaned — an ATS export, a job-board export (different column names, DD/MM/YYYY dates, inconsistent spelling like "linkedin"/"LinkedIn "/"JobBoard"), and a recruiter's manual tracking sheet (missing values). 396 duplicate/overlapping records are identified and removed during cleaning — see [`scripts/02_clean_and_build_db.py`](scripts/02_clean_and_build_db.py).
2. **One normalized relational database**, not a flat table: `jobs → applications → candidates`, plus `interviews` and `offers`, with real foreign keys.
3. **SQL framed as actual stakeholder questions** (a PM, a salesperson, a recruiter manager, leadership) — not generic exploration. See [`sql/queries.sql`](sql/queries.sql).
4. **Two different audiences for the findings** — a [weekly hiring report](docs/WEEKLY_HIRING_REPORT.md) and a [customer-support example](docs/CUSTOMER_SUPPORT_EXAMPLE.md) — because explaining numbers to a founder and to a customer aren't the same task.
5. **Documented like a real system**, not just code — see the [data dictionary](docs/DATA_DICTIONARY.md).

## What this project covers

| Responsibility | Where it shows up |
|---|---|
| Pulling together messy data from more than one source and cleaning it up | `raw_data/` (3 messy sources) → `scripts/02_clean_and_build_db.py` |
| Answering real questions with SQL — not just running generic queries | `sql/queries.sql` — each one framed around an actual question someone would ask |
| Putting together a report or dashboard people can actually use | `dashboard.html`, `excel/Recruitment_Analytics.xlsx` |
| Tracking the core hiring numbers — applicants per job, time to hire, source of hire, offer acceptance | See Q1–Q4 in `sql/queries.sql` |
| Catching something unusual in the data and explaining it plainly | A real Oct/Nov time-to-hire spike, flagged and explained in `docs/WEEKLY_HIRING_REPORT.md` |
| Writing a short report someone non-technical could read | `docs/WEEKLY_HIRING_REPORT.md` |
| Explaining a number to someone who isn't an analyst | `docs/CUSTOMER_SUPPORT_EXAMPLE.md` |
| Keeping the data documented so someone else could pick it up | `docs/DATA_DICTIONARY.md` |
| *(Evaluating AI/model scores against outcomes — that's a separate project, not this one)* | |

## Tech stack
Python (pandas, matplotlib), SQL (SQLite), Excel (openpyxl, live formulas — 1,097 formulas, zero errors), HTML/CSS.

## Run it yourself
```bash
pip install pandas numpy matplotlib openpyxl
cd scripts
python3 01_generate_raw_data.py
python3 02_clean_and_build_db.py
python3 03_sql_queries.py
python3 04_charts.py
python3 05_build_excel.py
cd .. && open dashboard.html
```

## Tech stack
Python (pandas, matplotlib), SQL (SQLite), Excel (openpyxl, live formulas — 1,097 formulas, zero errors), HTML/CSS.

## Run it yourself
```bash
pip install pandas numpy matplotlib openpyxl
cd scripts
python3 01_generate_raw_data.py
python3 02_clean_and_build_db.py
python3 03_sql_queries.py
python3 04_charts.py
python3 05_build_excel.py
cd .. && open dashboard.html
```
