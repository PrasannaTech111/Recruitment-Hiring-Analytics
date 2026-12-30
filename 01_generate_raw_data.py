"""
STEP 2: Create the raw, messy data — on purpose.

In a real job, data never arrives clean. It comes from different systems
that don't agree on column names, date formats, or even how to spell
"LinkedIn." This script creates three such files, simulating:

  1. ats_export.csv      -> the company's own Applicant Tracking System
  2. jobboard_leads.csv  -> a job board's export (different column names,
                            different date format, inconsistent casing,
                            and SOME overlap/duplication with the ATS data)
  3. internal_tracking.csv -> a recruiter's manually-kept spreadsheet
                            (missing values, free-text notes)

Plus one clean-ish lookup file: jobs.csv (job postings).

This is the "raw_data/" folder — nothing here is clean yet. Cleaning
happens in the next script.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

rng = np.random.default_rng(7)

# ---------------------------------------------------------------
# JOBS (lookup table — reasonably clean, comes from the internal system)
# ---------------------------------------------------------------
departments = ["Engineering", "Sales", "Data", "Customer Success", "Product", "Marketing"]
job_titles = {
    "Engineering": ["Backend Engineer", "Frontend Engineer", "QA Engineer", "DevOps Engineer"],
    "Sales": ["SDR", "Account Executive", "Sales Manager"],
    "Data": ["Data Analyst", "Data Scientist", "Analytics Engineer"],
    "Customer Success": ["CS Associate", "CS Manager"],
    "Product": ["Product Analyst", "Product Manager"],
    "Marketing": ["Marketing Analyst", "Content Marketer"],
}

n_jobs = 30
start = datetime(2025, 1, 1)
job_rows = []
for jid in range(1, n_jobs + 1):
    dept = rng.choice(departments)
    title = rng.choice(job_titles[dept])
    posted = start + timedelta(days=int(rng.integers(0, 320)))
    job_rows.append({
        "job_code": f"JOB-{jid:03d}",
        "job_title": title,
        "department": dept,
        "posted_date": posted.date().isoformat(),
        "is_technical": dept in ("Engineering", "Data"),
    })
jobs = pd.DataFrame(job_rows)
jobs.to_csv("../raw_data/jobs.csv", index=False)

# ---------------------------------------------------------------
# Build the "true" underlying candidate/application data first,
# THEN scatter it messily across three source files, the way real
# overlapping systems would.
# ---------------------------------------------------------------
sources = ["LinkedIn", "Referral", "Job Board", "Career Site", "Agency", "Campus Drive"]
source_weights = [0.30, 0.12, 0.26, 0.16, 0.09, 0.07]
source_quality = {"LinkedIn": 3.0, "Referral": 10.0, "Job Board": 0.0,
                   "Career Site": 1.0, "Agency": -4.0, "Campus Drive": 2.0}

records = []
app_id = 1
for _, job in jobs.iterrows():
    n_applicants = int(rng.integers(20, 70))
    posted = datetime.fromisoformat(job["posted_date"])
    for _ in range(n_applicants):
        source = rng.choice(sources, p=source_weights)
        applied_date = posted + timedelta(days=int(rng.integers(0, 45)))
        score = float(np.clip(rng.normal(62, 14) + source_quality[source], 1, 99))

        p_screen = np.clip(0.25 + score / 200, 0.05, 0.95)
        screened = rng.random() < p_screen
        interviewed = offered = hired = False
        offer_accepted = None
        decision_date = None
        ttf = None

        if screened:
            interviewed = rng.random() < np.clip(0.20 + score / 180, 0.05, 0.9)
            if interviewed:
                offered = rng.random() < np.clip(0.15 + score / 220, 0.05, 0.8)
                if offered:
                    bias = {"Referral": 0.18, "Campus Drive": 0.10, "Agency": -0.12}.get(source, 0.0)
                    offer_accepted = rng.random() < np.clip(0.62 + bias, 0.2, 0.95)
                    hired = bool(offer_accepted)
                    ttf = int(rng.integers(10, 60))
                    decision_date = applied_date + timedelta(days=ttf)
                    if applied_date.month in (10, 11, 12):
                        ttf = int(ttf * rng.uniform(1.4, 2.0))
                        decision_date = applied_date + timedelta(days=ttf)

        records.append({
            "app_id": app_id, "job_code": job["job_code"], "candidate_name": f"Candidate {app_id}",
            "candidate_email": f"candidate{app_id}@mailbox.com", "source": source,
            "applied_date": applied_date.date(), "ai_score": round(score, 1),
            "screened": screened, "interviewed": interviewed, "offered": offered,
            "offer_accepted": offer_accepted, "hired": hired,
            "decision_date": decision_date.date() if decision_date else None,
            "time_to_hire_days": ttf, "recruiter": rng.choice(["Asha K.", "Rahul M.", "Divya S.", "Vikram P."]),
        })
        app_id += 1

truth = pd.DataFrame(records)

# ---------------------------------------------------------------
# SOURCE 1: ats_export.csv — ~70% of records, clean-ish column names
# ---------------------------------------------------------------
ats = truth.sample(frac=0.72, random_state=1).copy()
ats = ats[["app_id", "candidate_name", "candidate_email", "job_code", "applied_date",
           "source", "ai_score", "screened", "interviewed", "offered", "hired"]]
ats.to_csv("../raw_data/ats_export.csv", index=False)

# ---------------------------------------------------------------
# SOURCE 2: jobboard_leads.csv — overlapping subset (duplicates some
# ATS rows -- a real job board DOES re-report applicants already in
# the ATS), different column names, DD/MM/YYYY dates, inconsistent
# capitalization of "source", missing emails sometimes.
# ---------------------------------------------------------------
jb = truth.sample(frac=0.45, random_state=2).copy()

def messy_source(s):
    variants = {"LinkedIn": ["linkedin", "LinkedIn ", "LINKEDIN"],
                "Job Board": ["job board", "Job-Board", "JobBoard"],
                "Career Site": ["career site", "Career_Site"],
                "Referral": ["referral", "Referral "],
                "Agency": ["agency", "AGENCY"],
                "Campus Drive": ["campus drive", "Campus-Drive"]}
    return rng.choice(variants.get(s, [s]))

jb_out = pd.DataFrame({
    "AppID": jb["app_id"],
    "Name": jb["candidate_name"],
    "Email": [e if rng.random() > 0.15 else "" for e in jb["candidate_email"]],
    "JobID": jb["job_code"],
    "DateApplied": pd.to_datetime(jb["applied_date"]).dt.strftime("%d/%m/%Y"),
    "Channel": [messy_source(s) for s in jb["source"]],
    "Score": jb["ai_score"],
    "Hired": jb["hired"].map({True: "Y", False: "N"}),
})
jb_out.to_csv("../raw_data/jobboard_leads.csv", index=False)

# ---------------------------------------------------------------
# SOURCE 3: internal_tracking.csv — recruiter's manual sheet.
# Has the fields the other two DON'T have (offer_accepted detail,
# time-to-hire, recruiter, free-text notes) but only for applicants
# who reached at least the interview stage -- and it's patchy
# (missing values, inconsistent blanks).
# ---------------------------------------------------------------
it = truth[truth["interviewed"] == True].copy()
it_out = pd.DataFrame({
    "application_id": it["app_id"],
    "recruiter": it["recruiter"],
    "offer_extended": it["offered"].map({True: "Yes", False: "No"}),
    "offer_accepted": it["offer_accepted"].map({True: "Yes", False: "No", None: ""}).fillna(""),
    "time_to_hire_days": it["time_to_hire_days"].apply(lambda x: "" if pd.isna(x) else int(x)),
    "notes": "",
})
# sprinkle some genuinely missing/blank recruiter names (realistic mess)
mask = rng.random(len(it_out)) < 0.05
it_out.loc[mask, "recruiter"] = ""
it_out.to_csv("../raw_data/internal_tracking.csv", index=False)

print("Raw (messy) files created:")
print(" - raw_data/jobs.csv            ", jobs.shape)
print(" - raw_data/ats_export.csv      ", ats.shape)
print(" - raw_data/jobboard_leads.csv  ", jb_out.shape)
print(" - raw_data/internal_tracking.csv", it_out.shape)
print("\n'True' total unique applications (for later cleaning check):", truth["app_id"].nunique())
