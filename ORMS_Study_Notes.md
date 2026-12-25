# ORMS Study Notes — Original Five-Member Task Allocation

These notes follow the original team allocation in the five member PDFs. This is a **five-person plan**. The closing note on each PDF says the allocation is agreed, while specific table names, added surgery workflows, and the two proposed reports per member are design choices. The team should use one shared database and one shared application.

## Project in one sentence

Build one clinic information system for the selected department, Operating Rooms, with shared patient, doctor, account, booking, and payment data.

## Where the database files live

All SQL deliverables are under `database/`. The three folders have different jobs:

- `database/members/` defines tables and constraints with `CREATE TABLE`. These are the schema files each member owns.
- `database/seeds/members/` adds repeatable fictional sample rows. Keep IDs and foreign keys consistent with the schema and other members’ seeds.
- `database/reports/member_*/` holds that member’s two report queries. Some report files also create reusable MySQL views before selecting from them.

`database/00_create_database.sql` creates/selects the shared `orms` schema. `database/data_dictionary.csv` documents the complete shared schema. `database/validation/run_validation.sql` contains manual integrity and scheduling checks. `scripts/init_db.py` runs the SQL files in dependency order; it is a Python runner and is shared setup infrastructure, not a member’s SQL deliverable. For individual reports, open the relevant `.sql` file in Workbench and run it after schema and seed setup. See `database/README.md` for setup order.

## Member-owned SQL file map

### Member 1 — patient database and admissions

- `database/members/member_1_patients_admissions.sql` — creates `patient` and `admission`, including patient identifiers, contact/medical details, vital fields, admission status, and patient/department foreign keys.
- `database/seeds/members/member_1_patients_admissions.sql` — inserts or updates the synthetic patient and its admission.
- `database/reports/member_1_patients/01_admission_history.sql` — creates and queries a joined patient/admission/department history view.
- `database/reports/member_1_patients/02_admitted_patients_by_date_status.sql` — groups admission records by date and status for a count summary.

### Member 2 — doctors, departments, and medical management

- `database/members/member_2_doctors_department.sql` — creates `department`, `doctor`, `department_location`, and `medication`; adds the circular department-chair foreign key after both department and doctor exist.
- `database/members/member_2_treatment_prescriptions.sql` — creates `treatment_relationship`, `prescription`, and `prescription_item`, with date, hours, frequency, and relationship constraints.
- `database/seeds/members/member_2_doctors_departments.sql` — seeds the department, demo doctor, department location, and medication.
- `database/seeds/members/member_2_treatment_prescriptions.sql` — seeds the demo treatment assignment and prescription/item rows.
- `database/reports/member_2_medical/01_patients_per_doctor_weekly_hours.sql` — creates `v_doctor_workload` and summarizes assigned patients and weekly hours alongside appointment counts.
- `database/reports/member_2_medical/02_prescription_history.sql` — joins prescriptions, patients, doctors, prescription items, and medications into a readable history.

### Member 3 — operating rooms and surgery scheduling

- `database/members/member_3_operating_rooms_scheduling.sql` — creates `room`, `operation`, `operation_team`, and `room_reservation`, with time-range and status checks.
- `database/seeds/members/member_3_scheduling.sql` — seeds a room, operation, team assignment, and reservation using the shared demo IDs.
- `database/reports/member_3_scheduling/01_available_rooms_for_interval.sql` — accepts example session variables for a requested time window, creates `v_upcoming_operations` and `v_room_directory`, then lists rooms without an overlapping active reservation.
- `database/reports/member_3_scheduling/02_operations_per_room_and_utilization.sql` — creates `v_room_utilization_daily` and reports operation/reservation counts and reserved minutes by room and date.

### Member 4 — appointments and payments

- `database/members/member_4_appointments_payments.sql` — creates `appointment`, `payment`, and `refund`, with payment target, amount, and status checks.
- `database/seeds/members/member_4_appointments_payments.sql` — seeds a demo appointment and its simulated payment.
- `database/reports/member_4_billing/01_revenue_and_refunds.sql` — creates `v_payment_summary` with paid amounts, completed refunds, and remaining balance.
- `database/reports/member_4_billing/02_cancelled_appointments_refunds.sql` — creates `v_appointment_schedule` and lists cancelled appointments with related payment/refund state.

### Member 5 — authentication/admin database work (Kareem)

