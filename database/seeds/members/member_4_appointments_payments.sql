USE orms;

INSERT INTO appointment (appointment_id, patient_id, doctor_id, date_time, status)
VALUES (9001, 9001, 9001, TIMESTAMPADD(DAY, 2, CURRENT_TIMESTAMP), 'scheduled')
ON DUPLICATE KEY UPDATE date_time = VALUES(date_time), status = VALUES(status);

INSERT INTO payment (payment_id, operation_id, amount, currency, payment_date, status, method_label)
VALUES (9001, 9001, 125.00, 'USD', CURRENT_TIMESTAMP, 'paid', 'simulated cash')
ON DUPLICATE KEY UPDATE amount = VALUES(amount), status = VALUES(status), method_label = VALUES(method_label);
