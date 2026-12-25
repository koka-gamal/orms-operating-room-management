USE orms;
SELECT reservation_date, room_number, reservation_count, reserved_minutes,
       ROUND(reserved_minutes / 1440 * 100, 2) AS percent_of_calendar_day_booked
FROM v_room_utilization_daily
ORDER BY reservation_date, room_number;