- `database/members/member_5_auth_admin.sql` — creates `user_account` with role/status constraints and `contact_request` for visitor messages.
- `database/seeds/members/member_5_auth_admin.sql` — inserts the synthetic demo doctor account used by the shared seed set. It is a demo fixture, not an admin credential.
- `database/reports/member_5_admin/01_user_accounts_by_role.sql` — creates `v_active_doctors` and counts user accounts by role/status.
- `database/reports/member_5_admin/02_department_activity.sql` — creates `v_department_activity_summary` and counts operations and reservations by department, location, and date.

These paths describe SQL only. Python application code and templates remain outside this database file map and are Member 5’s separate app work.

## Member 1 — Database design and patient management

**Main database tables:** `Patient`, `Admission`.

**Responsibilities**

- Coordinate the combined ER diagram and schema: entities, attributes, relationships, cardinalities, participation constraints, primary keys, foreign keys, uniqueness, and normalization.
- Create and edit patient profiles with a unique patient number and SSN, contact details, date of birth, and sex.
- Record medical history, current status, blood pressure, heart rate, temperature, and department admission date.
- Combine all members’ `CREATE` and `INSERT` scripts into one working database.

**Screens:** patient registration/profile, patient search, medical records, and admission management.

**Two proposed reports:**

1. Patient admission history by joining Patient and Admission.
2. Number of admitted patients grouped by admission date or status.

**Validation cases:** duplicate patient number or SSN; invalid/missing required fields; admission for a nonexistent patient.

**Dependencies:** agree on `PatientID` and `AdmissionID` with Members 2–4; coordinate shared keys, schema, and data dictionary with everyone.

## Member 2 — Doctors and medical management

**Main database tables:** `Doctor`, `Department`, `DepartmentLocation`, `TreatmentRelationship`, `Prescription`, `Medication`, `PrescriptionItem`.

**Responsibilities**

- Maintain doctor profile data: name, sex, birth date, unique SSN, specialty, degree, department, and membership start date.
- Maintain department name/code, chairperson, management start date, and multiple locations.
- Assign multiple doctors to patients and track treatment history and weekly treatment hours.
- Record prescriptions with doctor, patient, date, medication, dose, daily frequency, and medication start/end dates.
- Let users search doctors by specialty and location.

**Screens:** doctor profiles/search, department management, doctor-patient assignments, prescriptions, and medication records.

**Two proposed reports:**

1. Patients assigned to each doctor, including weekly hours.
2. Prescription history showing patient, doctor, and medication.

**Validation cases:** duplicate doctor SSN or department code; invalid medication dates/dose; assignment to a nonexistent doctor or patient.

**Dependencies:** use Member 1’s `PatientID`; provide `DoctorID`, `DepartmentID`, and location keys to Members 3–5; agree on chairperson FK and insertion order.

## Member 3 — Operating rooms and surgery scheduling

**Main database tables:** `Room`, `RoomReservation`, `Operation`, `OperationTeam`.

**Responsibilities**

- Maintain operating room location, suitability, and availability.
- Schedule an operation for a patient with planned start/end times and an assigned surgeon or surgical team.
- Let doctors reserve suitable rooms and see available time slots.
- Prevent overlapping active reservations in the same room; validate time ranges and check conflicts when bookings change.
- Track operation status as scheduled, completed, or cancelled; release cancelled room bookings.

**Screens:** room list, available time slots, surgery booking, surgical team assignment, and operation schedule.

**Two proposed reports:**

1. Available operating rooms for a selected time interval.
2. Number of operations per operating room using joins and `GROUP BY`.

**Validation cases:** overlapping bookings; adjacent non-overlapping bookings; end before start; unsuitable room; cancelled reservation.

**Dependencies:** use `PatientID`, `DoctorID`, and `DepartmentID` from Members 1–2; share `OperationID` and status with Member 4; coordinate scheduling reports with Member 5.

**Conflict rule to remember:** two intervals overlap when `existing.start < requested.end AND existing.end > requested.start`. If one ends exactly when the next begins, they are adjacent and do not overlap. Concurrent bookings need a transaction-safe check, such as locking the room row before checking and inserting.

## Member 4 — Appointments and payments

**Main database tables:** `Appointment`, `Payment`, `Refund` (with cancellation status).

**Responsibilities**

- Let patients book appointments with doctors and view booking history.
- Cancel appointments and track their status.
- Simulate payments and store amount, date, and status; do not connect to a real payment service.
- Support appointment and operation charges with a documented pricing rule.
- Track refund requests, refund amounts, refund status, and payment history.

