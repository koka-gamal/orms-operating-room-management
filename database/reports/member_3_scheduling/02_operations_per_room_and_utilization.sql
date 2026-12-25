USE orms;
CREATE OR REPLACE VIEW v_room_utilization_daily AS
SELECT r.room_id, r.room_number, DATE(rr.start_time) AS reservation_date,
       COUNT(*) AS reservation_count,
       SUM(TIMESTAMPDIFF(MINUTE, rr.start_time, rr.end_time)) AS reserved_minutes
FROM room_reservation AS rr
JOIN room AS r ON r.room_id = rr.room_id
WHERE rr.status IN ('reserved','confirmed','completed')
GROUP BY r.room_id, r.room_number, DATE(rr.start_time);

SELECT room_number, COUNT(DISTINCT operation_id) AS operation_count
FROM room
LEFT JOIN room_reservation USING (room_id)
WHERE room_reservation.status IS NULL OR room_reservation.status <> 'cancelled'
GROUP BY room.room_id, room_number
ORDER BY operation_count DESC, room_number;

SELECT reservation_date, room_number, reservation_count, reserved_minutes
FROM v_room_utilization_daily
ORDER BY reservation_date DESC, room_number;
