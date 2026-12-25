USE orms;
SELECT DATE(admission_date) AS admission_day, status AS admission_status,
       COUNT(*) AS admitted_patient_count
FROM admission
GROUP BY DATE(admission_date), status
ORDER BY admission_day DESC, admission_status;
