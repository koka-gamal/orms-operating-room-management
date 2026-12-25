USE orms;

-- Expected: one active synthetic doctor, patient, room, operation, and reservation.
SELECT 'demo core records' AS check_name,
       (SELECT COUNT(*) FROM doctor WHERE doctor_id = 9001) AS doctor_rows,
       (SELECT COUNT(*) FROM patient WHERE patient_id = 9001) AS patient_rows,
       (SELECT COUNT(*) FROM room WHERE room_id = 9001) AS room_rows,
       (SELECT COUNT(*) FROM operation WHERE operation_id = 9001) AS operation_rows,
       (SELECT COUNT(*) FROM room_reservation WHERE reservation_id = 9001) AS reservation_rows;

-- Expected: matching upcoming operation row (provided seed operation is still in the future).
SELECT * FROM v_upcoming_operations WHERE operation_id = 9001;

-- Expected: zero invalid operation and reservation time ranges.
SELECT 'invalid operation ranges' AS check_name, COUNT(*) AS failures
FROM operation WHERE planned_end <= planned_start;
SELECT 'invalid reservation ranges' AS check_name, COUNT(*) AS failures
FROM room_reservation WHERE end_time <= start_time;

-- Expected: no payment has zero or two billable targets.
SELECT 'invalid payment target count' AS check_name, COUNT(*) AS failures
FROM payment WHERE (appointment_id IS NULL) = (operation_id IS NULL);

-- Expected: no completed refunds exceed the original payment amount.
SELECT p.payment_id, p.amount, SUM(r.amount) AS completed_refunds
FROM payment AS p
JOIN refund AS r ON r.payment_id = p.payment_id AND r.status = 'completed'
GROUP BY p.payment_id, p.amount
HAVING SUM(r.amount) > p.amount;

-- Expected overlap count = 1. The predicate is the same interval rule used by the app:
-- existing.start < candidate.end AND existing.end > candidate.start.
SELECT COUNT(*) AS expected_overlap_count
FROM room_reservation
WHERE room_id = 9001 AND status IN ('reserved','confirmed')
  AND start_time < (SELECT end_time FROM room_reservation WHERE reservation_id = 9001)
  AND end_time > (SELECT start_time FROM room_reservation WHERE reservation_id = 9001);

-- A candidate beginning exactly at the existing end is adjacent, not overlapping; expected count = 0.
SELECT COUNT(*) AS expected_adjacent_overlap_count
FROM room_reservation
WHERE room_id = 9001 AND status IN ('reserved','confirmed')
  AND start_time < TIMESTAMPADD(HOUR, 1, (SELECT end_time FROM room_reservation WHERE reservation_id = 9001))
  AND end_time > (SELECT end_time FROM room_reservation WHERE reservation_id = 9001);

-- Constraint demonstrations (uncomment one at a time; each should be rejected):
-- INSERT INTO room (department_id, location_no, room_number, suitability, status)
-- VALUES (999999, 1, 'BAD-ROOM', 'General surgery', 'available'); -- invalid composite location FK
-- INSERT INTO operation (patient_id, lead_doctor_id, procedure_name, planned_start, planned_end)
-- VALUES (9001, 9001, 'Bad duration', CURRENT_TIMESTAMP, DATE_SUB(CURRENT_TIMESTAMP, INTERVAL 1 HOUR)); -- CHECK fails
