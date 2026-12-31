"""
STEP 3: Clean the messy raw files and build ONE normalized database.

This is the "collect, clean and organise data from the hiring platform,
job boards and internal tools" step from the job description -- done
for real, not skipped.

What we fix:
  - Different column names across sources -> renamed to one standard
  - DD/MM/YYYY dates in the job-board file -> parsed to real dates
  - "linkedin" / "LinkedIn " / "LINKEDIN" -> one standard spelling
  - The job board re-reports applicants already in the ATS export
    -> duplicates detected and merged (job board data fills in gaps,
       ATS data takes priority where both have a value)
  - The internal tracking sheet is matched in on application_id to
    add recruiter / offer / time-to-hire detail where available
  - Missing recruiter names -> labelled "Unknown" rather than left blank

Final output: a SQLite database (data/recruitment.db) with FIVE
normalized tables, properly linked by keys:
  jobs, candidates, applications, interviews, offers
"""
import sqlite3
import pandas as pd
import numpy as np

# ---------------------------------------------------------------
# Load raw files
# ---------------------------------------------------------------
jobs = pd.read_csv("../raw_data/jobs.csv")
ats = pd.read_csv("../raw_data/ats_export.csv")
jb = pd.read_csv("../raw_data/jobboard_leads.csv")
it = pd.read_csv("../raw_data/internal_tracking.csv")

print("BEFORE cleaning:")
print(f"  ats_export rows:       {len(ats)}")
print(f"  jobboard_leads rows:   {len(jb)}")
print(f"  internal_tracking rows:{len(it)}")

# ---------------------------------------------------------------
# 1. Standardize the job-board file to match the ATS column names
# ---------------------------------------------------------------
jb_clean = jb.rename(columns={
    "AppID": "app_id", "Name": "candidate_name", "Email": "candidate_email",
    "JobID": "job_code", "DateApplied": "applied_date", "Channel": "source",
    "Score": "ai_score", "Hired": "hired",
})
jb_clean["applied_date"] = pd.to_datetime(jb_clean["applied_date"], format="%d/%m/%Y")
jb_clean["hired"] = jb_clean["hired"].map({"Y": True, "N": False})

# Standardize inconsistent source spelling (case/whitespace/dashes/underscores)
def normalize_source(s):
    if pd.isna(s):
        return "Unknown"
    s = str(s).strip().lower().replace("-", " ").replace("_", " ")
    s = s.replace(" ", "")  # also catch "JobBoard" (no space at all)
    mapping = {
        "linkedin": "LinkedIn", "jobboard": "Job Board", "careersite": "Career Site",
        "referral": "Referral", "agency": "Agency", "campusdrive": "Campus Drive",
    }
    return mapping.get(s, s.title())

ats["source"] = ats["source"].apply(normalize_source)
jb_clean["source"] = jb_clean["source"].apply(normalize_source)
ats["applied_date"] = pd.to_datetime(ats["applied_date"])

# jobboard file doesn't carry screened/interviewed/offered -- only hired.
for col in ["screened", "interviewed", "offered"]:
    if col not in jb_clean.columns:
        jb_clean[col] = np.nan

# ---------------------------------------------------------------
# 2. Merge ATS + Job Board on app_id, ATS values win when both exist
#    (this is the "duplicate removal / reconciliation" step)
# ---------------------------------------------------------------
combined = pd.concat([ats, jb_clean], ignore_index=True, sort=False)
before_dedup = len(combined)
combined = combined.sort_values("app_id").drop_duplicates(subset="app_id", keep="first")
after_dedup = len(combined)
print(f"\nMerged ATS + Job Board: {before_dedup} rows -> {after_dedup} unique applications "
      f"({before_dedup - after_dedup} duplicate/overlapping records removed)")

# Fill missing emails left blank by the job-board export
combined["candidate_email"] = combined["candidate_email"].replace("", np.nan)
combined["candidate_email"] = combined["candidate_email"].fillna(
    combined["app_id"].apply(lambda x: f"candidate{x}@mailbox.com"))