**Screens:** appointment registration/history/cancellation, simulated payment, and refund management.

**Two proposed reports:**

1. Collected revenue with payment status and refunds handled explicitly.
2. Cancelled appointments joined with their related refund status.

**Validation cases:** invalid patient/doctor; invalid or negative payment; refund larger than paid amount; duplicate refund; cancellation of a completed appointment.

**Dependencies:** use `PatientID` and `DoctorID` from Members 1–2 and `OperationID` from Member 3; send financial reports to Member 5.

## Member 5 — Authentication and admin dashboard

**Main database tables:** `UserAccount`, `ContactRequest`; `UploadedFile` is optional.

**Responsibilities**

- Implement registration, login, profiles, and logout for applicable patients, doctors, nurses, employees, and administrators.
- Define roles and enforce authorization on the server; store password hashes, never plaintext passwords.
- Build a visitor home page and contact/request form.
- Build the admin dashboard and integrate reports for appointments, admissions, doctor-patient activity, prescriptions, room allocation, and department activity.
- Coordinate application integration, end-to-end testing, README/setup guide, and final demo.

**Screens:** home, contact form, registration/login, profile, admin dashboard, and report pages.

**Two proposed reports:**

1. User account counts grouped by role.
2. Department activity summary using other modules’ data.

**Validation cases:** incorrect login; duplicate account; unauthorized role access; invalid contact form; integrated workflow/dashboard checks.

**Dependencies:** agree on user-to-profile links and access rules with all members; collect their reports, setup details, and test results.

## How the modules fit together

```text
UserAccount ── links to applicable patient/doctor/staff profile
Patient ── Admission
Patient ── Appointment ── Doctor
Patient ── TreatmentRelationship ── Doctor
Patient + Doctor ── Operation ── OperationTeam ── Doctor
Operation ── RoomReservation ── Room ── DepartmentLocation ── Department
Prescription ── PrescriptionItem ── Medication
Appointment or Operation ── Payment ── Refund
```

These are conceptual links for studying the modules. The final ERD and exact optional/required cardinalities must be agreed by the team.

## Shared submission checklist

Every member contributes their module’s ER entities/relationships, relational schema, keys, data dictionary entries, synthetic `CREATE`/`INSERT` data, working screens/backend, **two SQL reports**, use cases, validation results, user-guide section, and individual contribution statement.

The combined team submits one ER diagram, one relational schema, one working application/database, the combined SQL create/populate scripts, and an integrated demo/setup guide. Keep IDs and column names consistent across all modules.

## Quick concepts to review before the demo

- **Primary key:** identifies one row. **Foreign key:** links a row to a valid row in another table.
- **Unique constraint:** prevents duplicate identifiers such as patient numbers, SSNs, emails, or department codes.
- **Join:** combines related rows, such as Patient with Admission or Appointment with Doctor.
- **`GROUP BY`:** aggregates rows by a category, such as operation count per room or account count per role.
- **Many-to-many relationship:** use a linking table, such as `OperationTeam` for operations and doctors.
- **Transaction:** groups related database actions so a partial booking/payment does not remain after failure.
- **Role authorization:** check the signed-in user’s role on the server before protected actions; hiding a button alone is not access control.
- **Synthetic data:** use fictional records in seed scripts and demos.

## Current app alignment reminder

The five-member PDFs are the original allocation. They include Admission and patient vitals, treatment assignment/history, room availability/time slots and booking updates, a pricing rule and patient booking history, visitor/contact pages, and account counts by role. Compare the app with these original responsibilities before calling the project complete; some of those screens/workflows may still need implementation.

## How to set up and run the complete database and app

1. Start the local MySQL server and open MySQL Workbench. Connect to your local server.
2. In Workbench, open and run `database/00_create_database.sql` once. It creates/selects the `orms` database.
3. If you are upgrading a database created before the patient vital columns were added, run `database/migrations/001_add_patient_vitals.sql` in Workbench once. Do not run this migration again after the columns exist. A new empty database does not need this migration.
4. In PowerShell, change to the project root and activate the virtual environment if needed:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

5. Confirm the project-root `.env` has a `DATABASE_URL` for the `orms` schema and a private `SESSION_SECRET_KEY`. Then run the database initializer:

   ```powershell
   python -m scripts.init_db
   ```

   This applies every member schema in dependency order, loads all synthetic member seed rows, and executes all report files to create their views. Normally, this is the only command needed to seed the database; do not run each seed file separately.
