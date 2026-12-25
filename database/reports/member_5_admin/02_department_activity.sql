USE orms;
CREATE OR REPLACE VIEW v_department_activity_summary AS
SELECT department.department_id, department.name AS department_name,
       location.location_no, location.location_name,
       DATE(operation.planned_start) AS activity_date,
       COUNT(DISTINCT operation.operation_id) AS operation_count,
       COUNT(DISTINCT reservation.reservation_id) AS reservation_count
FROM department
JOIN department_location AS location ON location.department_id = department.department_id
LEFT JOIN room ON room.department_id = location.department_id AND room.location_no = location.location_no
LEFT JOIN room_reservation AS reservation ON reservation.room_id = room.room_id AND reservation.status <> 'cancelled'
LEFT JOIN operation ON operation.operation_id = reservation.operation_id AND operation.status <> 'cancelled'
GROUP BY department.department_id, department.name, location.location_no,
         location.location_name, DATE(operation.planned_start);

SELECT department_name, location_name, activity_date, operation_count, reservation_count
FROM v_department_activity_summary
ORDER BY activity_date DESC, department_name, location_name;
