# Phase 2 Plan — Operating Room Information System

## Project direction

Phase 1 discussion is complete. Phase 2 has two parts: **Part A** is the four-person database team; **Part B** is the FastAPI application we will build together. The selected department is **Operating Rooms**.

### Agreed technology

- Database: **MySQL 8.0.16 or newer**, InnoDB, `utf8mb4`. (MySQL began enforcing `CHECK` constraints in 8.0.16.)
- App: FastAPI + SQLAlchemy 2.x + Alembic.
- UI: Jinja2 server-rendered pages using a Tabler dashboard layout and its Bootstrap-based CSS. Python handles app behavior; HTML/CSS are the presentation layer.
- Use synthetic data only. Do not put real patient data or plaintext passwords in the schema or seed files.

## Shared database contract — all four owners follow this

1. Use lowercase `snake_case` names and singular table names: `patient`, `room_reservation`, etc. Use InnoDB and `utf8mb4` consistently.
2. Use `BIGINT UNSIGNED AUTO_INCREMENT` primary keys named `<entity>_id`, except for join tables where the pair of foreign keys is the composite primary key. Use `DATETIME` for timestamps and `DATE` for dates. Store times consistently in UTC; document that convention.
3. Name foreign keys `fk_<table>_<referenced_table>` and indexes `ix_<table>_<columns>`; unique constraints `uq_<table>_<columns>`.
4. Use explicit foreign keys, `NOT NULL` where appropriate, indexes on foreign keys and common filters, `CHECK` constraints for valid ranges/enums when supported, and `ON DELETE RESTRICT` for clinical/financial history. Avoid cascading deletion of patient, doctor, operation, or payment history. Use status/cancelled fields to retain history.
5. Use `DECIMAL(10,2)` for money. Keep a currency code if the team may need multiple currencies; otherwise document the chosen fixed currency. Passwords are hashes created by the app, never plaintext.
6. Every table owner must include column descriptions in the shared data dictionary, explain nullable fields, and provide a small synthetic seed set that respects foreign-key order.
7. Do not implement the same schema in both hand-written DDL and Alembic as separate competing sources. Part A delivers canonical MySQL DDL; Part B can translate it to SQLAlchemy/Alembic or use the agreed DDL as the initial schema. Keep the final schema and migrations aligned.

### Core relationships and assumptions

- An operation is for one patient and is led by one doctor; an operation may have several team members.
- A room reservation references one operation and one room. An operation has at most one active room reservation in the first version.
- A reservation is unavailable when its status is `reserved` or `confirmed`; cancelled/completed reservations do not block new bookings.
- Doctors and patients each link to a `user_account`. A `department` has multiple `department_location` rows; each room belongs to one location.
- A prescription belongs to a doctor and patient and contains one or more rows in `prescription_item`; each item references a medication.
- `admission` is separate from a doctor-patient `treatment_relationship`. Include admission only if the team’s final scope actually needs inpatient episodes; do not put treatment relationship fields into admission.

## Part A — Four database work packets

Each packet below is written as a prompt that can be given directly to another LLM. The person receiving it owns the output and must review it for correctness before merging. All outputs go in the shared project under the paths specified below.

### Person 1 prompt — Accounts, patients, doctors, departments, locations, rooms

