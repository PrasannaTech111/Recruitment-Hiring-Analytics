"""
STEP 6: Build the Excel deliverable from the CLEAN, normalized data.
Raw Data sheet + VLOOKUP + Summary sheet with SUMIFS/COUNTIFS (pivot-style,
recalculates live) + native charts.
"""
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter

FONT = "Arial"
HEADER_FILL = PatternFill("solid", fgColor="2E5EAA")
HEADER_FONT = Font(name=FONT, bold=True, color="FFFFFF")
BASE_FONT = Font(name=FONT, size=10)
TITLE_FONT = Font(name=FONT, bold=True, size=14)

conn = sqlite3.connect("../data/recruitment.db")
apps = pd.read_sql_query("""
SELECT a.application_id, a.job_code, a.applied_date, a.source, a.ai_score,
       j.department,
       CASE WHEN o.hired=1 THEN 'Yes' ELSE 'No' END AS hired,
       CASE WHEN o.offer_accepted=1 THEN 'Yes' WHEN o.offer_accepted=0 THEN 'No' ELSE '' END AS offer_accepted
FROM applications a
JOIN jobs j ON j.job_code = a.job_code
LEFT JOIN offers o ON o.application_id = a.application_id
""", conn)
jobs = pd.read_sql_query("SELECT * FROM jobs", conn)
conn.close()

wb = Workbook()
ws_jobs = wb.active
ws_jobs.title = "Jobs"
for c, h in enumerate(jobs.columns, start=1):
    cell = ws_jobs.cell(row=1, column=c, value=h); cell.font = HEADER_FONT; cell.fill = HEADER_FILL
for r, row in enumerate(jobs.itertuples(index=False), start=2):
    for c, val in enumerate(row, start=1):
        ws_jobs.cell(row=r, column=c, value=val).font = BASE_FONT
for c in range(1, len(jobs.columns) + 1):
    ws_jobs.column_dimensions[get_column_letter(c)].width = 16

ws = wb.create_sheet("Raw Data")
headers = list(apps.columns) + ["job_title (VLOOKUP)"]
for c, h in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=c, value=h); cell.font = HEADER_FONT; cell.fill = HEADER_FILL
n_rows = len(apps)
job_code_col_letter = get_column_letter(apps.columns.get_loc("job_code") + 1)
vlookup_col = len(apps.columns) + 1
for r, row in enumerate(apps.itertuples(index=False), start=2):
    for c, val in enumerate(row, start=1):
        ws.cell(row=r, column=c, value=val).font = BASE_FONT
    ws.cell(row=r, column=vlookup_col,
            value=f'=VLOOKUP({job_code_col_letter}{r},Jobs!$A$2:$E${len(jobs)+1},2,FALSE)').font = BASE_FONT
for c in range(1, len(headers) + 1):
    ws.column_dimensions[get_column_letter(c)].width = 16
ws.freeze_panes = "A2"

ws_s = wb.create_sheet("Summary")
ws_s["A1"] = "Recruitment Summary (SUMIFS/COUNTIFS formulas \u2014 recalculates live)"
ws_s["A1"].font = TITLE_FONT

source_col = get_column_letter(apps.columns.get_loc("source") + 1)
hired_col = get_column_letter(apps.columns.get_loc("hired") + 1)
accepted_col = get_column_letter(apps.columns.get_loc("offer_accepted") + 1)
rng = lambda col: f"'Raw Data'!${col}$2:${col}${n_rows + 1}"

ws_s["A3"] = "By Source"; ws_s["A3"].font = Font(name=FONT, bold=True, size=12)
cols = ["Source", "Applicants", "Hires", "Hire Rate %", "Offer Acceptance %"]
for c, h in enumerate(cols, start=1):
    cell = ws_s.cell(row=4, column=c, value=h); cell.font = HEADER_FONT; cell.fill = HEADER_FILL
sources = sorted(apps["source"].unique())
start = 5
for i, s in enumerate(sources):
    r = start + i
    ws_s.cell(row=r, column=1, value=s).font = BASE_FONT
    ws_s.cell(row=r, column=2, value=f'=COUNTIF({rng(source_col)},A{r})').font = BASE_FONT
    ws_s.cell(row=r, column=3, value=f'=COUNTIFS({rng(source_col)},A{r},{rng(hired_col)},"Yes")').font = BASE_FONT
    ws_s.cell(row=r, column=4, value=f'=ROUND(100*C{r}/B{r},2)').font = BASE_FONT
    ws_s.cell(row=r, column=5,
              value=f'=IFERROR(ROUND(100*COUNTIFS({rng(source_col)},A{r},{rng(accepted_col)},"Yes")'
                    f'/COUNTIFS({rng(source_col)},A{r},{rng(accepted_col)},"<>"),2),0)').font = BASE_FONT
end = start + len(sources) - 1
for c in range(1, 6):
    ws_s.column_dimensions[get_column_letter(c)].width = 20

chart = BarChart()
chart.title = "Hire Rate % by Source"; chart.legend = None
chart.roundedCorners = False
data = Reference(ws_s, min_col=4, min_row=4, max_row=end)
cats = Reference(ws_s, min_col=1, min_row=start, max_row=end)
chart.add_data(data, titles_from_data=True); chart.set_categories(cats)
chart.x_axis.delete = False; chart.y_axis.delete = False
chart.title_font = Font(name=FONT, bold=True)
ws_s.add_chart(chart, "G4")

wb.save("../excel/Recruitment_Analytics.xlsx")
print("Saved excel/Recruitment_Analytics.xlsx")
