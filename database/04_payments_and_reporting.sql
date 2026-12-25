USE orms;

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

CREATE TABLE IF NOT EXISTS contact_request (
  request_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  name VARCHAR(160) NOT NULL,
  email VARCHAR(254) NOT NULL,
  phone VARCHAR(40) NULL,
  subject VARCHAR(180) NOT NULL,
  message TEXT NOT NULL,
  status VARCHAR(24) NOT NULL DEFAULT 'new',
  submitted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (request_id),
  KEY ix_contact_request_status_time (status, submitted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE OR REPLACE VIEW v_payment_summary AS
SELECT p.payment_id, p.appointment_id, p.operation_id, p.amount, p.currency,
       p.payment_date, p.status AS payment_status,
       COALESCE(r.refunded_amount, 0.00) AS completed_refund_amount,
       p.amount - COALESCE(r.refunded_amount, 0.00) AS remaining_amount
FROM payment AS p
LEFT JOIN (
  SELECT payment_id, SUM(amount) AS refunded_amount
  FROM refund
  WHERE status = 'completed'
  GROUP BY payment_id
) AS r ON r.payment_id = p.payment_id;

CREATE OR REPLACE VIEW v_department_activity_summary AS
SELECT d.department_id, d.name AS department_name, dl.location_no, dl.location_name,
       DATE(o.planned_start) AS activity_date,
       COUNT(DISTINCT o.operation_id) AS operation_count,
       COUNT(DISTINCT rr.reservation_id) AS reservation_count
FROM department AS d
JOIN department_location AS dl ON dl.department_id = d.department_id
LEFT JOIN room AS r ON r.department_id = dl.department_id AND r.location_no = dl.location_no
LEFT JOIN room_reservation AS rr ON rr.room_id = r.room_id AND rr.status <> 'cancelled'
LEFT JOIN operation AS o ON o.operation_id = rr.operation_id AND o.status <> 'cancelled'
GROUP BY d.department_id, d.name, dl.location_no, dl.location_name, DATE(o.planned_start);
