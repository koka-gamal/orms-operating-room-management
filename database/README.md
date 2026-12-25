# Database layout

The database deliverables follow the five original member assignments. MySQL is the canonical database. This folder contains the database schema, seed data, views, reports, validation queries, and data dictionary; application code is maintained separately.

## Setup

1. Run `00_create_database.sql` once in MySQL Workbench using an account allowed to create the schema.
2. Set `DATABASE_URL` in the project-root `.env` to a MySQL account with access to `orms`.
3. From the project root, apply the ordered schema, views, and synthetic sample data:

   ```powershell
   .\.venv\Scripts\python.exe -m scripts.init_db
   ```

4. Create the first administrator and start FastAPI using the root README.

The initializer runs the member schema and seed files in foreign-key dependency order, then loads each member’s report SQL. Re-running it is intended to be safe: tables are created if absent, views are replaced, and seed rows use repeatable IDs/upserts.

If upgrading a database created before patient vitals were added, run `migrations/001_add_patient_vitals.sql` once in Workbench before rerunning the initializer. `CREATE TABLE IF NOT EXISTS` does not add columns to an existing table. Do not run this migration twice; MySQL will report that the columns already exist.

## Member deliverables

| Member | Main schema and sample data | Reports/views |
| --- | --- | --- |
| 1 — Database and patients | `members/member_1_patients_admissions.sql`, `seeds/members/member_1_patients_admissions.sql` | Admission history and admitted-patient summary |
| 2 — Doctors and medical management | `members/member_2_doctors_department.sql`, `members/member_2_treatment_prescriptions.sql`, matching seed files | Doctor workload, prescription history, `v_doctor_workload` |
| 3 — Operating rooms and scheduling | `members/member_3_operating_rooms_scheduling.sql`, matching seed file | Room availability and utilization, `v_upcoming_operations`, `v_room_directory`, `v_room_utilization_daily` |
| 4 — Appointments and payments | `members/member_4_appointments_payments.sql`, matching seed file | Revenue/refunds and cancelled appointments, `v_payment_summary`, `v_appointment_schedule` |
| 5 — Authentication and admin | `members/member_5_auth_admin.sql`, matching seed file | Account and department activity, `v_active_doctors`, `v_department_activity_summary` |

Member 5’s account tables are created first because doctor records reference user accounts. Member 2’s department and doctor tables precede Member 1 admissions and Member 2 treatment records, which reference them. Rooms and operations precede reservations; appointments precede payment/refund dependencies.

## Using views and report queries

Views are saved SELECT statements in MySQL. For example, run `SELECT * FROM v_upcoming_operations;` in Workbench or query the view through SQLAlchemy. They provide reusable joins and summaries without duplicating the underlying records. Report `.sql` files contain the view definitions and example SELECT statements; the application also reads several views for its reports page.

## Validation and reference

- `validation/run_validation.sql` contains manual data integrity and scheduling checks.
- `data_dictionary.csv` documents columns, types, keys, nullability, and meaning.
- All sample records are synthetic. Payment data stores a simulated method label only, never card details.
- Room reservations use a transaction that locks the selected room, checks overlapping intervals, and inserts only if the room is free. Every application path that creates a reservation must follow this pattern.
