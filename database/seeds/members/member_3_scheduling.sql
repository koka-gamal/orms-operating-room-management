USE orms;

INSERT INTO room (room_id, department_id, location_no, room_number, suitability, status, notes)
VALUES (9001, 9001, 1, 'OR-1', 'General surgery', 'available', 'Synthetic demo room')
ON DUPLICATE KEY UPDATE room_number = VALUES(room_number), suitability = VALUES(suitability), status = VALUES(status);

INSERT INTO operation (operation_id, patient_id, lead_doctor_id, procedure_name, planned_start, planned_end, status, notes)
VALUES (9001, 9001, 9001, 'Demo procedure', TIMESTAMPADD(DAY, 7, CURRENT_TIMESTAMP), TIMESTAMPADD(HOUR, 2, TIMESTAMPADD(DAY, 7, CURRENT_TIMESTAMP)), 'planned', 'Synthetic sample operation')
ON DUPLICATE KEY UPDATE procedure_name = VALUES(procedure_name), planned_start = VALUES(planned_start), planned_end = VALUES(planned_end), status = VALUES(status);

INSERT INTO operation_team (operation_id, doctor_id, team_role)
VALUES (9001, 9001, 'Lead surgeon')
ON DUPLICATE KEY UPDATE team_role = VALUES(team_role);

INSERT INTO room_reservation (reservation_id, room_id, operation_id, start_time, end_time, status)
VALUES (9001, 9001, 9001, TIMESTAMPADD(DAY, 7, CURRENT_TIMESTAMP), TIMESTAMPADD(HOUR, 2, TIMESTAMPADD(DAY, 7, CURRENT_TIMESTAMP)), 'reserved')
ON DUPLICATE KEY UPDATE room_id = VALUES(room_id), start_time = VALUES(start_time), end_time = VALUES(end_time), status = VALUES(status);
