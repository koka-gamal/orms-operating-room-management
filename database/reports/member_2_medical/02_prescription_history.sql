USE orms;
CREATE OR REPLACE VIEW v_prescription_history AS
SELECT p.prescription_id, p.prescription_date, p.status AS prescription_status,
       patient.patient_number, patient.name AS patient_name,
       doctor.doctor_id, doctor.name AS doctor_name,
       medication.name AS medication_name, medication.strength,
       item.dose, item.frequency_per_day, item.start_date, item.end_date, item.instructions
FROM prescription AS p
JOIN patient ON patient.patient_id = p.patient_id
JOIN doctor ON doctor.doctor_id = p.doctor_id
JOIN prescription_item AS item ON item.prescription_id = p.prescription_id
JOIN medication ON medication.medication_id = item.medication_id;

SELECT prescription_date, patient_name, doctor_name, medication_name,
       dose, frequency_per_day, start_date, end_date
FROM v_prescription_history
ORDER BY prescription_date DESC, patient_name, medication_name;
