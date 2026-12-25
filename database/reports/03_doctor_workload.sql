USE orms;
SELECT doctor_id, doctor_name, scheduled_appointments, completed_appointments,
       cancelled_appointments, relationship_weekly_hours
FROM v_doctor_workload
ORDER BY doctor_name;
