USE orms;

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
CREATE TABLE IF NOT EXISTS operation (
  operation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  patient_id BIGINT UNSIGNED NOT NULL,
  lead_doctor_id BIGINT UNSIGNED NOT NULL,
  procedure_name VARCHAR(180) NOT NULL,
  planned_start DATETIME NOT NULL,
  planned_end DATETIME NOT NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'planned',
  notes TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (operation_id),
  KEY ix_operation_patient (patient_id),
  KEY ix_operation_lead_doctor_start (lead_doctor_id, planned_start),
  KEY ix_operation_status_start (status, planned_start),
  CONSTRAINT fk_operation_patient FOREIGN KEY (patient_id) REFERENCES patient (patient_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_operation_doctor FOREIGN KEY (lead_doctor_id) REFERENCES doctor (doctor_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_operation_time_range CHECK (planned_end > planned_start),
  CONSTRAINT ck_operation_status CHECK (status IN ('planned','in_progress','completed','cancelled'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE IF NOT EXISTS operation_team (
  operation_id BIGINT UNSIGNED NOT NULL,
  doctor_id BIGINT UNSIGNED NOT NULL,
  team_role VARCHAR(80) NOT NULL,
  assigned_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (operation_id, doctor_id),
  KEY ix_operation_team_doctor (doctor_id),
  CONSTRAINT fk_team_operation FOREIGN KEY (operation_id) REFERENCES operation (operation_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_team_doctor FOREIGN KEY (doctor_id) REFERENCES doctor (doctor_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_operation_team_role CHECK (team_role <> '')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE IF NOT EXISTS room_reservation (
  reservation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  room_id BIGINT UNSIGNED NOT NULL,
  operation_id BIGINT UNSIGNED NOT NULL,
  start_time DATETIME NOT NULL,
  end_time DATETIME NOT NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'reserved',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (reservation_id),
  UNIQUE KEY uq_reservation_operation (operation_id),
  KEY ix_reservation_room_status_time (room_id, status, start_time, end_time),
  CONSTRAINT fk_reservation_room FOREIGN KEY (room_id) REFERENCES room (room_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_reservation_operation FOREIGN KEY (operation_id) REFERENCES operation (operation_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_reservation_time_range CHECK (end_time > start_time),
  CONSTRAINT ck_reservation_status CHECK (status IN ('reserved','confirmed','cancelled','completed'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;