6. Create an administrator once, if one does not already exist:

   ```powershell
   python -m scripts.create_admin
   ```

7. Start the web app:

   ```powershell
   python -m uvicorn app.main:app --reload
   ```

8. Open `http://127.0.0.1:8000/login`. The demo doctor is `dr.demo@example.test` / `DemoDoctor!2026`; the admin credentials are the ones entered in step 6.

To run one report manually, open its file in `database/reports/member_*/` in Workbench and execute it after the schema and seed setup. A report file may create/replace a view and then select from it. To run just the full database setup again, `python -m scripts.init_db` is designed to recreate views and reapply repeatable seed rows. You do not run SQL during ordinary app startup.

## Complete member SQL files

The code blocks below reproduce the current SQL source files. The paths above each block are the authoritative standalone files used by `scripts.init_db`.

### Member 1 — Database and patients

#### `database/members/member_1_patients_admissions.sql`

```sql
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
```

#### `database/seeds/members/member_1_patients_admissions.sql`

```sql
USE orms;

INSERT INTO patient (patient_id, patient_number, name, sex, birth_date, phone, email, blood_pressure, heart_rate, temperature, status)
VALUES (9001, 'PT-DEMO-001', 'Alex Sample', 'unspecified', '1990-05-14', '555-0100', 'patient.demo@example.test', '120/80', 72, 36.8, 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), status = VALUES(status);

INSERT INTO admission (admission_id, patient_id, department_id, admission_date, status)
VALUES (9001, 9001, 9001, CURRENT_TIMESTAMP, 'admitted')
ON DUPLICATE KEY UPDATE department_id = VALUES(department_id), status = VALUES(status);
```

#### `database/reports/member_1_patients/01_admission_history.sql`

```sql
USE orms;
CREATE OR REPLACE VIEW v_patient_admission_history AS
SELECT p.patient_id, p.patient_number, p.name AS patient_name,
       a.admission_id, a.department_id, d.name AS department_name,
       a.admission_date, a.discharge_date, a.status AS admission_status
FROM patient AS p
JOIN admission AS a ON a.patient_id = p.patient_id
JOIN department AS d ON d.department_id = a.department_id;

SELECT patient_number, patient_name, department_name, admission_date, discharge_date, admission_status
FROM v_patient_admission_history
ORDER BY admission_date DESC, patient_name;
```

#### `database/reports/member_1_patients/02_admitted_patients_by_date_status.sql`

```sql
USE orms;
SELECT DATE(admission_date) AS admission_day, status AS admission_status,
       COUNT(*) AS admitted_patient_count
FROM admission
GROUP BY DATE(admission_date), status
ORDER BY admission_day DESC, admission_status;
```

### Member 2 — Doctors and medical management

#### `database/members/member_2_doctors_department.sql`

```sql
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
```

#### `database/members/member_2_treatment_prescriptions.sql`

```sql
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
```

#### `database/seeds/members/member_2_doctors_departments.sql`

```sql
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
```

#### `database/seeds/members/member_2_treatment_prescriptions.sql`

```sql
USE orms;

INSERT INTO prescription (prescription_id, doctor_id, patient_id, prescription_date, status, notes)
VALUES (9001, 9001, 9001, CURRENT_DATE, 'active', 'Synthetic demonstration record')
ON DUPLICATE KEY UPDATE status = VALUES(status), notes = VALUES(notes);

INSERT INTO prescription_item (prescription_item_id, prescription_id, medication_id, dose, frequency_per_day, start_date, end_date, instructions)
VALUES (9001, 9001, 9001, '1 tablet', 1, CURRENT_DATE, DATE_ADD(CURRENT_DATE, INTERVAL 4 DAY), 'Demo only; not medical advice')
ON DUPLICATE KEY UPDATE dose = VALUES(dose), frequency_per_day = VALUES(frequency_per_day), end_date = VALUES(end_date);
```

#### `database/reports/member_2_medical/01_patients_per_doctor_weekly_hours.sql`

