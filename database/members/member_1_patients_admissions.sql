USE orms;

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
  blood_pressure VARCHAR(32) NULL,
  heart_rate INT NULL,
  temperature DECIMAL(4,1) NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'active',
  PRIMARY KEY (patient_id),
  UNIQUE KEY uq_patient_user (user_id),
  UNIQUE KEY uq_patient_number (patient_number),
  UNIQUE KEY uq_patient_ssn (ssn),
  CONSTRAINT fk_patient_account FOREIGN KEY (user_id) REFERENCES user_account (user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS admission (
  admission_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  patient_id BIGINT UNSIGNED NOT NULL,
  department_id BIGINT UNSIGNED NOT NULL,
  admission_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  discharge_date DATETIME NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'admitted',
  PRIMARY KEY (admission_id),
  KEY ix_admission_patient_date (patient_id, admission_date),
  KEY ix_admission_department_date (department_id, admission_date),
  CONSTRAINT fk_admission_patient FOREIGN KEY (patient_id) REFERENCES patient (patient_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_admission_department FOREIGN KEY (department_id) REFERENCES department (department_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_admission_dates CHECK (discharge_date IS NULL OR discharge_date >= admission_date),
  CONSTRAINT ck_admission_status CHECK (status IN ('admitted','discharged','cancelled'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
