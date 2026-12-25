USE orms;

-- Synthetic demo doctor login: dr.demo@example.test / DemoDoctor!2026
-- This account is for local class demos. Create your administrator separately with scripts.create_admin.
INSERT INTO user_account (user_id, email, password_hash, role, status, full_name)
VALUES (9001, 'dr.demo@example.test', '$argon2id$v=19$m=65536,t=3,p=4$L3mG8gra4ZPfxAVuxhftAg$dnaHNFcs4L4xd8/UHtLVQbzCPPYiC3cowFuFy4IVpIE', 'doctor', 'active', 'Dr. Demo')
ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash), full_name = VALUES(full_name), role = VALUES(role), status = VALUES(status);

INSERT INTO department (department_id, name, code, management_start_date, status)
VALUES (9001, 'Operating Rooms', 'OR', CURRENT_DATE, 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), code = VALUES(code), status = VALUES(status);

INSERT INTO patient (patient_id, patient_number, name, sex, birth_date, phone, email, status)
VALUES (9001, 'PT-DEMO-001', 'Alex Sample', 'unspecified', '1990-05-14', '555-0100', 'patient.demo@example.test', 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), status = VALUES(status);

INSERT INTO doctor (doctor_id, user_id, name, specialty, degree, department_id, start_date, status)
VALUES (9001, 9001, 'Dr. Demo', 'General Surgery', 'MD', 9001, CURRENT_DATE, 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), specialty = VALUES(specialty), department_id = VALUES(department_id), status = VALUES(status);

UPDATE department SET chair_doctor_id = 9001 WHERE department_id = 9001;

INSERT INTO department_location (department_id, location_no, location_name, address, is_active)
VALUES (9001, 1, 'Main Surgical Wing', 'Building A', 1)
ON DUPLICATE KEY UPDATE location_name = VALUES(location_name), is_active = VALUES(is_active);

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

INSERT INTO appointment (appointment_id, patient_id, doctor_id, date_time, status)
VALUES (9001, 9001, 9001, TIMESTAMPADD(DAY, 2, CURRENT_TIMESTAMP), 'scheduled')
ON DUPLICATE KEY UPDATE date_time = VALUES(date_time), status = VALUES(status);

INSERT INTO medication (medication_id, name, description, strength, is_active)
VALUES (9001, 'Demo medication', 'Synthetic example for the class project', '250 mg', 1)
ON DUPLICATE KEY UPDATE description = VALUES(description), strength = VALUES(strength), is_active = VALUES(is_active);

INSERT INTO prescription (prescription_id, doctor_id, patient_id, prescription_date, status, notes)
VALUES (9001, 9001, 9001, CURRENT_DATE, 'active', 'Synthetic demonstration record')
ON DUPLICATE KEY UPDATE status = VALUES(status), notes = VALUES(notes);

INSERT INTO prescription_item (prescription_item_id, prescription_id, medication_id, dose, frequency_per_day, start_date, end_date, instructions)
VALUES (9001, 9001, 9001, '1 tablet', 1, CURRENT_DATE, DATE_ADD(CURRENT_DATE, INTERVAL 4 DAY), 'Demo only; not medical advice')
ON DUPLICATE KEY UPDATE dose = VALUES(dose), frequency_per_day = VALUES(frequency_per_day), end_date = VALUES(end_date);

INSERT INTO payment (payment_id, operation_id, amount, currency, payment_date, status, method_label)
VALUES (9001, 9001, 125.00, 'USD', CURRENT_TIMESTAMP, 'paid', 'simulated cash')
ON DUPLICATE KEY UPDATE amount = VALUES(amount), status = VALUES(status), method_label = VALUES(method_label);
