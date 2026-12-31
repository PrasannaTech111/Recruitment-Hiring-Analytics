"""
STEP 5: Charts for the dashboard and the leadership report.
"""
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3

plt.rcParams["figure.dpi"] = 150
conn = sqlite3.connect("../data/recruitment.db")

# 1. Funnel
funnel_df = pd.read_sql_query("""
SELECT
 (SELECT COUNT(*) FROM applications) AS applied,
 (SELECT COUNT(*) FROM applications WHERE screened=1) AS screened,
 (SELECT COUNT(*) FROM interviews) AS interviewed,
 (SELECT COUNT(*) FROM offers) AS offered,
 (SELECT COUNT(*) FROM offers WHERE hired=1) AS hired
""", conn).iloc[0]
labels = ["Applied", "Screened", "Interviewed", "Offered", "Hired"][::-1]
values = list(funnel_df.values)[::-1]
fig, ax = plt.subplots(figsize=(6, 4))
ax.barh(labels, values, color="#2E5EAA")
for i, v in enumerate(values):
    ax.text(v + 10, i, str(v), va="center")
ax.set_title("Hiring Funnel")
plt.tight_layout(); plt.savefig("../charts/funnel.png"); plt.close()

# 2. Source performance
src = pd.read_csv("../charts/result_Q3_source_performance.csv")
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(src["source"], src["hire_rate_pct"], color="#5CB85C")
ax.set_title("Hire Rate % by Source"); ax.set_ylabel("Hire rate (%)")
plt.xticks(rotation=20); plt.tight_layout(); plt.savefig("../charts/source_performance.png"); plt.close()

# 3. Time-to-hire trend (anomaly)
trend = pd.read_csv("../charts/result_Q6_monthly_time_to_hire_trend.csv")
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(trend["month"], trend["avg_days"], marker="o", color="#D9534F")
ax.set_title("Avg. Time-to-Hire by Month"); ax.set_ylabel("Days")
plt.xticks(rotation=45)
ax.axvspan("2025-10", "2025-11", color="red", alpha=0.08)
plt.tight_layout(); plt.savefig("../charts/time_to_hire_trend.png"); plt.close()

# 4. Department time to hire
dept = pd.read_csv("../charts/result_Q2_avg_time_to_hire_by_department.csv")
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(dept["department"], dept["avg_days"], color="#F0AD4E")
ax.set_title("Avg Time-to-Hire by Department (days)")
plt.xticks(rotation=20); plt.tight_layout(); plt.savefig("../charts/dept_time_to_hire.png"); plt.close()

print("Charts saved to ../charts/")
conn.close()
