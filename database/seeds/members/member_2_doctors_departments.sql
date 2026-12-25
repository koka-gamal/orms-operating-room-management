USE orms;

INSERT INTO department (department_id, name, code, management_start_date, status)
VALUES (9001, 'Operating Rooms', 'OR', CURRENT_DATE, 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), code = VALUES(code), status = VALUES(status);

INSERT INTO doctor (doctor_id, user_id, name, specialty, degree, department_id, start_date, status)
VALUES (9001, 9001, 'Dr. Demo', 'General Surgery', 'MD', 9001, CURRENT_DATE, 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), specialty = VALUES(specialty), department_id = VALUES(department_id), status = VALUES(status);

UPDATE department SET chair_doctor_id = 9001 WHERE department_id = 9001;

INSERT INTO department_location (department_id, location_no, location_name, address, is_active)
VALUES (9001, 1, 'Main Surgical Wing', 'Building A', 1)
ON DUPLICATE KEY UPDATE location_name = VALUES(location_name), is_active = VALUES(is_active);

INSERT INTO medication (medication_id, name, description, strength, is_active)
VALUES (9001, 'Demo medication', 'Synthetic example for the class project', '250 mg', 1)
ON DUPLICATE KEY UPDATE description = VALUES(description), strength = VALUES(strength), is_active = VALUES(is_active);