```sql
USE orms;
CREATE OR REPLACE VIEW v_doctor_workload AS
SELECT d.doctor_id, d.name AS doctor_name,
       COALESCE(a.scheduled_appointments, 0) AS scheduled_appointments,
       COALESCE(a.completed_appointments, 0) AS completed_appointments,
       COALESCE(a.cancelled_appointments, 0) AS cancelled_appointments,
       COALESCE(tr.patient_count, 0) AS assigned_patient_count,
       COALESCE(tr.relationship_weekly_hours, 0) AS relationship_weekly_hours
FROM doctor AS d
LEFT JOIN (
  SELECT doctor_id,
         SUM(status = 'scheduled') AS scheduled_appointments,
         SUM(status = 'completed') AS completed_appointments,
         SUM(status = 'cancelled') AS cancelled_appointments
  FROM appointment GROUP BY doctor_id
) AS a ON a.doctor_id = d.doctor_id
LEFT JOIN (
  SELECT doctor_id, COUNT(DISTINCT patient_id) AS patient_count,
         SUM(weekly_hours) AS relationship_weekly_hours
  FROM treatment_relationship WHERE status = 'active' GROUP BY doctor_id
) AS tr ON tr.doctor_id = d.doctor_id;

SELECT doctor_name, assigned_patient_count, relationship_weekly_hours,
       scheduled_appointments, completed_appointments, cancelled_appointments
FROM v_doctor_workload ORDER BY doctor_name;
```

#### `database/reports/member_2_medical/02_prescription_history.sql`

```sql
USE orms;
CREATE OR REPLACE VIEW v_prescription_history AS
SELECT p.prescription_id, p.prescription_date, p.status AS prescription_status,
       patient.patient_number, patient.name AS patient_name,
       doctor.doctor_id, doctor.name AS doctor_name,
       medication.name AS medication_name, medication.strength,
       item.dose, item.frequency_per_day, item.start_date, item.end_date, item.instructions
FROM prescription AS p
JOIN patient ON patient.patient_id = p.patient_id
JOIN doctor ON doctor.doctor_id = p.doctor_id
JOIN prescription_item AS item ON item.prescription_id = p.prescription_id
JOIN medication ON medication.medication_id = item.medication_id;

SELECT prescription_date, patient_name, doctor_name, medication_name,
       dose, frequency_per_day, start_date, end_date
FROM v_prescription_history
ORDER BY prescription_date DESC, patient_name, medication_name;
```

### Member 3 — Operating rooms and scheduling

#### `database/members/member_3_operating_rooms_scheduling.sql`

```sql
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
```

#### `database/seeds/members/member_3_scheduling.sql`

```sql
USE orms;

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
```

#### `database/reports/member_3_scheduling/01_available_rooms_for_interval.sql`

```sql
USE orms;
SET @slot_start = TIMESTAMPADD(DAY, 6, CURRENT_TIMESTAMP);
SET @slot_end = TIMESTAMPADD(HOUR, 2, @slot_start);

CREATE OR REPLACE VIEW v_upcoming_operations AS
SELECT o.operation_id, o.procedure_name, o.planned_start, o.planned_end,
       o.status AS operation_status, p.patient_id, p.patient_number,
       p.name AS patient_name, d.doctor_id AS lead_doctor_id,
       d.name AS lead_doctor_name, rr.reservation_id,
       rr.status AS reservation_status, room.room_id, room.room_number
FROM operation AS o
JOIN patient AS p ON p.patient_id = o.patient_id
JOIN doctor AS d ON d.doctor_id = o.lead_doctor_id
LEFT JOIN room_reservation AS rr ON rr.operation_id = o.operation_id
LEFT JOIN room ON room.room_id = rr.room_id
WHERE o.status IN ('planned','in_progress') AND o.planned_start >= CURRENT_TIMESTAMP;

CREATE OR REPLACE VIEW v_room_directory AS
SELECT r.room_id, department.department_id, department.name AS department_name,
       location.location_no, location.location_name, r.room_number,
       r.suitability, r.status AS room_status
FROM room AS r
JOIN department ON department.department_id = r.department_id
JOIN department_location AS location
  ON location.department_id = r.department_id AND location.location_no = r.location_no;

SELECT room_id, department_name, location_name, room_number, suitability
FROM v_room_directory AS r
WHERE room_status = 'available'
  AND NOT EXISTS (
    SELECT 1 FROM room_reservation AS booking
    WHERE booking.room_id = r.room_id AND booking.status IN ('reserved','confirmed')
      AND booking.start_time < @slot_end AND booking.end_time > @slot_start
  )
ORDER BY department_name, location_name, room_number;
```

#### `database/reports/member_3_scheduling/02_operations_per_room_and_utilization.sql`