> You are the database designer for Part A of a student Operating Room Information System. Use MySQL 8.0.16+, InnoDB, `utf8mb4`, and the shared database contract in `PHASE2_PLAN.md`. Produce the tables listed below, with valid MySQL DDL, keys, indexes, constraints, and comments. Do not invent unrelated features.
>
> **Tables to create:**
> - `user_account`: `user_id` PK, email (unique, normalized/trimmed by app), `password_hash`, role (`admin`, `doctor`, `nurse`, `staff`, `patient`), status (`active`, `disabled`), `full_name`, `created_at`.
> - `patient`: `patient_id` PK, `user_id` unique nullable FK to `user_account` (allow an imported patient without login), `patient_number` unique, SSN unique nullable, name, sex, birth date, phone, email, address, medical history, status, and created timestamp. Explain why sensitive values are nullable and keep login credentials out of this table.
> - `doctor`: `doctor_id` PK, `user_id` unique FK to `user_account`, name, sex, birth date, SSN unique nullable, specialty, degree, department FK, employment start date, status. Doctor must be linked to an account; account role must be validated by application/seed data because cross-table CHECKs are not suitable.
> - `department`: `department_id` PK, unique name and code, optional chair doctor FK, management start date, status. Seed the selected operating-room department.
> - `department_location`: composite PK (`department_id`, `location_no`), location name, optional address/building details, active flag, FK to department.
> - `room`: `room_id` PK, FK to its department location using the composite key, `room_number`, suitability/type, availability/status, optional notes. Enforce unique (`department_id`, `location_no`, `room_number`). Define a small controlled room suitability vocabulary that supports the demo.
>
> **DDL dependency note:** `doctor.department_id` references `department`, while `department.chair_doctor_id` references `doctor`. Break this cycle by creating `department` first with `chair_doctor_id` temporarily omitted, then `doctor`, then add the chair FK with `ALTER TABLE`. Document this ordering so clean installs work.
>
> **Views you own:** create `v_active_doctors` (doctor and account identity/status fields, no password hash) and `v_room_directory` (department, location, room number, suitability, room status). Views must expose only fields useful to the app/reporting; never expose password hashes or SSN.
>
> **Files to deliver:** `database/01_core_and_rooms.sql` (tables, indexes, constraints, and your two views), `database/data_dictionary_core.csv` (table, column, type, nullable, key, meaning), and `database/seeds/01_core_and_rooms.sql` with synthetic data. Include setup comments and test queries demonstrating unique constraints and FKs. Coordinate exact column names with Persons 2–4 before finalizing.
>
> **Quality checks:** all referenced tables in your file must be created earlier by you or listed as an explicit dependency; avoid duplicate department fields in doctor and room; ensure room location FK uses both columns; make DDL re-runnable where practical (`CREATE TABLE IF NOT EXISTS` is acceptable for initial class setup, but explain limitations). Include no real SSNs, patient details, or credentials.

### Person 2 prompt — Operations, team assignments, reservations, conflict prevention

> You are the database designer for scheduling in a student Operating Room Information System. Use MySQL 8.0.16+, InnoDB, `utf8mb4`, and the shared database contract. Depend on Person 1’s `patient`, `doctor`, and `room` definitions; coordinate exact names before writing final SQL.
>
> **Tables to create:**
> - `operation`: `operation_id` PK, `patient_id` FK, `lead_doctor_id` FK, concise procedure/description field, planned start and end, status (`planned`, `in_progress`, `completed`, `cancelled`), created timestamp, optional notes. Require end > start. Keep history when cancelled.
> - `operation_team`: composite PK (`operation_id`, `doctor_id`), role/team assignment, assigned timestamp, FK to operation and doctor. Add the lead doctor as a team member in seed data; document that application logic must keep `lead_doctor_id` consistent with a team row if that policy is adopted.
> - `room_reservation`: `reservation_id` PK, `room_id` FK, `operation_id` unique FK for the one-reservation-per-operation first-version rule, `start_time`, `end_time`, status (`reserved`, `confirmed`, `cancelled`, `completed`), created timestamp, optional cancellation reason. Require end > start and index room/status/time fields.
>
> **Views you own:** `v_upcoming_operations` (future non-cancelled operations joined to patient and lead doctor, with room/reservation when present) and `v_room_utilization_daily` (date, room, reserved minutes and count for non-cancelled reservations; state the reporting denominator if you include utilization percentage). Avoid `SELECT *` and expose no SSN.
>
> **Conflict rule:** MySQL has no PostgreSQL-style exclusion constraint for overlapping time ranges. Supply a transaction-safe booking routine or a documented transaction pattern that the app can call: lock the target `room` row with `SELECT ... FOR UPDATE`, then check for another active reservation where `existing.start_time < new.end_time AND existing.end_time > new.start_time`, then insert/update or return a clear conflict. Include a stored procedure only if runnable on the selected MySQL version; otherwise provide exact SQL transaction steps. Explain that app-only check-then-insert without locking is race-prone. Keep completed/cancelled rows out of the blocking check.
>
> **Files to deliver:** `database/02_operations_and_scheduling.sql` (tables, indexes, constraints, views, and transaction-safe conflict implementation), `database/seeds/02_operations_and_scheduling.sql`, and `database/validation/02_scheduling_checks.sql` with one successful booking, one overlapping booking rejected, and one adjacent non-overlapping booking accepted. Include a concise app handoff showing how SQLAlchemy should call/use the conflict mechanism.
>
> Do not create patient, doctor, room, appointment, payment, or prescription tables. Reference their agreed keys. Include synthetic values only.

