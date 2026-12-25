USE orms;

CREATE TABLE IF NOT EXISTS appointment (
  appointment_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  patient_id BIGINT UNSIGNED NOT NULL,
  doctor_id BIGINT UNSIGNED NOT NULL,
  date_time DATETIME NOT NULL,
  booked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status VARCHAR(24) NOT NULL DEFAULT 'scheduled',
  cancelled_at DATETIME NULL,
  cancellation_reason VARCHAR(300) NULL,
  PRIMARY KEY (appointment_id),
  KEY ix_appointment_patient_time (patient_id, date_time),
  KEY ix_appointment_doctor_time (doctor_id, date_time),
  CONSTRAINT fk_appointment_patient FOREIGN KEY (patient_id) REFERENCES patient (patient_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_appointment_doctor FOREIGN KEY (doctor_id) REFERENCES doctor (doctor_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_appointment_status CHECK (status IN ('scheduled','completed','cancelled','no_show'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE IF NOT EXISTS payment (
  payment_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  appointment_id BIGINT UNSIGNED NULL,
  operation_id BIGINT UNSIGNED NULL,
  amount DECIMAL(10,2) NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'USD',
  payment_date DATETIME NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'pending',
  method_label VARCHAR(40) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (payment_id),
  KEY ix_payment_appointment (appointment_id),
  KEY ix_payment_operation (operation_id),
  KEY ix_payment_status_date (status, payment_date),
  CONSTRAINT fk_payment_appointment FOREIGN KEY (appointment_id) REFERENCES appointment (appointment_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_payment_operation FOREIGN KEY (operation_id) REFERENCES operation (operation_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_payment_amount CHECK (amount > 0),
  CONSTRAINT ck_payment_one_target CHECK ((appointment_id IS NULL) <> (operation_id IS NULL)),
  CONSTRAINT ck_payment_status CHECK (status IN ('pending','paid','failed','refunded','partially_refunded'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE IF NOT EXISTS refund (
  refund_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  payment_id BIGINT UNSIGNED NOT NULL,
  request_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  amount DECIMAL(10,2) NOT NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'requested',
  reason VARCHAR(300) NULL,
  handled_by_user_id BIGINT UNSIGNED NULL,
  completed_at DATETIME NULL,
  PRIMARY KEY (refund_id),
  KEY ix_refund_payment_status (payment_id, status),
  KEY ix_refund_handler (handled_by_user_id),
  CONSTRAINT fk_refund_payment FOREIGN KEY (payment_id) REFERENCES payment (payment_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_refund_handler FOREIGN KEY (handled_by_user_id) REFERENCES user_account (user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_refund_amount CHECK (amount > 0),
  CONSTRAINT ck_refund_status CHECK (status IN ('requested','approved','rejected','completed'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;