```sql
USE orms;
CREATE OR REPLACE VIEW v_room_utilization_daily AS
SELECT r.room_id, r.room_number, DATE(rr.start_time) AS reservation_date,
       COUNT(*) AS reservation_count,
       SUM(TIMESTAMPDIFF(MINUTE, rr.start_time, rr.end_time)) AS reserved_minutes
FROM room_reservation AS rr
JOIN room AS r ON r.room_id = rr.room_id
WHERE rr.status IN ('reserved','confirmed','completed')
GROUP BY r.room_id, r.room_number, DATE(rr.start_time);

SELECT room_number, COUNT(DISTINCT operation_id) AS operation_count
FROM room
LEFT JOIN room_reservation USING (room_id)
WHERE room_reservation.status IS NULL OR room_reservation.status <> 'cancelled'
GROUP BY room.room_id, room_number
ORDER BY operation_count DESC, room_number;

SELECT reservation_date, room_number, reservation_count, reserved_minutes
FROM v_room_utilization_daily
ORDER BY reservation_date DESC, room_number;
```

### Member 4 — Appointments and payments

#### `database/members/member_4_appointments_payments.sql`

```sql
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
```

#### `database/seeds/members/member_4_appointments_payments.sql`

```sql
USE orms;

INSERT INTO appointment (appointment_id, patient_id, doctor_id, date_time, status)
VALUES (9001, 9001, 9001, TIMESTAMPADD(DAY, 2, CURRENT_TIMESTAMP), 'scheduled')
ON DUPLICATE KEY UPDATE date_time = VALUES(date_time), status = VALUES(status);

INSERT INTO payment (payment_id, operation_id, amount, currency, payment_date, status, method_label)
VALUES (9001, 9001, 125.00, 'USD', CURRENT_TIMESTAMP, 'paid', 'simulated cash')
ON DUPLICATE KEY UPDATE amount = VALUES(amount), status = VALUES(status), method_label = VALUES(method_label);
```

#### `database/reports/member_4_billing/01_revenue_and_refunds.sql`

```sql
USE orms;
CREATE OR REPLACE VIEW v_payment_summary AS
SELECT p.payment_id, p.appointment_id, p.operation_id, p.amount, p.currency,
       p.payment_date, p.status AS payment_status,
       COALESCE(r.refunded_amount, 0.00) AS completed_refund_amount,
       p.amount - COALESCE(r.refunded_amount, 0.00) AS remaining_amount
FROM payment AS p
LEFT JOIN (
  SELECT payment_id, SUM(amount) AS refunded_amount
  FROM refund WHERE status = 'completed' GROUP BY payment_id
) AS r ON r.payment_id = p.payment_id;

SELECT payment_status, currency, COUNT(*) AS payment_count,
       SUM(amount) AS gross_amount, SUM(completed_refund_amount) AS refunds,
       SUM(remaining_amount) AS remaining_amount
FROM v_payment_summary
GROUP BY payment_status, currency
ORDER BY payment_status, currency;
```

#### `database/reports/member_4_billing/02_cancelled_appointments_refunds.sql`

```sql
USE orms;
CREATE OR REPLACE VIEW v_appointment_schedule AS
SELECT a.appointment_id, a.date_time, a.status AS appointment_status,
       a.cancelled_at, a.cancellation_reason,
       p.patient_id, p.patient_number, p.name AS patient_name,
       d.doctor_id, d.name AS doctor_name, d.specialty
FROM appointment AS a
JOIN patient AS p ON p.patient_id = a.patient_id
JOIN doctor AS d ON d.doctor_id = a.doctor_id;

SELECT schedule.appointment_id, schedule.date_time, schedule.patient_name,
       schedule.doctor_name, schedule.cancellation_reason,
       payment.payment_id, payment.status AS payment_status,
       refund.refund_id, refund.amount AS refund_amount, refund.status AS refund_status
FROM v_appointment_schedule AS schedule
LEFT JOIN payment ON payment.appointment_id = schedule.appointment_id
LEFT JOIN refund ON refund.payment_id = payment.payment_id
WHERE schedule.appointment_status = 'cancelled'
ORDER BY schedule.date_time DESC;
```

### Member 5 — Authentication and admin database work (Kareem)

#### `database/members/member_5_auth_admin.sql`

```sql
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
```

#### `database/seeds/members/member_5_auth_admin.sql`

