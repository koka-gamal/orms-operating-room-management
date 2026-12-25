from datetime import date, datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from ..db import get_db
from ..dependencies import (ADMIN_ROLES, APP_NAME, STAFF_ROLES, local_datetime, own_doctor_id, page, require_roles, templates)
from ..models import (Appointment, ContactRequest, Department, DepartmentLocation, Doctor, Medication, Operation, OperationTeam, Patient, Payment, Prescription, PrescriptionItem, Refund, Room, RoomReservation, TreatmentRelationship, UserAccount, Admission)
from ..security import verify_password, hash_password

router = APIRouter()

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="member_5_admin/login.html",
        context={"app_name": APP_NAME, "error": request.query_params.get("error")},
    )

@router.post("/login")
def login(
    request: Request,
    email: str = Form(),
    password: str = Form(),
    db: Session = Depends(get_db),
):
    user = db.scalar(select(UserAccount).where(UserAccount.email == email.strip().lower()))
    if not user or user.status != "active" or not verify_password(password, user.password_hash):
        return RedirectResponse("/login?error=Email%20or%20password%20was%20not%20accepted", status_code=303)
    request.session.clear()
    request.session["user_id"] = user.user_id
    return RedirectResponse("/", status_code=303)

@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)

@router.get("/", response_class=HTMLResponse)
def dashboard(
    request: Request,
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    stats = {
        "rooms": db.scalar(select(func.count()).select_from(Room)) or 0,
        "patients": db.scalar(select(func.count()).select_from(Patient)) or 0,
        "doctors": db.scalar(select(func.count()).select_from(Doctor)) or 0,
        "upcoming": db.scalar(
            select(func.count()).select_from(Operation).where(
                Operation.status == "planned", Operation.planned_start >= datetime.now()
            )
        ) or 0,
    }
    operation_query = (
        select(Operation, Patient, Doctor, Room)
        .join(Patient, Patient.patient_id == Operation.patient_id)
        .join(Doctor, Doctor.doctor_id == Operation.lead_doctor_id)
        .outerjoin(RoomReservation, RoomReservation.operation_id == Operation.operation_id)
        .outerjoin(Room, Room.room_id == RoomReservation.room_id)
        .order_by(Operation.planned_start)
        .limit(8)
    )
    if user.role == "doctor":
        operation_query = operation_query.where(Operation.lead_doctor_id == own_doctor_id(db, user))
    operations = db.execute(operation_query).all()
    return page(request, "member_5_admin/dashboard.html", user, stats=stats, operations=operations)

@router.get("/people", response_class=HTMLResponse)
def people_page(
    request: Request,
    user: UserAccount = Depends(require_roles("admin", "nurse", "staff")),
    db: Session = Depends(get_db),
):
    patients = db.execute(select(Patient).order_by(Patient.name)).scalars().all()
    doctors = db.execute(
        select(Doctor, UserAccount)
        .join(UserAccount, UserAccount.user_id == Doctor.user_id)
        .order_by(Doctor.name)
    ).all()
    departments = db.execute(select(Department).where(Department.status == "active").order_by(Department.name)).scalars().all()
    return page(request, "member_5_admin/people.html", user, patients=patients, doctors=doctors, departments=departments, error=request.query_params.get("error"))

@router.post("/accounts/staff")
def create_staff_account(
    full_name: str = Form(min_length=2, max_length=160),
    email: str = Form(max_length=254),
    password: str = Form(min_length=12, max_length=200),
    role: str = Form(pattern="^(nurse|staff)$"),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*ADMIN_ROLES)),
):
    db.add(UserAccount(email=email.strip().lower(), password_hash=hash_password(password), role=role, status="active", full_name=full_name.strip()))
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/people?error=Could%20not%20add%20account%3B%20check%20that%20email%20is%20unique", status_code=303)
    return RedirectResponse("/people", status_code=303)

@router.get("/reports", response_class=HTMLResponse)
def reports_page(
    request: Request,
    user: UserAccount = Depends(require_roles("admin", "nurse", "staff")),
    db: Session = Depends(get_db),
):
    upcoming = db.execute(text("""
        SELECT operation_id, procedure_name, planned_start, planned_end,
               patient_number, patient_name, lead_doctor_name, room_number, reservation_status
        FROM v_upcoming_operations ORDER BY planned_start
    """)).all()
    workload = db.execute(text("""
        SELECT doctor_name, scheduled_appointments, completed_appointments,
               cancelled_appointments, relationship_weekly_hours
        FROM v_doctor_workload ORDER BY doctor_name
    """)).all()
    payment_summary = db.execute(text("""
        SELECT payment_status, currency, COUNT(*) AS payment_count,
               SUM(amount) AS gross_amount, SUM(completed_refund_amount) AS refunds,
               SUM(remaining_amount) AS balance
        FROM v_payment_summary GROUP BY payment_status, currency
        ORDER BY payment_status, currency
    """)).all()
    appointment_summary = db.execute(text("""
        SELECT appointment_status, COUNT(*) AS appointment_count
        FROM v_appointment_schedule GROUP BY appointment_status ORDER BY appointment_status
    """)).all()
    room_usage = db.execute(text("""
        SELECT reservation_date, room_number, reservation_count, reserved_minutes
        FROM v_room_utilization_daily ORDER BY reservation_date DESC, room_number
    """)).all()
    return page(request, "member_5_admin/reports.html", user, upcoming=upcoming, workload=workload, payment_summary=payment_summary, appointment_summary=appointment_summary, room_usage=room_usage)

@router.get("/health")
def health():
    return {"status": "ok", "service": "orms"}
