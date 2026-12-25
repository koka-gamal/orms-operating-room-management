USE orms;
SELECT appointment_status, COUNT(*) AS appointment_count
FROM v_appointment_schedule
GROUP BY appointment_status
ORDER BY appointment_status;

SELECT appointment_id, date_time, cancelled_at, cancellation_reason,
       patient_number, patient_name, doctor_name
FROM v_appointment_schedule
WHERE appointment_status = 'cancelled'
ORDER BY date_time DESC;
