-- Q1_top_jobs_by_applicants
SELECT j.job_code, j.job_title, j.department, COUNT(a.application_id) AS total_applicants
FROM jobs j JOIN applications a ON a.job_code = j.job_code
GROUP BY j.job_code, j.job_title, j.department
ORDER BY total_applicants DESC
LIMIT 10;

-- Q2_avg_time_to_hire_by_department
SELECT j.department, ROUND(AVG(o.time_to_hire_days), 1) AS avg_days, COUNT(*) AS hires
FROM offers o
JOIN applications a ON a.application_id = o.application_id
JOIN jobs j ON j.job_code = a.job_code
WHERE o.hired = 1
GROUP BY j.department
ORDER BY avg_days DESC;

-- Q3_source_performance
SELECT a.source,
       COUNT(*) AS total_applicants,
       SUM(CASE WHEN o.application_id IS NOT NULL THEN 1 ELSE 0 END) AS offers_made,
       SUM(CASE WHEN o.hired = 1 THEN 1 ELSE 0 END) AS hires,
       ROUND(100.0 * SUM(CASE WHEN o.hired = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS hire_rate_pct
FROM applications a
LEFT JOIN offers o ON o.application_id = a.application_id
GROUP BY a.source
ORDER BY hire_rate_pct DESC;

-- Q4_offer_acceptance_by_source
SELECT a.source,
       COUNT(*) AS offers_made,
       SUM(CASE WHEN o.offer_accepted = 1 THEN 1 ELSE 0 END) AS accepted,
       ROUND(100.0 * SUM(CASE WHEN o.offer_accepted = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS acceptance_pct
FROM offers o JOIN applications a ON a.application_id = o.application_id
GROUP BY a.source
ORDER BY acceptance_pct DESC;

-- Q5_recruiter_performance
SELECT i.recruiter,
       COUNT(DISTINCT i.application_id) AS interviews_run,
       SUM(CASE WHEN o.hired = 1 THEN 1 ELSE 0 END) AS hires
FROM interviews i
LEFT JOIN offers o ON o.application_id = i.application_id
WHERE i.recruiter != 'Unknown'
GROUP BY i.recruiter
ORDER BY hires DESC;

-- Q6_monthly_time_to_hire_trend
SELECT strftime('%Y-%m', a.applied_date) AS month,
       ROUND(AVG(o.time_to_hire_days), 1) AS avg_days, COUNT(*) AS hires
FROM offers o JOIN applications a ON a.application_id = o.application_id
WHERE o.hired = 1
GROUP BY month ORDER BY month;

