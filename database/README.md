# MySQL database setup

These SQL files define the class project schema. The Python app maps to these tables through `app/models.py`.

## Run the schema

1. In MySQL Workbench, connect to your MySQL 8.0.16+ server.
2. Open and run `00_create_database.sql` once as an account that can create a database. This creates/selects the `orms` schema.
3. Copy `.env.example` to `.env` in the project root and set `DATABASE_URL` to a MySQL account that has privileges on `orms`.
4. From the project root run:

   ```powershell
   .\.venv\Scripts\python.exe -m scripts.init_db
   ```

   This runs `01_core_and_rooms.sql`, `02_operations_and_scheduling.sql`, `03_clinical_workflows.sql`, `04_payments_and_reporting.sql`, then `seeds/seed_demo.sql`. It does not run the database-creation file because the connection URL must already point to an existing schema.
5. Create the app administrator and start the web app using the root README.

All DDL uses `CREATE TABLE IF NOT EXISTS` and views use `CREATE OR REPLACE VIEW`, so rerunning setup preserves existing records. Seed rows use fixed IDs and upserts to make them repeatable. For a clean reset, remove and recreate the `orms` schema manually in Workbench, then rerun setup.

## What each file provides

| File | Purpose |
| --- | --- |
| `00_create_database.sql` | Creates/selects the `orms` schema. |
| `01_core_and_rooms.sql` | Accounts, patients, doctors, departments, locations, rooms, keys, and directory views. |
| `02_operations_and_scheduling.sql` | Operations, team assignments, reservations, and scheduling views. The app serializes reservations by locking the room row before checking overlapping time ranges. |
| `03_clinical_workflows.sql` | Appointments, treatment relationships, medications, prescriptions/items, and clinical views. |
| `04_payments_and_reporting.sql` | Payments, refunds, contact requests, and billing/activity views. |
| `seeds/seed_demo.sql` | Synthetic OR room, patient, doctor, operation, appointment, prescription, and payment rows. |
| `reports/*.sql` | Six join, filtering, grouping, and aggregation reports. |
| `validation/run_validation.sql` | Integrity checks and expected overlap/adjacent interval results. |
| `data_dictionary.csv` | Column names, types, keys, nullability, and meaning. |

## Demo sign-in

The SQL seed includes the synthetic doctor account `dr.demo@example.test` with password `DemoDoctor!2026`. Create an administrator with `scripts.create_admin`; the admin can add other doctors, nurses, and staff. Change or remove the demo doctor account before using any non-demo environment.

## View usage

Views are stored SELECT queries in MySQL. You can run `SELECT * FROM v_upcoming_operations;` or query the report views from the app. Views do not copy patient rows into a second table. They simplify shared joins and summaries; normal updates remain on the base tables.

## Scheduling integrity

MySQL does not provide a native exclusion constraint for arbitrary overlapping time ranges. Every application reservation writer must use the same transaction pattern: lock the chosen `room` row with `SELECT ... FOR UPDATE`, check active reservations using `existing.start_time < requested_end AND existing.end_time > requested_start`, then insert before committing. The room row lock makes concurrent requests for the same room serialize. The app implements this pattern in `app/main.py`.

## Notes

- Dates/times in this class project use the machine’s local timezone in MySQL `DATETIME` fields; the team must use the same timezone in the demo.
- `payment` stores only a simulated method label. It must not store card numbers, security codes, or bank credentials.
- All seed people are synthetic.
