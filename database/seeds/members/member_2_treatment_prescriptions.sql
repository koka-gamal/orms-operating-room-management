USE orms;

INSERT INTO prescription (prescription_id, doctor_id, patient_id, prescription_date, status, notes)
VALUES (9001, 9001, 9001, CURRENT_DATE, 'active', 'Synthetic demonstration record')
ON DUPLICATE KEY UPDATE status = VALUES(status), notes = VALUES(notes);

INSERT INTO prescription_item (prescription_item_id, prescription_id, medication_id, dose, frequency_per_day, start_date, end_date, instructions)
VALUES (9001, 9001, 9001, '1 tablet', 1, CURRENT_DATE, DATE_ADD(CURRENT_DATE, INTERVAL 4 DAY), 'Demo only; not medical advice')
ON DUPLICATE KEY UPDATE dose = VALUES(dose), frequency_per_day = VALUES(frequency_per_day), end_date = VALUES(end_date);
