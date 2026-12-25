import os
from datetime import date, datetime
from decimal import Decimal

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, literal_column, select
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware
from starlette.templating import Jinja2Templates

from .db import get_db
from .models import (
    Appointment,
    Department,
    DepartmentLocation,
    Doctor,
    Medication,
    Operation,
    OperationTeam,
    Patient,
    Payment,
    Prescription,
    PrescriptionItem,
    Refund,
    Room,
    RoomReservation,
    UserAccount,
)
from .security import hash_password, verify_password

APP_NAME = os.getenv("APP_NAME", "ORMS | Operating Room Management")
SECRET_KEY = os.getenv("SESSION_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SESSION_SECRET_KEY is missing. Set a private value in .env.")

app = FastAPI(title=APP_NAME)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="lax", https_only=False)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
STAFF_ROLES = ("admin", "doctor", "nurse", "staff")
ADMIN_ROLES = ("admin",)


@app.exception_handler(HTTPException)
async def auth_error_page(request: Request, exc: HTTPException):
    if exc.status_code == 401:
        return RedirectResponse("/login", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="error.html",
        context={"app_name": APP_NAME, "status_code": exc.status_code, "message": exc.detail},
        status_code=exc.status_code,
    )


def require_user(request: Request, db: Session = Depends(get_db)) -> UserAccount:
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Sign in required")
    user = db.get(UserAccount, user_id)
    if not user or user.status != "active":
        request.session.clear()
        raise HTTPException(status_code=401, detail="Account is unavailable")
    return user


def require_roles(*roles: str):
    def dependency(user: UserAccount = Depends(require_user)) -> UserAccount:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="You do not have permission to open this page")
        return user

    return dependency


def page(request: Request, template: str, user: UserAccount, **context):
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={"app_name": APP_NAME, "current_user": user, **context},
    )


def local_datetime(value: str) -> datetime:
    # MySQL DATETIME has no timezone. Treat entered browser values as the configured local time.
    return datetime.fromisoformat(value)


def own_doctor_id(db: Session, user: UserAccount) -> int | None:
    doctor = db.scalar(select(Doctor.doctor_id).where(Doctor.user_id == user.user_id))
    return doctor


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"app_name": APP_NAME, "error": request.query_params.get("error")},
    )


@app.post("/login")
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


@app.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


@app.get("/", response_class=HTMLResponse)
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
    return page(request, "dashboard.html", user, stats=stats, operations=operations)


@app.get("/rooms", response_class=HTMLResponse)
def rooms_page(
    request: Request,
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    rooms = db.execute(
        select(Room, Department, DepartmentLocation)
        .join(Department, Department.department_id == Room.department_id)
        .join(
            DepartmentLocation,
            (DepartmentLocation.department_id == Room.department_id)
            & (DepartmentLocation.location_no == Room.location_no),
        )
        .order_by(Department.name, DepartmentLocation.location_name, Room.room_number)
    ).all()
    locations = db.execute(
        select(DepartmentLocation, Department)
        .join(Department, Department.department_id == DepartmentLocation.department_id)
        .where(Department.status == "active", DepartmentLocation.is_active.is_(True))
        .order_by(Department.name, DepartmentLocation.location_name)
    ).all()
    return page(
        request,
        "rooms.html",
        user,
        rooms=rooms,
        locations=locations,
        error=request.query_params.get("error"),
        success=request.query_params.get("success"),
    )


@app.get("/people", response_class=HTMLResponse)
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
    return page(request, "people.html", user, patients=patients, doctors=doctors, departments=departments, error=request.query_params.get("error"))


@app.post("/people/patients")
def create_patient(
    patient_number: str = Form(min_length=2, max_length=40),
    name: str = Form(min_length=2, max_length=160),
    email: str = Form(default="", max_length=254),
    phone: str = Form(default="", max_length=40),
    birth_date: date | None = Form(default=None),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*ADMIN_ROLES)),
):
    db.add(Patient(patient_number=patient_number.strip(), name=name.strip(), email=email.strip().lower() or None, phone=phone.strip() or None, birth_date=birth_date, status="active"))
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/people?error=Could%20not%20add%20patient%3B%20check%20the%20patient%20number", status_code=303)
    return RedirectResponse("/people", status_code=303)


