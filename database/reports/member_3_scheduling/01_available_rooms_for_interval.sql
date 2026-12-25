USE orms;
SET @slot_start = TIMESTAMPADD(DAY, 6, CURRENT_TIMESTAMP);
SET @slot_end = TIMESTAMPADD(HOUR, 2, @slot_start);

CREATE OR REPLACE VIEW v_upcoming_operations AS
SELECT o.operation_id, o.procedure_name, o.planned_start, o.planned_end,
       o.status AS operation_status, p.patient_id, p.patient_number,
       p.name AS patient_name, d.doctor_id AS lead_doctor_id,
       d.name AS lead_doctor_name, rr.reservation_id,
       rr.status AS reservation_status, room.room_id, room.room_number
FROM operation AS o
JOIN patient AS p ON p.patient_id = o.patient_id
JOIN doctor AS d ON d.doctor_id = o.lead_doctor_id
LEFT JOIN room_reservation AS rr ON rr.operation_id = o.operation_id
LEFT JOIN room ON room.room_id = rr.room_id
WHERE o.status IN ('planned','in_progress') AND o.planned_start >= CURRENT_TIMESTAMP;

CREATE OR REPLACE VIEW v_room_directory AS
SELECT r.room_id, department.department_id, department.name AS department_name,
       location.location_no, location.location_name, r.room_number,
       r.suitability, r.status AS room_status
FROM room AS r
JOIN department ON department.department_id = r.department_id
JOIN department_location AS location
  ON location.department_id = r.department_id AND location.location_no = r.location_no;

SELECT room_id, department_name, location_name, room_number, suitability
FROM v_room_directory AS r
WHERE room_status = 'available'
  AND NOT EXISTS (
    SELECT 1 FROM room_reservation AS booking
    WHERE booking.room_id = r.room_id AND booking.status IN ('reserved','confirmed')
      AND booking.start_time < @slot_end AND booking.end_time > @slot_start
  )
ORDER BY department_name, location_name, room_number;