### Person 3 prompt — Appointments, treatment relationships, prescriptions, medications

> You are the database designer for clinical workflows in a student Operating Room Information System. Use MySQL 8.0.16+, InnoDB, `utf8mb4`, and the shared database contract. Depend on Person 1’s patient/doctor tables and Person 2’s operation table only if you explicitly need an operation link. Do not duplicate person details.
>
> **Tables to create:**
> - `appointment`: `appointment_id` PK, patient and doctor FKs, `date_time`, booked timestamp, status (`scheduled`, `completed`, `cancelled`, `no_show`), optional cancellation timestamp/reason, created timestamp. Add useful indexes for doctor/date and patient/date. Appointments are not the same entity as room reservations.
> - `treatment_relationship`: composite or surrogate PK (justify choice), patient and doctor FKs, start date, optional end date, weekly hours (bounded nonnegative range), status. Do not place these columns in `admission`.
> - `medication`: `medication_id` PK, unique name or code as appropriate, description/form/strength fields as needed, active status.
> - `prescription`: `prescription_id` PK, doctor and patient FKs, prescription date, status, notes, created timestamp.
> - `prescription_item`: `prescription_item_id` PK (or justified composite key), prescription and medication FKs, dose, frequency per day, start date, end date, instructions. Require positive frequency and end date >= start date; clarify units for dose. A prescription can have multiple items.
>
> **Views you own:** `v_appointment_schedule` (appointment time, status, patient and doctor display names) and `v_doctor_workload` (doctor, appointment counts by status and/or treatment relationship weekly hours; define grouping clearly). Do not include medical history, SSN, or login secrets in these views.
>
> **Files to deliver:** `database/03_clinical_workflows.sql`, `database/seeds/03_clinical_workflows.sql`, `database/validation/03_clinical_checks.sql`, and the corresponding data dictionary rows. Include validation SQL for invalid date ranges/frequencies and representative joins, filters, grouping, and aggregation. If adding an `admission` table, justify its necessity and keep it separate; otherwise mark it out of first-version scope.
>
> Keep database constraints focused on facts the database can check; implement role authorization and user-facing validation in FastAPI. Use synthetic data only.

### Person 4 prompt — Payments/refunds, reporting integration, database packaging