@app.post("/people/doctors")
def create_doctor(
    name: str = Form(min_length=2, max_length=160),
    email: str = Form(max_length=254),
    password: str = Form(min_length=12, max_length=200),
    specialty: str = Form(min_length=2, max_length=120),
    degree: str = Form(default="", max_length=120),
    department_id: int | None = Form(default=None),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*ADMIN_ROLES)),
):
    account = UserAccount(email=email.strip().lower(), password_hash=hash_password(password), role="doctor", status="active", full_name=name.strip())
    db.add(account)
    try:
        db.flush()
        db.add(Doctor(user_id=account.user_id, name=name.strip(), specialty=specialty.strip(), degree=degree.strip() or None, department_id=department_id, status="active"))
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/people?error=Could%20not%20add%20doctor%3B%20check%20that%20email%20is%20unique", status_code=303)
    return RedirectResponse("/people", status_code=303)


@app.post("/accounts/staff")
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


@app.post("/departments")
def create_department(
    name: str = Form(min_length=2, max_length=120),
    code: str = Form(min_length=2, max_length=32),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*ADMIN_ROLES)),
):
    db.add(Department(name=name.strip(), code=code.strip().upper(), status="active"))
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/catalog?error=Department%20name%20and%20code%20must%20be%20unique", status_code=303)
    return RedirectResponse("/catalog", status_code=303)


@app.post("/locations")
def create_location(
    department_id: int = Form(),
    location_no: int = Form(ge=1),
    location_name: str = Form(min_length=2, max_length=120),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*ADMIN_ROLES)),
):
    db.add(DepartmentLocation(department_id=department_id, location_no=location_no, location_name=location_name.strip(), is_active=True))
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/catalog?error=Could%20not%20add%20location%3B%20check%20its%20number", status_code=303)
    return RedirectResponse("/catalog", status_code=303)


@app.get("/catalog", response_class=HTMLResponse)
def catalog_page(
    request: Request,
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    departments = db.execute(select(Department).order_by(Department.name)).scalars().all()
    locations = db.execute(select(DepartmentLocation, Department).join(Department, Department.department_id == DepartmentLocation.department_id).order_by(Department.name, DepartmentLocation.location_no)).all()
    medications = db.execute(select(Medication).order_by(Medication.name)).scalars().all()
    return page(request, "catalog.html", user, departments=departments, locations=locations, medications=medications, error=request.query_params.get("error"))


@app.post("/medications")
def create_medication(
    name: str = Form(min_length=2, max_length=160),
    strength: str = Form(default="", max_length=80),
    description: str = Form(default="", max_length=300),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*ADMIN_ROLES)),
):
    db.add(Medication(name=name.strip(), strength=strength.strip() or None, description=description.strip() or None, is_active=True))
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/catalog?error=Medication%20name%20must%20be%20unique", status_code=303)
    return RedirectResponse("/catalog", status_code=303)


@app.post("/rooms")
def create_room(
    department_id: int = Form(),
    location_no: int = Form(),
    room_number: str = Form(min_length=1, max_length=32),
    suitability: str = Form(min_length=1, max_length=80),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*ADMIN_ROLES)),
):
    room = Room(
        department_id=department_id,
        location_no=location_no,
        room_number=room_number.strip(),
        suitability=suitability.strip(),
        status="available",
    )
    db.add(room)
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/rooms?error=Could%20not%20add%20room%3B%20check%20that%20the%20room%20number%20is%20unique", status_code=303)
    return RedirectResponse("/rooms?success=Room%20added", status_code=303)


