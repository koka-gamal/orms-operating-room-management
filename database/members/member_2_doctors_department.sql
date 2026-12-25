USE orms;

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
CREATE TABLE IF NOT EXISTS medication (
  medication_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  name VARCHAR(160) NOT NULL,
  description VARCHAR(300) NULL,
  strength VARCHAR(80) NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (medication_id),
  UNIQUE KEY uq_medication_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
