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

## How this maps to the actual job description

| What the job asks for | Where this project proves it |
|---|---|
| Collect, clean and organise data from the hiring platform, job boards and internal tools | `raw_data/` (3 messy sources) → `scripts/02_clean_and_build_db.py` |
| Write SQL queries to answer questions from product, sales and customer teams | `sql/queries.sql` — each query framed as a specific stakeholder's question |
| Build and maintain reports and dashboards | `dashboard.html`, `excel/Recruitment_Analytics.xlsx` |
| Track applicants per job, time to hire, source of hire, offer acceptance | Covered directly — see Q1–Q4 in `sql/queries.sql` |
| Spot trends and unusual patterns, explain in plain language | A genuine Oct/Nov time-to-hire anomaly, flagged and explained in `docs/WEEKLY_HIRING_REPORT.md` |
| Prepare short weekly/monthly reports for leadership | `docs/WEEKLY_HIRING_REPORT.md` |
| Help customers understand their own hiring reports | `docs/CUSTOMER_SUPPORT_EXAMPLE.md` |
| Keep data accurate, documented and easy to use | `docs/DATA_DICTIONARY.md` |
| *(AI screening evaluation — deliberately NOT covered here)* | See Project 2 — a dedicated model-evaluation project |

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
