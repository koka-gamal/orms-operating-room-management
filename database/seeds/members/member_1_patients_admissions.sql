USE orms;

INSERT INTO patient (patient_id, patient_number, name, sex, birth_date, phone, email, blood_pressure, heart_rate, temperature, status)
VALUES (9001, 'PT-DEMO-001', 'Alex Sample', 'unspecified', '1990-05-14', '555-0100', 'patient.demo@example.test', '120/80', 72, 36.8, 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), status = VALUES(status);

INSERT INTO admission (admission_id, patient_id, department_id, admission_date, status)
VALUES (9001, 9001, 9001, CURRENT_TIMESTAMP, 'admitted')
ON DUPLICATE KEY UPDATE department_id = VALUES(department_id), status = VALUES(status);
