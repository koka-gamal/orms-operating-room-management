USE orms;
SELECT department_name, location_name, activity_date, operation_count, reservation_count
FROM v_department_activity_summary
ORDER BY activity_date DESC, department_name, location_name;
