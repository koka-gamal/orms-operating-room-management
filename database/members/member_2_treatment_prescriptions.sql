USE orms;

CREATE TABLE IF NOT EXISTS treatment_relationship (
  treatment_relationship_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  patient_id BIGINT UNSIGNED NOT NULL,
  doctor_id BIGINT UNSIGNED NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NULL,
  weekly_hours DECIMAL(5,2) NOT NULL DEFAULT 0,
  status VARCHAR(24) NOT NULL DEFAULT 'active',
  PRIMARY KEY (treatment_relationship_id),
  UNIQUE KEY uq_treatment_patient_doctor_start (patient_id, doctor_id, start_date),
  KEY ix_treatment_doctor (doctor_id),
  CONSTRAINT fk_treatment_patient FOREIGN KEY (patient_id) REFERENCES patient (patient_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_treatment_doctor FOREIGN KEY (doctor_id) REFERENCES doctor (doctor_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_treatment_dates CHECK (end_date IS NULL OR end_date >= start_date),
  CONSTRAINT ck_treatment_hours CHECK (weekly_hours >= 0 AND weekly_hours <= 168),
  CONSTRAINT ck_treatment_status CHECK (status IN ('active','ended'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE IF NOT EXISTS prescription (
  prescription_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  doctor_id BIGINT UNSIGNED NOT NULL,
  patient_id BIGINT UNSIGNED NOT NULL,
  prescription_date DATE NOT NULL DEFAULT (CURRENT_DATE),
  status VARCHAR(24) NOT NULL DEFAULT 'active',
  notes TEXT NULL,
  PRIMARY KEY (prescription_id),
  KEY ix_prescription_patient_date (patient_id, prescription_date),
  KEY ix_prescription_doctor_date (doctor_id, prescription_date),
  CONSTRAINT fk_prescription_doctor FOREIGN KEY (doctor_id) REFERENCES doctor (doctor_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_prescription_patient FOREIGN KEY (patient_id) REFERENCES patient (patient_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE IF NOT EXISTS prescription_item (
  prescription_item_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  prescription_id BIGINT UNSIGNED NOT NULL,
  medication_id BIGINT UNSIGNED NOT NULL,
  dose VARCHAR(80) NOT NULL,
  frequency_per_day INT NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NULL,
  instructions VARCHAR(300) NULL,
  PRIMARY KEY (prescription_item_id),
  KEY ix_prescription_item_prescription (prescription_id),
  KEY ix_prescription_item_medication (medication_id),
  CONSTRAINT fk_item_prescription FOREIGN KEY (prescription_id) REFERENCES prescription (prescription_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_item_medication FOREIGN KEY (medication_id) REFERENCES medication (medication_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_prescription_frequency CHECK (frequency_per_day > 0),
  CONSTRAINT ck_prescription_dates CHECK (end_date IS NULL OR end_date >= start_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;