> You are the database integrator for a student Operating Room Information System. Use MySQL 8.0.16+, InnoDB, `utf8mb4`, and the shared database contract. Coordinate exact table and key names with Persons 1–3. Your job is to own payments/refunds and package all database work into a runnable, documented deliverable; do not rewrite teammates’ tables without agreeing the change with them.
>
> **Tables to create:**
> - `payment`: `payment_id` PK, `appointment_id` nullable FK, `operation_id` nullable FK if direct operation charges are in scope, amount `DECIMAL(10,2)`, currency code or documented fixed currency, payment date, status (`pending`, `paid`, `failed`, `refunded`, `partially_refunded`), method label (no card number/security code), created timestamp. Require positive amount. Add a rule/documentation so a payment must reference its billable appointment or operation; enforce with app logic if MySQL CHECK cannot enforce the cross-column/table rule you choose.
> - `refund`: `refund_id` PK, payment FK, request date, amount `DECIMAL(10,2)`, status (`requested`, `approved`, `rejected`, `completed`), reason, handled-by account FK nullable, completed timestamp. Require positive amount. Document/validate that total completed refunds cannot exceed payment amount; use transaction-safe app logic or a procedure if implemented.
>
> **Views you own:** `v_payment_summary` (payment totals and completed refund totals by payment, with outstanding balance) and `v_department_activity_summary` (daily operation count and reservation count by department/location if the relationships support it). Coordinate with Person 2 on reservation fields. Keep sensitive fields out.
>
> **Integration and reporting:** create `database/00_create_database.sql` (database/schema setup, MySQL settings, and ordered `SOURCE` instructions or clear run order), `database/04_payments_and_reporting.sql`, `database/seeds/00_seed_all.sql` or a documented ordered seed runner, `database/README.md` with exact MySQL CLI/Workbench setup steps, and `database/data_dictionary.csv` by merging everyone’s rows. Provide at least five runnable report queries (they may query views): upcoming operations by date/room; room utilization; doctor workload; appointment status/cancellations; payment/refund summary. Include `database/validation/run_validation.sql` or ordered validation instructions.
>
> **Integration checks:** run every DDL and seed script from a clean MySQL schema; confirm all FK targets exist in order; verify views compile; verify seed scripts can be re-run safely or document that they are one-time; test one invalid insert per major constraint family; record MySQL version and the successful run steps. Resolve naming conflicts with owners rather than silently changing their schema.
>
> Avoid storing card data, plaintext passwords, real patient data, or unrelated hospital modules. Do not claim a view enforces security; FastAPI must still enforce authorization.

## Shared database handoff checklist

- Four named owners and their individual contribution statements
- MySQL DDL and scripts run in dependency order from a clean schema
- Final ERD and relational mapping updated to match the implemented schema
- Full data dictionary, PK/FK/unique/check/index definitions, and explained assumptions
- Synthetic seed data and reproducible setup instructions
- At least five runnable reports/queries and validation examples
- `v_active_doctors`, `v_room_directory`, `v_upcoming_operations`, `v_room_utilization_daily`, `v_appointment_schedule`, `v_doctor_workload`, `v_payment_summary`, `v_department_activity_summary`
- Demonstration that an overlapping active room reservation is rejected safely

## Part B — App work (you and me)

1. Set up FastAPI, SQLAlchemy 2.x, Alembic, MySQL connection settings from environment variables, and a shared Jinja2/Tabler layout.
2. Implement authentication and role checks for the roles the team confirms.
3. Build room/location and doctor/patient management pages.
4. Build operation creation, team assignment, room reservation, and transaction-safe conflict validation.
5. Add appointment, prescription, and payment/refund workflows agreed by the team.
6. Add dashboard/report pages using the database views or equivalent SQLAlchemy queries.
7. Add synthetic demo data, setup instructions, user guide, and an end-to-end demo flow.

Suggested structure:

```text
app/
  main.py
  db.py
  models/
  schemas/
  routers/
  services/
  templates/
  static/
database/
  00_create_database.sql
  01_core_and_rooms.sql
  02_operations_and_scheduling.sql
  03_clinical_workflows.sql
  04_payments_and_reporting.sql
  seeds/
  validation/
alembic/
README.md
```

## Where queries should live

Queries can live in MySQL as views or stored procedures, and reports can be delivered as `.sql` files. Normal create/read/update/delete operations and user-specific filtering should generally use SQLAlchemy in Python. Use views for stable reporting joins and aggregations. Use a stored procedure for room booking only if the team implements and tests the row-locking conflict check there; otherwise keep the lock/check/insert sequence in one SQLAlchemy transaction. Keep authorization in FastAPI and integrity rules in MySQL constraints where possible.

## Phase 2 completion checklist

- Agreed operating-room scope and roles
- Reconciled ERD and relational mapping
- MySQL schema, constraints, views, indexes, and data dictionary
- Setup scripts and synthetic seed data run successfully
- FastAPI app with role-aware screens and core room/operation/reservation flow
- At least five SQL reports/queries
- Validation examples for invalid input and conflicting reservations
- README/setup guide, user guide, demo, and individual contribution statements