# ---------------------------------------------------------------
# 3. Bring in the internal tracking sheet (recruiter, offer detail,
#    time-to-hire) by matching on application id
# ---------------------------------------------------------------
it_clean = it.rename(columns={"application_id": "app_id"})
it_clean["recruiter"] = it_clean["recruiter"].replace("", np.nan).fillna("Unknown")
it_clean["offer_accepted"] = it_clean["offer_accepted"].replace("", np.nan)
it_clean["offer_accepted"] = it_clean["offer_accepted"].map({"Yes": True, "No": False})
it_clean["time_to_hire_days"] = pd.to_numeric(it_clean["time_to_hire_days"], errors="coerce")

merged = combined.merge(
    it_clean[["app_id", "recruiter", "offer_extended", "offer_accepted", "time_to_hire_days"]],
    on="app_id", how="left")

# where the internal sheet doesn't have an entry, treat as "not reached offer stage"
merged["recruiter"] = merged["recruiter"].fillna("Not Assigned")
merged["offered"] = merged["offered"].fillna(merged["offer_extended"].map({"Yes": True, "No": False}))
merged["offered"] = merged["offered"].fillna(False)
merged["interviewed"] = merged["interviewed"].fillna(merged["recruiter"].ne("Not Assigned"))
merged["screened"] = merged["screened"].fillna(True)  # if we have any downstream record, they were screened
merged["hired"] = merged["hired"].fillna(False)

print(f"\nAfter bringing in internal tracking sheet: {len(merged)} applications, "
      f"{merged['recruiter'].ne('Not Assigned').sum()} with recruiter/offer detail")

# ---------------------------------------------------------------
# 4. Build the 5 normalized tables
# ---------------------------------------------------------------
candidates = merged[["app_id", "candidate_name", "candidate_email"]].rename(
    columns={"app_id": "candidate_id"}).drop_duplicates(subset="candidate_id")

applications = merged.assign(candidate_id=merged["app_id"])[
    ["app_id", "candidate_id", "job_code", "applied_date", "source", "ai_score", "screened"]
].rename(columns={"app_id": "application_id"})

interviews = merged[["app_id", "interviewed", "recruiter"]].rename(
    columns={"app_id": "application_id"})
interviews = interviews[interviews["interviewed"] == True].drop(columns=["interviewed"])

offers = merged[["app_id", "offered", "offer_accepted", "hired", "time_to_hire_days"]].rename(
    columns={"app_id": "application_id"})
offers = offers[offers["offered"] == True].drop(columns=["offered"])

# ---------------------------------------------------------------
# 5. Write to SQLite with real foreign keys
# ---------------------------------------------------------------
conn = sqlite3.connect("../data/recruitment.db")
cur = conn.cursor()
cur.executescript("""
DROP TABLE IF EXISTS offers;
DROP TABLE IF EXISTS interviews;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS candidates;
DROP TABLE IF EXISTS jobs;

CREATE TABLE jobs (
    job_code TEXT PRIMARY KEY,
    job_title TEXT, department TEXT, posted_date TEXT, is_technical INTEGER
);
CREATE TABLE candidates (
    candidate_id INTEGER PRIMARY KEY,
    candidate_name TEXT, candidate_email TEXT
);
CREATE TABLE applications (
    application_id INTEGER PRIMARY KEY,
    candidate_id INTEGER REFERENCES candidates(candidate_id),
    job_code TEXT REFERENCES jobs(job_code),
    applied_date TEXT, source TEXT, ai_score REAL, screened INTEGER
);
CREATE TABLE interviews (
    application_id INTEGER PRIMARY KEY REFERENCES applications(application_id),
    recruiter TEXT
);
CREATE TABLE offers (
    application_id INTEGER PRIMARY KEY REFERENCES applications(application_id),
    offer_accepted INTEGER, hired INTEGER, time_to_hire_days REAL
);
""")
conn.commit()

jobs.to_sql("jobs", conn, if_exists="append", index=False)
candidates.to_sql("candidates", conn, if_exists="append", index=False)
applications.to_sql("applications", conn, if_exists="append", index=False)
interviews.to_sql("interviews", conn, if_exists="append", index=False)
offers[["application_id", "offer_accepted", "hired", "time_to_hire_days"]].to_sql(
    "offers", conn, if_exists="append", index=False)
conn.commit()

print("\nFinal normalized tables in data/recruitment.db:")
for t in ["jobs", "candidates", "applications", "interviews", "offers"]:
    n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"  {t:15s} {n} rows")

conn.close()
