USE orms;
SELECT operation_id, procedure_name, planned_start, planned_end,
       patient_number, patient_name, lead_doctor_name, room_number, reservation_status
FROM v_upcoming_operations
ORDER BY planned_start;