```sql
USE orms;

INSERT INTO user_account (user_id, email, password_hash, role, status, full_name)
VALUES (9001, 'dr.demo@example.test', '$argon2id$v=19$m=65536,t=3,p=4$L3mG8gra4ZPfxAVuxhftAg$dnaHNFcs4L4xd8/UHtLVQbzCPPYiC3cowFuFy4IVpIE', 'doctor', 'active', 'Dr. Demo')
ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash), full_name = VALUES(full_name), role = VALUES(role), status = VALUES(status);
```

#### `database/reports/member_5_admin/01_user_accounts_by_role.sql`

```sql
USE orms;
CREATE OR REPLACE VIEW v_active_doctors AS
SELECT d.doctor_id, d.name, d.specialty, d.degree, d.department_id,
       d.status AS doctor_status, ua.user_id, ua.email, ua.status AS account_status
FROM doctor AS d
JOIN user_account AS ua ON ua.user_id = d.user_id
WHERE d.status = 'active' AND ua.status = 'active';

SELECT role, status, COUNT(*) AS account_count
FROM user_account
GROUP BY role, status
ORDER BY role, status;
```

#### `database/reports/member_5_admin/02_department_activity.sql`

```sql
USE orms;
CREATE OR REPLACE VIEW v_department_activity_summary AS
SELECT department.department_id, department.name AS department_name,
       location.location_no, location.location_name,
       DATE(operation.planned_start) AS activity_date,
       COUNT(DISTINCT operation.operation_id) AS operation_count,
       COUNT(DISTINCT reservation.reservation_id) AS reservation_count
FROM department
JOIN department_location AS location ON location.department_id = department.department_id
LEFT JOIN room ON room.department_id = location.department_id AND room.location_no = location.location_no
LEFT JOIN room_reservation AS reservation ON reservation.room_id = room.room_id AND reservation.status <> 'cancelled'
LEFT JOIN operation ON operation.operation_id = reservation.operation_id AND operation.status <> 'cancelled'
GROUP BY department.department_id, department.name, location.location_no,
         location.location_name, DATE(operation.planned_start);

SELECT department_name, location_name, activity_date, operation_count, reservation_count
FROM v_department_activity_summary
ORDER BY activity_date DESC, department_name, location_name;
```

## Shared SQL and manual Workbench setup

The initializer handles the order automatically. If you prefer Workbench, run the following files in order after connecting to the same MySQL server used by the app.

1. `database/00_create_database.sql`
2. `database/members/member_5_auth_admin.sql`
3. `database/members/member_2_doctors_department.sql`
4. `database/members/member_1_patients_admissions.sql`
5. `database/members/member_2_treatment_prescriptions.sql`
6. `database/members/member_3_operating_rooms_scheduling.sql`
7. `database/members/member_4_appointments_payments.sql`
8. `database/seeds/members/member_5_auth_admin.sql`
9. `database/seeds/members/member_2_doctors_departments.sql`
10. `database/seeds/members/member_1_patients_admissions.sql`
11. `database/seeds/members/member_2_treatment_prescriptions.sql`
12. `database/seeds/members/member_3_scheduling.sql`
13. `database/seeds/members/member_4_appointments_payments.sql`
14. `database/reports/member_1_patients/01_admission_history.sql`
15. `database/reports/member_1_patients/02_admitted_patients_by_date_status.sql`
16. `database/reports/member_2_medical/01_patients_per_doctor_weekly_hours.sql`
17. `database/reports/member_2_medical/02_prescription_history.sql`
18. `database/reports/member_3_scheduling/01_available_rooms_for_interval.sql`
19. `database/reports/member_3_scheduling/02_operations_per_room_and_utilization.sql`
20. `database/reports/member_4_billing/01_revenue_and_refunds.sql`
21. `database/reports/member_4_billing/02_cancelled_appointments_refunds.sql`
22. `database/reports/member_5_admin/01_user_accounts_by_role.sql`
23. `database/reports/member_5_admin/02_department_activity.sql`

For an existing database missing all three patient vital columns, run the migration after the patient table exists and before the patient seed. Check `SHOW COLUMNS FROM patient;` first. If only some columns are missing, add only those missing columns. Fresh databases already receive the columns from the schema.

After setup, run `database/validation/run_validation.sql` for integrity checks. The report files create views where needed and show example results. The SQL files below are shared setup and validation files.

### `database/00_create_database.sql`

```sql
-- Run with a MySQL account allowed to create databases.
CREATE DATABASE IF NOT EXISTS orms
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;
USE orms;
```