@app.get("/operations", response_class=HTMLResponse)
def operations_page(
    request: Request,
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    operation_query = (
        select(Operation, Patient, Doctor, Room, RoomReservation)
        .join(Patient, Patient.patient_id == Operation.patient_id)
        .join(Doctor, Doctor.doctor_id == Operation.lead_doctor_id)
        .outerjoin(RoomReservation, RoomReservation.operation_id == Operation.operation_id)
        .outerjoin(Room, Room.room_id == RoomReservation.room_id)
        .order_by(Operation.planned_start.desc())
    )
    if user.role == "doctor":
        operation_query = operation_query.where(Operation.lead_doctor_id == own_doctor_id(db, user))
    operations = db.execute(operation_query).all()
    patients = db.execute(select(Patient).where(Patient.status == "active").order_by(Patient.name)).scalars().all()
    doctors_query = select(Doctor).where(Doctor.status == "active").order_by(Doctor.name)
    if user.role == "doctor":
        doctors_query = doctors_query.where(Doctor.user_id == user.user_id)
    doctors = db.execute(doctors_query).scalars().all()
    rooms = db.execute(select(Room).where(Room.status == "available").order_by(Room.room_number)).scalars().all()
    return page(
        request,
        "operations.html",
        user,
        operations=operations,
        patients=patients,
        doctors=doctors,
        rooms=rooms,
        error=request.query_params.get("error"),
    )


@app.post("/operations")
def create_operation(
    patient_id: int = Form(),
    lead_doctor_id: int = Form(),
    room_id: int = Form(),
    procedure_name: str = Form(min_length=2, max_length=180),
    planned_start: str = Form(),
    planned_end: str = Form(),
    db: Session = Depends(get_db),
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
):
    try:
        if user.role == "doctor" and own_doctor_id(db, user) != lead_doctor_id:
            return RedirectResponse("/operations?error=Doctors%20can%20only%20schedule%20under%20their%20own%20profile", status_code=303)
        start, end = local_datetime(planned_start), local_datetime(planned_end)
        if end <= start:
            return RedirectResponse("/operations?error=End%20time%20must%20be%20after%20start%20time", status_code=303)
        room = db.execute(select(Room).where(Room.room_id == room_id).with_for_update()).scalar_one_or_none()
        if room is None or room.status != "available":
            return RedirectResponse("/operations?error=Room%20is%20not%20available", status_code=303)
        conflict = db.scalar(
            select(RoomReservation.reservation_id).where(
                RoomReservation.room_id == room_id,
                RoomReservation.status.in_(["reserved", "confirmed"]),
                RoomReservation.start_time < end,
                RoomReservation.end_time > start,
            ).limit(1)
        )
        if conflict:
            return RedirectResponse("/operations?error=That%20room%20already%20has%20an%20overlapping%20reservation", status_code=303)
        operation = Operation(
            patient_id=patient_id,
            lead_doctor_id=lead_doctor_id,
            procedure_name=procedure_name.strip(),
            planned_start=start,
            planned_end=end,
            status="planned",
        )
        db.add(operation)
        db.flush()
        db.add(OperationTeam(operation_id=operation.operation_id, doctor_id=lead_doctor_id, team_role="Lead surgeon"))
        db.add(RoomReservation(room_id=room_id, operation_id=operation.operation_id, start_time=start, end_time=end, status="reserved"))
        db.commit()
    except (ValueError, TypeError):
        db.rollback()
        return RedirectResponse("/operations?error=Please%20enter%20valid%20date%20and%20time%20values", status_code=303)
    except Exception:
        db.rollback()
        raise
    return RedirectResponse("/operations", status_code=303)


@app.post("/operations/{operation_id}/cancel")
def cancel_operation(
    operation_id: int,
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
):
    operation = db.get(Operation, operation_id)
    if operation and operation.status in ("planned", "in_progress"):
        operation.status = "cancelled"
        reservation = db.scalar(select(RoomReservation).where(RoomReservation.operation_id == operation_id))
        if reservation and reservation.status in ("reserved", "confirmed"):
            reservation.status = "cancelled"
        db.commit()
    return RedirectResponse("/operations", status_code=303)


@app.get("/appointments", response_class=HTMLResponse)
def appointments_page(
    request: Request,
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    appointment_query = (
        select(Appointment, Patient, Doctor)
        .join(Patient, Patient.patient_id == Appointment.patient_id)
        .join(Doctor, Doctor.doctor_id == Appointment.doctor_id)
        .order_by(Appointment.date_time.desc())
    )
    if user.role == "doctor":
        appointment_query = appointment_query.where(Appointment.doctor_id == own_doctor_id(db, user))
    appointments = db.execute(appointment_query).all()
    patients = db.execute(select(Patient).where(Patient.status == "active").order_by(Patient.name)).scalars().all()
    doctors = db.execute(select(Doctor).where(Doctor.status == "active").order_by(Doctor.name)).scalars().all()
    if user.role == "doctor":
        doctors = db.execute(select(Doctor).where(Doctor.user_id == user.user_id, Doctor.status == "active")).scalars().all()
    return page(request, "appointments.html", user, appointments=appointments, patients=patients, doctors=doctors, error=request.query_params.get("error"))


@app.post("/appointments")
def create_appointment(
    patient_id: int = Form(),
    doctor_id: int = Form(),
    date_time: str = Form(),
    db: Session = Depends(get_db),
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
):
    try:
        if user.role == "doctor" and own_doctor_id(db, user) != doctor_id:
            return RedirectResponse("/appointments?error=Doctors%20can%20only%20book%20under%20their%20own%20profile", status_code=303)
        when = local_datetime(date_time)
        db.add(Appointment(patient_id=patient_id, doctor_id=doctor_id, date_time=when, status="scheduled"))
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/appointments?error=Could%20not%20save%20appointment", status_code=303)
    return RedirectResponse("/appointments", status_code=303)


@app.post("/appointments/{appointment_id}/cancel")
def cancel_appointment(
    appointment_id: int,
    reason: str = Form(default=""),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
):
    appointment = db.get(Appointment, appointment_id)
    if appointment and appointment.status == "scheduled":
        appointment.status = "cancelled"
        appointment.cancelled_at = datetime.now()
        appointment.cancellation_reason = reason[:300] or None
        db.commit()
    return RedirectResponse("/appointments", status_code=303)


@app.get("/prescriptions", response_class=HTMLResponse)
def prescriptions_page(
    request: Request,
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(Prescription, Patient, Doctor)
        .join(Patient, Patient.patient_id == Prescription.patient_id)
        .join(Doctor, Doctor.doctor_id == Prescription.doctor_id)
        .order_by(Prescription.prescription_date.desc(), Prescription.prescription_id.desc())
    ).all()
    if user.role == "doctor":
        rows = db.execute(
            select(Prescription, Patient, Doctor)
            .join(Patient, Patient.patient_id == Prescription.patient_id)
            .join(Doctor, Doctor.doctor_id == Prescription.doctor_id)
            .where(Prescription.doctor_id == own_doctor_id(db, user))
            .order_by(Prescription.prescription_date.desc(), Prescription.prescription_id.desc())
        ).all()
    patients = db.execute(select(Patient).where(Patient.status == "active").order_by(Patient.name)).scalars().all()
    doctors = db.execute(select(Doctor).where(Doctor.status == "active").order_by(Doctor.name)).scalars().all()
    meds = db.execute(select(Medication).where(Medication.is_active.is_(True)).order_by(Medication.name)).scalars().all()
    items = db.execute(
        select(PrescriptionItem, Medication).join(Medication, Medication.medication_id == PrescriptionItem.medication_id)
    ).all()
    item_map: dict[int, list] = {}
    for item, medication in items:
        item_map.setdefault(item.prescription_id, []).append((item, medication))
    return page(request, "prescriptions.html", user, rows=rows, patients=patients, doctors=doctors, meds=meds, item_map=item_map, error=request.query_params.get("error"))


@app.post("/prescriptions")
def create_prescription(
    patient_id: int = Form(),
    doctor_id: int = Form(),
    medication_id: int = Form(),
    dose: str = Form(min_length=1, max_length=80),
    frequency_per_day: int = Form(ge=1, le=24),
    start_date: date = Form(),
    end_date: date | None = Form(default=None),
    instructions: str = Form(default=""),
    db: Session = Depends(get_db),
    user: UserAccount = Depends(require_roles("admin", "doctor")),
):
    if user.role == "doctor":
        own_doctor = db.scalar(select(Doctor).where(Doctor.user_id == user.user_id))
        if not own_doctor or own_doctor.doctor_id != doctor_id:
            return RedirectResponse("/prescriptions?error=Doctors%20can%20only%20prescribe%20under%20their%20own%20profile", status_code=303)
    if end_date and end_date < start_date:
        return RedirectResponse("/prescriptions?error=End%20date%20must%20not%20be%20before%20start%20date", status_code=303)
    prescription = Prescription(patient_id=patient_id, doctor_id=doctor_id, prescription_date=date.today(), status="active")
    db.add(prescription)
    try:
        db.flush()
        db.add(PrescriptionItem(prescription_id=prescription.prescription_id, medication_id=medication_id, dose=dose.strip(), frequency_per_day=frequency_per_day, start_date=start_date, end_date=end_date, instructions=instructions.strip() or None))
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/prescriptions?error=Could%20not%20save%20prescription", status_code=303)
    return RedirectResponse("/prescriptions", status_code=303)


@app.get("/payments", response_class=HTMLResponse)
def payments_page(
    request: Request,
    user: UserAccount = Depends(require_roles("admin", "staff")),
    db: Session = Depends(get_db),
):
    payments = db.execute(select(Payment).order_by(Payment.created_at.desc(), Payment.payment_id.desc())).scalars().all()
    refunds = db.execute(select(Refund).order_by(Refund.request_date.desc())).scalars().all()
    appointments = db.execute(select(Appointment).order_by(Appointment.date_time.desc()).limit(100)).scalars().all()
    operations = db.execute(select(Operation).order_by(Operation.planned_start.desc()).limit(100)).scalars().all()
    return page(request, "payments.html", user, payments=payments, refunds=refunds, appointments=appointments, operations=operations, error=request.query_params.get("error"))


@app.post("/payments")
def create_payment(
    amount: Decimal = Form(gt=0),
    appointment_id: int | None = Form(default=None),
    operation_id: int | None = Form(default=None),
    method_label: str = Form(default="", max_length=40),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles("admin", "staff")),
):
    if bool(appointment_id) == bool(operation_id):
        return RedirectResponse("/payments?error=Choose%20exactly%20one%20appointment%20or%20operation", status_code=303)
    db.add(Payment(appointment_id=appointment_id or None, operation_id=operation_id or None, amount=amount, currency="USD", status="paid", payment_date=datetime.now(), method_label=method_label.strip() or None))
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/payments?error=Could%20not%20save%20payment", status_code=303)
    return RedirectResponse("/payments", status_code=303)


@app.post("/payments/{payment_id}/refund")
def create_refund(
    payment_id: int,
    amount: Decimal = Form(gt=0),
    reason: str = Form(default="", max_length=300),
    db: Session = Depends(get_db),
    user: UserAccount = Depends(require_roles("admin", "staff")),
):
    payment = db.execute(select(Payment).where(Payment.payment_id == payment_id).with_for_update()).scalar_one_or_none()
    if not payment or payment.status not in ("paid", "partially_refunded"):
        return RedirectResponse("/payments?error=Payment%20is%20not%20refundable", status_code=303)
    already = db.scalar(
        select(func.coalesce(func.sum(Refund.amount), 0)).where(
            Refund.payment_id == payment_id, Refund.status.in_(["requested", "approved", "completed"])
        )
    ) or Decimal("0")
    if amount <= 0 or already + amount > payment.amount:
        db.rollback()
        return RedirectResponse("/payments?error=Refund%20amount%20exceeds%20remaining%20balance", status_code=303)
    db.add(Refund(payment_id=payment_id, amount=amount, status="requested", reason=reason.strip() or None, handled_by_user_id=user.user_id))
    db.commit()
    return RedirectResponse("/payments", status_code=303)


@app.post("/refunds/{refund_id}/resolve")
def resolve_refund(
    refund_id: int,
    decision: str = Form(pattern="^(approved|rejected|completed)$"),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles("admin")),
):
    refund = db.get(Refund, refund_id)
    if refund and refund.status in ("requested", "approved"):
        refund.status = decision
        if decision == "completed":
            refund.completed_at = datetime.now()
            payment = db.get(Payment, refund.payment_id)
            completed = db.scalar(select(func.coalesce(func.sum(Refund.amount), 0)).where(Refund.payment_id == refund.payment_id, Refund.status == "completed")) or Decimal("0")
            if payment:
                payment.status = "refunded" if completed >= payment.amount else "partially_refunded"
        db.commit()
    return RedirectResponse("/payments", status_code=303)


