USE orms;

CREATE TABLE IF NOT EXISTS user_account (
  user_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  email VARCHAR(254) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(20) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'active',
  full_name VARCHAR(160) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id),
  UNIQUE KEY uq_user_account_email (email),
  CONSTRAINT ck_user_role CHECK (role IN ('admin','doctor','nurse','staff','patient')),
  CONSTRAINT ck_user_status CHECK (status IN ('active','disabled'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- chair_doctor_id's FK is added after doctor exists, breaking the department/doctor DDL cycle.
CREATE TABLE IF NOT EXISTS department (
  department_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL,
  code VARCHAR(32) NOT NULL,
  chair_doctor_id BIGINT UNSIGNED NULL,
  management_start_date DATE NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'active',
  PRIMARY KEY (department_id),
  UNIQUE KEY uq_department_name (name),
  UNIQUE KEY uq_department_code (code),
  KEY ix_department_chair_doctor (chair_doctor_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS patient (
  patient_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id BIGINT UNSIGNED NULL,
  patient_number VARCHAR(40) NOT NULL,
  ssn VARCHAR(32) NULL,
  name VARCHAR(160) NOT NULL,
  sex VARCHAR(24) NULL,
  birth_date DATE NULL,
  phone VARCHAR(40) NULL,
  email VARCHAR(254) NULL,
  address VARCHAR(300) NULL,
  medical_history TEXT NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'active',
  PRIMARY KEY (patient_id),
  UNIQUE KEY uq_patient_user (user_id),
  UNIQUE KEY uq_patient_number (patient_number),
  UNIQUE KEY uq_patient_ssn (ssn),
  CONSTRAINT fk_patient_account FOREIGN KEY (user_id) REFERENCES user_account (user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS doctor (
  doctor_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id BIGINT UNSIGNED NOT NULL,
  name VARCHAR(160) NOT NULL,
  sex VARCHAR(24) NULL,
  birth_date DATE NULL,
  ssn VARCHAR(32) NULL,
  specialty VARCHAR(120) NOT NULL,
  degree VARCHAR(120) NULL,
  department_id BIGINT UNSIGNED NULL,
  start_date DATE NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'active',
  PRIMARY KEY (doctor_id),
  UNIQUE KEY uq_doctor_user (user_id),
  UNIQUE KEY uq_doctor_ssn (ssn),
  KEY ix_doctor_department (department_id),
  CONSTRAINT fk_doctor_account FOREIGN KEY (user_id) REFERENCES user_account (user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_doctor_department FOREIGN KEY (department_id) REFERENCES department (department_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

SET @chair_fk_exists := (
  SELECT COUNT(*) FROM information_schema.REFERENTIAL_CONSTRAINTS
  WHERE CONSTRAINT_SCHEMA = DATABASE() AND CONSTRAINT_NAME = 'fk_department_chair'
);
SET @chair_fk_sql := IF(
  @chair_fk_exists = 0,
  'ALTER TABLE department ADD CONSTRAINT fk_department_chair FOREIGN KEY (chair_doctor_id) REFERENCES doctor (doctor_id) ON UPDATE CASCADE ON DELETE SET NULL',
  'SELECT 1'
);
PREPARE chair_fk_stmt FROM @chair_fk_sql;
EXECUTE chair_fk_stmt;
DEALLOCATE PREPARE chair_fk_stmt;

CREATE TABLE IF NOT EXISTS department_location (
  department_id BIGINT UNSIGNED NOT NULL,
  location_no BIGINT UNSIGNED NOT NULL,
  location_name VARCHAR(120) NOT NULL,
  address VARCHAR(250) NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (department_id, location_no),
  CONSTRAINT fk_location_department FOREIGN KEY (department_id) REFERENCES department (department_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS room (
  room_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  department_id BIGINT UNSIGNED NOT NULL,
  location_no BIGINT UNSIGNED NOT NULL,
  room_number VARCHAR(32) NOT NULL,
  suitability VARCHAR(80) NOT NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'available',
  notes VARCHAR(300) NULL,
  PRIMARY KEY (room_id),
  UNIQUE KEY uq_room_location_number (department_id, location_no, room_number),
  CONSTRAINT fk_room_location FOREIGN KEY (department_id, location_no)
    REFERENCES department_location (department_id, location_no)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_room_status CHECK (status IN ('available','maintenance','unavailable'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE OR REPLACE VIEW v_active_doctors AS
SELECT d.doctor_id, d.name, d.specialty, d.degree, d.department_id, d.status AS doctor_status,
       ua.user_id, ua.email, ua.status AS account_status
FROM doctor AS d
JOIN user_account AS ua ON ua.user_id = d.user_id
WHERE d.status = 'active' AND ua.status = 'active';

CREATE OR REPLACE VIEW v_room_directory AS
SELECT r.room_id, d.department_id, d.name AS department_name, dl.location_no,
       dl.location_name, r.room_number, r.suitability, r.status AS room_status
FROM room AS r
JOIN department AS d ON d.department_id = r.department_id
JOIN department_location AS dl
  ON dl.department_id = r.department_id AND dl.location_no = r.location_no;
