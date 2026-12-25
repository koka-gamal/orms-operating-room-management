USE orms;
CREATE OR REPLACE VIEW v_patient_admission_history AS
SELECT p.patient_id, p.patient_number, p.name AS patient_name,
       a.admission_id, a.department_id, d.name AS department_name,
       a.admission_date, a.discharge_date, a.status AS admission_status
FROM patient AS p
JOIN admission AS a ON a.patient_id = p.patient_id
JOIN department AS d ON d.department_id = a.department_id;

SELECT patient_number, patient_name, department_name, admission_date, discharge_date, admission_status
FROM v_patient_admission_history
ORDER BY admission_date DESC, patient_name;