@app.get("/reports", response_class=HTMLResponse)
def reports_page(
    request: Request,
    user: UserAccount = Depends(require_roles("admin", "nurse", "staff")),
    db: Session = Depends(get_db),
):
    upcoming = db.execute(
        select(Operation, Patient, Doctor, Room)
        .join(Patient, Patient.patient_id == Operation.patient_id)
        .join(Doctor, Doctor.doctor_id == Operation.lead_doctor_id)
        .outerjoin(RoomReservation, RoomReservation.operation_id == Operation.operation_id)
        .outerjoin(Room, Room.room_id == RoomReservation.room_id)
        .where(Operation.planned_start >= datetime.now(), Operation.status != "cancelled")
        .order_by(Operation.planned_start)
    ).all()
    workload = db.execute(
        select(Doctor.name, func.count(Appointment.appointment_id))
        .outerjoin(Appointment, Appointment.doctor_id == Doctor.doctor_id)
        .group_by(Doctor.doctor_id, Doctor.name)
        .order_by(Doctor.name)
    ).all()
    payment_summary = db.execute(
        select(Payment.status, func.count(Payment.payment_id), func.coalesce(func.sum(Payment.amount), 0))
        .group_by(Payment.status)
        .order_by(Payment.status)
    ).all()
    appointment_summary = db.execute(
        select(Appointment.status, func.count(Appointment.appointment_id))
        .group_by(Appointment.status)
        .order_by(Appointment.status)
    ).all()
    room_usage = db.execute(
        select(
            Room.room_number,
            func.count(RoomReservation.reservation_id),
            func.coalesce(
                func.sum(func.timestampdiff(literal_column("MINUTE"), RoomReservation.start_time, RoomReservation.end_time)),
                0,
            ),
        )
        .join(RoomReservation, RoomReservation.room_id == Room.room_id)
        .where(RoomReservation.status.in_(["reserved", "confirmed", "completed"]))
        .group_by(Room.room_id, Room.room_number)
        .order_by(Room.room_number)
    ).all()
    return page(request, "reports.html", user, upcoming=upcoming, workload=workload, payment_summary=payment_summary, appointment_summary=appointment_summary, room_usage=room_usage)


@app.get("/health")
def health():
    return {"status": "ok", "service": "orms"}
