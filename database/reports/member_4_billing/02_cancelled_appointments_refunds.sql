USE orms;
CREATE OR REPLACE VIEW v_appointment_schedule AS
SELECT a.appointment_id, a.date_time, a.status AS appointment_status,
       a.cancelled_at, a.cancellation_reason,
       p.patient_id, p.patient_number, p.name AS patient_name,
       d.doctor_id, d.name AS doctor_name, d.specialty
FROM appointment AS a
JOIN patient AS p ON p.patient_id = a.patient_id
JOIN doctor AS d ON d.doctor_id = a.doctor_id;

SELECT schedule.appointment_id, schedule.date_time, schedule.patient_name,
       schedule.doctor_name, schedule.cancellation_reason,
       payment.payment_id, payment.status AS payment_status,
       refund.refund_id, refund.amount AS refund_amount, refund.status AS refund_status
FROM v_appointment_schedule AS schedule
LEFT JOIN payment ON payment.appointment_id = schedule.appointment_id
LEFT JOIN refund ON refund.payment_id = payment.payment_id
WHERE schedule.appointment_status = 'cancelled'
ORDER BY schedule.date_time DESC;
