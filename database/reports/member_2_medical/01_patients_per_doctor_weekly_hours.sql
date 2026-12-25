USE orms;
CREATE OR REPLACE VIEW v_doctor_workload AS
SELECT d.doctor_id, d.name AS doctor_name,
       COALESCE(a.scheduled_appointments, 0) AS scheduled_appointments,
       COALESCE(a.completed_appointments, 0) AS completed_appointments,
       COALESCE(a.cancelled_appointments, 0) AS cancelled_appointments,
       COALESCE(tr.patient_count, 0) AS assigned_patient_count,
       COALESCE(tr.relationship_weekly_hours, 0) AS relationship_weekly_hours
FROM doctor AS d
LEFT JOIN (
  SELECT doctor_id,
         SUM(status = 'scheduled') AS scheduled_appointments,
         SUM(status = 'completed') AS completed_appointments,
         SUM(status = 'cancelled') AS cancelled_appointments
  FROM appointment GROUP BY doctor_id
) AS a ON a.doctor_id = d.doctor_id
LEFT JOIN (
  SELECT doctor_id, COUNT(DISTINCT patient_id) AS patient_count,
         SUM(weekly_hours) AS relationship_weekly_hours
  FROM treatment_relationship WHERE status = 'active' GROUP BY doctor_id
) AS tr ON tr.doctor_id = d.doctor_id;

SELECT doctor_name, assigned_patient_count, relationship_weekly_hours,
       scheduled_appointments, completed_appointments, cancelled_appointments
FROM v_doctor_workload ORDER BY doctor_name;
