# ORMS — Operating Room Management System

FastAPI application for the Operating Rooms department, using SQLAlchemy 2.x, MySQL, Jinja2, and a Tabler dashboard layout.

## Requirements

- Python 3.11 or newer
- MySQL 8.0.16 or newer

## Start locally

1. In MySQL Workbench, run `database/00_create_database.sql` once as an account with permission to create the schema. Configure the app’s MySQL account in `.env` with privileges on `orms`.
2. Install the Python packages:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`; set `DATABASE_URL` and replace `SESSION_SECRET_KEY` with a long random value.
4. Apply the SQL schema files and synthetic demo data, then create the first app administrator:

   ```powershell
   .\.venv\Scripts\python.exe -m scripts.init_db
   .\.venv\Scripts\python.exe -m scripts.create_admin
   ```

   `init_db` applies the canonical files in `database/` in dependency order and loads the synthetic demo rows. The SQL files define the database; `app/models.py` maps Python classes to those tables.

5. Start the app from the project root:

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```

6. Open `http://127.0.0.1:8000/login` and sign in with the admin credentials you created.

## Implemented workflows

- Signed session login with Argon2 password hashes and role-gated pages/actions
- Dashboard, room directory, people directory, and administrator catalog setup
- Department, department location, room, patient, doctor/account, and medication creation
- Operation scheduling and room reservation in one transaction, with a room row lock and overlapping-reservation check
- Operation and appointment cancellation
- Appointment booking
- Prescription and prescription-item entry
- Simulated payments, refund requests, administrator refund resolution
- Report pages for upcoming operations, doctor appointment workload, payment totals by status, and appointment totals by status

The report page reads the MySQL views created by the SQL files. Additional report queries are in `database/reports/` for running directly in Workbench.

The app uses synthetic data for coursework. It does not store payment card details. The app uses the computer’s local wall-clock values in MySQL `DATETIME` fields; agree on one timezone for team demos.

## Roles

- `admin`: all pages, catalog/profile setup, and refund decisions
- `doctor`: staff workflows and prescription entry
- `nurse` / `staff`: operations, appointments, payments, and reports
- `patient`: account role exists in the schema; patient-facing pages are not implemented yet

## Notes

- SQLAlchemy models are in `app/models.py`; route handlers are in `app/main.py`.
- `database/` is the canonical schema, seed, view, and report source. The web app does not create tables at startup.
- The Tabler CSS is loaded from a pinned CDN URL in `app/templates/base.html` and `app/templates/login.html`.
- Authentication is suitable for a local class project. Before any public deployment, add HTTPS-only cookies, CSRF protection for form posts, and tighter per-doctor/per-patient record authorization.
