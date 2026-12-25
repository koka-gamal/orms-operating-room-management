from datetime import date, datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from ..db import get_db
from ..dependencies import (ADMIN_ROLES, APP_NAME, STAFF_ROLES, local_datetime, own_doctor_id, page, require_roles, templates)
from ..models import (Appointment, ContactRequest, Department, DepartmentLocation, Doctor, Medication, Operation, OperationTeam, Patient, Payment, Prescription, PrescriptionItem, Refund, Room, RoomReservation, TreatmentRelationship, UserAccount, Admission)
from ..security import hash_password

router = APIRouter()

@router.get("/doctors", response_class=HTMLResponse)
def doctors_page(
    request: Request,
    specialty: str = "",
    location: str = "",
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    query = select(Doctor, Department, DepartmentLocation).outerjoin(
        Department, Department.department_id == Doctor.department_id
    ).outerjoin(
        DepartmentLocation, DepartmentLocation.department_id == Department.department_id
    ).where(Doctor.status == "active")
    if specialty.strip():
        query = query.where(Doctor.specialty.ilike(f"%{specialty.strip()}%"))
    if location.strip():
        query = query.where(DepartmentLocation.location_name.ilike(f"%{location.strip()}%"))
    doctors = db.execute(query.order_by(Doctor.name, DepartmentLocation.location_no)).all()
    locations = db.execute(select(DepartmentLocation.location_name).where(DepartmentLocation.is_active.is_(True)).distinct().order_by(DepartmentLocation.location_name)).scalars().all()
    return page(request, "member_2_medical/doctors.html", user, doctors=doctors, locations=locations, specialty=specialty, location=location)

@router.get("/treatments", response_class=HTMLResponse)
def treatments_page(request: Request, user: UserAccount = Depends(require_roles(*STAFF_ROLES)), db: Session = Depends(get_db)):
    rows = db.execute(select(TreatmentRelationship, Patient, Doctor).join(Patient, Patient.patient_id == TreatmentRelationship.patient_id).join(Doctor, Doctor.doctor_id == TreatmentRelationship.doctor_id).order_by(TreatmentRelationship.start_date.desc())).all()
    patients = db.execute(select(Patient).where(Patient.status == "active").order_by(Patient.name)).scalars().all()
    doctors = db.execute(select(Doctor).where(Doctor.status == "active").order_by(Doctor.name)).scalars().all()
    return page(request, "member_2_medical/treatments.html", user, rows=rows, patients=patients, doctors=doctors, error=request.query_params.get("error"))

@router.post("/treatments")
def create_treatment(patient_id: int = Form(), doctor_id: int = Form(), start_date: date = Form(), end_date: date | None = Form(default=None), weekly_hours: Decimal = Form(ge=0, le=168), db: Session = Depends(get_db), _user: UserAccount = Depends(require_roles(*ADMIN_ROLES))):
    if end_date and end_date < start_date:
        return RedirectResponse("/treatments?error=End%20date%20must%20not%20be%20before%20start%20date", status_code=303)
    db.add(TreatmentRelationship(patient_id=patient_id, doctor_id=doctor_id, start_date=start_date, end_date=end_date, weekly_hours=weekly_hours, status="active"))
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/treatments?error=Could%20not%20save%20treatment%20relationship", status_code=303)
    return RedirectResponse("/treatments", status_code=303)

@router.post("/people/doctors")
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

@router.post("/departments")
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

@router.post("/locations")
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

@router.get("/catalog", response_class=HTMLResponse)
def catalog_page(
    request: Request,
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    departments = db.execute(select(Department).order_by(Department.name)).scalars().all()
    locations = db.execute(select(DepartmentLocation, Department).join(Department, Department.department_id == DepartmentLocation.department_id).order_by(Department.name, DepartmentLocation.location_no)).all()
    medications = db.execute(select(Medication).order_by(Medication.name)).scalars().all()
    return page(request, "member_2_medical/catalog.html", user, departments=departments, locations=locations, medications=medications, error=request.query_params.get("error"))

@router.post("/medications")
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

@router.get("/prescriptions", response_class=HTMLResponse)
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
    return page(request, "member_2_medical/prescriptions.html", user, rows=rows, patients=patients, doctors=doctors, meds=meds, item_map=item_map, error=request.query_params.get("error"))

@router.post("/prescriptions")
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
