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
- `database/reports/member_5_admin/02_department_activity.sql` — creates `v_department_activity_summary` and summarizes linked doctors, patients, operations, and appointments by department.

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
