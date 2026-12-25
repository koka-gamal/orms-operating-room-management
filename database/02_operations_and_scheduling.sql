USE orms;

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

CREATE OR REPLACE VIEW v_upcoming_operations AS
SELECT o.operation_id, o.procedure_name, o.planned_start, o.planned_end, o.status AS operation_status,
       p.patient_id, p.patient_number, p.name AS patient_name,
       d.doctor_id AS lead_doctor_id, d.name AS lead_doctor_name,
       rr.reservation_id, rr.status AS reservation_status, r.room_id, r.room_number
FROM operation AS o
JOIN patient AS p ON p.patient_id = o.patient_id
JOIN doctor AS d ON d.doctor_id = o.lead_doctor_id
LEFT JOIN room_reservation AS rr ON rr.operation_id = o.operation_id
LEFT JOIN room AS r ON r.room_id = rr.room_id
WHERE o.status IN ('planned','in_progress') AND o.planned_start >= CURRENT_TIMESTAMP;

CREATE OR REPLACE VIEW v_room_utilization_daily AS
SELECT r.room_id, r.room_number, DATE(rr.start_time) AS reservation_date,
       COUNT(*) AS reservation_count,
       SUM(TIMESTAMPDIFF(MINUTE, rr.start_time, rr.end_time)) AS reserved_minutes
FROM room_reservation AS rr
JOIN room AS r ON r.room_id = rr.room_id
WHERE rr.status IN ('reserved','confirmed','completed')
GROUP BY r.room_id, r.room_number, DATE(rr.start_time);