### `database/migrations/001_add_patient_vitals.sql`

```sql
USE orms;

-- Run once when upgrading a database created before patient vitals were added.
ALTER TABLE patient
  ADD COLUMN blood_pressure VARCHAR(32) NULL,
  ADD COLUMN heart_rate INT NULL,
  ADD COLUMN temperature DECIMAL(4,1) NULL;
```

### `database/validation/run_validation.sql`

```sql
USE orms;

-- Expected: one active synthetic doctor, patient, room, operation, and reservation.
SELECT 'demo core records' AS check_name,
       (SELECT COUNT(*) FROM doctor WHERE doctor_id = 9001) AS doctor_rows,
       (SELECT COUNT(*) FROM patient WHERE patient_id = 9001) AS patient_rows,
       (SELECT COUNT(*) FROM room WHERE room_id = 9001) AS room_rows,
       (SELECT COUNT(*) FROM operation WHERE operation_id = 9001) AS operation_rows,
       (SELECT COUNT(*) FROM room_reservation WHERE reservation_id = 9001) AS reservation_rows;

-- Expected: matching upcoming operation row (provided seed operation is still in the future).
SELECT * FROM v_upcoming_operations WHERE operation_id = 9001;

-- Expected: zero invalid operation and reservation time ranges.
SELECT 'invalid operation ranges' AS check_name, COUNT(*) AS failures
FROM operation WHERE planned_end <= planned_start;
SELECT 'invalid reservation ranges' AS check_name, COUNT(*) AS failures
FROM room_reservation WHERE end_time <= start_time;

-- Expected: no payment has zero or two billable targets.
SELECT 'invalid payment target count' AS check_name, COUNT(*) AS failures
FROM payment WHERE (appointment_id IS NULL) = (operation_id IS NULL);

-- Expected: no completed refunds exceed the original payment amount.
SELECT p.payment_id, p.amount, SUM(r.amount) AS completed_refunds
FROM payment AS p
JOIN refund AS r ON r.payment_id = p.payment_id AND r.status = 'completed'
GROUP BY p.payment_id, p.amount
HAVING SUM(r.amount) > p.amount;

-- Expected overlap count = 1. The predicate is the same interval rule used by the app:
-- existing.start < candidate.end AND existing.end > candidate.start.
SELECT COUNT(*) AS expected_overlap_count
FROM room_reservation
WHERE room_id = 9001 AND status IN ('reserved','confirmed')
  AND start_time < (SELECT end_time FROM room_reservation WHERE reservation_id = 9001)
  AND end_time > (SELECT start_time FROM room_reservation WHERE reservation_id = 9001);

-- A candidate beginning exactly at the existing end is adjacent, not overlapping; expected count = 0.
SELECT COUNT(*) AS expected_adjacent_overlap_count
FROM room_reservation
WHERE room_id = 9001 AND status IN ('reserved','confirmed')
  AND start_time < TIMESTAMPADD(HOUR, 1, (SELECT end_time FROM room_reservation WHERE reservation_id = 9001))
  AND end_time > (SELECT end_time FROM room_reservation WHERE reservation_id = 9001);

-- Constraint demonstrations (uncomment one at a time; each should be rejected):
-- INSERT INTO room (department_id, location_no, room_number, suitability, status)
-- VALUES (999999, 1, 'BAD-ROOM', 'General surgery', 'available'); -- invalid composite location FK
-- INSERT INTO operation (patient_id, lead_doctor_id, procedure_name, planned_start, planned_end)
-- VALUES (9001, 9001, 'Bad duration', CURRENT_TIMESTAMP, DATE_SUB(CURRENT_TIMESTAMP, INTERVAL 1 HOUR)); -- CHECK fails
```

## Practice queries in Workbench

Select `orms` first. This example counts admissions by status.

```sql
USE orms;
SELECT status, COUNT(*) AS admission_count FROM admission GROUP BY status;
SELECT doctor_id, SUM(weekly_hours) AS total_hours
FROM treatment_relationship WHERE status = 'active' GROUP BY doctor_id;
```

To practice updating the demo admission, run this whole block in one Workbench session. The rollback undoes the change.

```sql
START TRANSACTION;
UPDATE admission SET status = 'discharged', discharge_date = CURRENT_TIMESTAMP
WHERE admission_id = 9001 AND admission_date <= CURRENT_TIMESTAMP;
SELECT * FROM admission WHERE admission_id = 9001;
ROLLBACK;
```
