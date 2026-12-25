# ORMS — Operating Room Management System

A FastAPI web app for the Operating Rooms department. It uses MySQL, SQLAlchemy 2.x, Jinja templates, and the Tabler dashboard style. The code and database deliverables are organized around the five original member assignments.

## Requirements

- Python 3.11 or newer
- MySQL 8.0.16 or newer

## Run locally

1. Run `database/00_create_database.sql` once in MySQL Workbench using an account allowed to create the `orms` schema.
2. Create the environment and install packages:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`. Set `DATABASE_URL` to your MySQL connection and replace `SESSION_SECRET_KEY` with a long random value.
4. Initialize the ordered schema, views, and synthetic sample data, then create an app administrator:

   ```powershell
   .\.venv\Scripts\python.exe -m scripts.init_db
   .\.venv\Scripts\python.exe -m scripts.create_admin
   ```

5. Start the app from the project root:

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```

6. Open `http://127.0.0.1:8000/login` and use the administrator credentials created in step 4.

See [database/README.md](database/README.md) for schema order, member SQL files, views, and report details.

## Project structure

| Path | Assignment / responsibility |
| --- | --- |
| `app/member1_database_patients/` | Patient profiles, vitals, admissions, and patient routes |
| `app/member2_doctors_medical/` | Doctors, departments, locations, treatment relationships, medications, prescriptions, and routes |
| `app/member3_operating_rooms/` | Rooms, operations, team assignments, reservations, and routes |
| `app/member4_appointments_payments/` | Appointments, payments, refunds, and routes |
| `app/member5_auth_admin/` | User accounts, login, role checks, admin dashboard, and reports routes |
| `app/models.py` | Imports the member model classes for shared application use |
| `app/dependencies.py` | Shared login/role dependencies and template helpers |
| `app/main.py` | FastAPI app setup and member router registration |
| `app/templates/member_*/` | HTML templates grouped by member assignment |
| `database/members/` | Canonical table definitions grouped by assignment |
| `database/seeds/members/` | Synthetic sample data grouped by assignment |
| `database/reports/member_*/` | Member report queries and MySQL views |

## Current workflows

- Session login with Argon2 password hashes and role-gated staff pages
- Patient directory, vitals, admission records, and discharge action
- Doctor directory filtered by specialty and department location
- Patient–doctor treatment relationships and weekly hours
- Department/location and medication catalog management
- Operating room directory, operation scheduling, and room reservations
- Appointment booking/cancellation, simulated payment, and refund handling
- Prescription entry and reports page backed by MySQL views

The project uses synthetic data. Payment records do not store card numbers or security codes. `database/` is the canonical schema and report source; the app does not create or migrate tables at startup.

## Roles and scope

- `admin`: staff account, doctor, department, catalog, and refund administration
- `doctor`: staff pages and prescription entry limited to their own doctor profile
- `nurse` / `staff`: patient, admission, scheduling, appointment, payment, and report workflows
- `patient`: the account role is defined in the schema; patient self-registration and patient-facing profile pages are not yet implemented

This is a local coursework app. Before public deployment, add HTTPS-only cookies, CSRF protection for form posts, and stricter patient-record authorization. Agree on one local timezone for demo data stored in MySQL `DATETIME` columns.
