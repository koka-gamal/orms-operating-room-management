from datetime import date, datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from ..db import get_db
from ..dependencies import (ADMIN_ROLES, APP_NAME, STAFF_ROLES, local_datetime, own_doctor_id, page, require_roles, templates)
from ..models import (Appointment, ContactRequest, Department, DepartmentLocation, Doctor, Medication, Operation, OperationTeam, Patient, Payment, Prescription, PrescriptionItem, Refund, Room, RoomReservation, TreatmentRelationship, UserAccount, Admission)

router = APIRouter()

@router.get("/patients", response_class=HTMLResponse)
def patients_page(
    request: Request,
    user: UserAccount = Depends(require_roles(*STAFF_ROLES)),
    db: Session = Depends(get_db),
):
    patients = db.execute(select(Patient).order_by(Patient.name)).scalars().all()
    departments = db.execute(select(Department).where(Department.status == "active").order_by(Department.name)).scalars().all()
    admissions = db.execute(
        select(Admission, Patient, Department)
        .join(Patient, Patient.patient_id == Admission.patient_id)
        .join(Department, Department.department_id == Admission.department_id)
        .order_by(Admission.admission_date.desc())
    ).all()
    return page(request, "member_1_patients/patients.html", user, patients=patients, departments=departments, admissions=admissions, error=request.query_params.get("error"), success=request.query_params.get("success"))


@router.post("/patients")
def create_patient(
    patient_number: str = Form(min_length=2, max_length=40),
    name: str = Form(min_length=2, max_length=160),
    sex: str = Form(default="", max_length=24),
    email: str = Form(default="", max_length=254),
    phone: str = Form(default="", max_length=40),
    birth_date: date | None = Form(default=None),
    address: str = Form(default="", max_length=300),
    medical_history: str = Form(default=""),
    blood_pressure: str = Form(default="", max_length=32),
    heart_rate: int | None = Form(default=None, ge=0, le=300),
    temperature: Decimal | None = Form(default=None, ge=25, le=45),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles("admin", "nurse", "staff")),
):
    db.add(Patient(
        patient_number=patient_number.strip(), name=name.strip(), sex=sex.strip() or None,
        email=email.strip().lower() or None, phone=phone.strip() or None,
        birth_date=birth_date, address=address.strip() or None,
        medical_history=medical_history.strip() or None,
        blood_pressure=blood_pressure.strip() or None, heart_rate=heart_rate,
        temperature=temperature, status="active",
    ))
    try:
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/patients?error=Could%20not%20add%20patient%3B%20check%20the%20patient%20number", status_code=303)
    return RedirectResponse("/patients?success=Patient%20profile%20saved", status_code=303)


@router.post("/admissions")
def create_admission(
    patient_id: int = Form(),
    department_id: int = Form(),
    admission_date: str = Form(),
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles("admin", "nurse", "staff")),
):
    try:
        when = local_datetime(admission_date)
        db.add(Admission(patient_id=patient_id, department_id=department_id, admission_date=when, status="admitted"))
        db.commit()
    except Exception:
        db.rollback()
        return RedirectResponse("/patients?error=Could%20not%20save%20admission", status_code=303)
    return RedirectResponse("/patients?success=Admission%20recorded", status_code=303)


@router.post("/admissions/{admission_id}/discharge")
def discharge_admission(
    admission_id: int,
    db: Session = Depends(get_db),
    _user: UserAccount = Depends(require_roles("admin", "nurse", "staff")),
):
    admission = db.get(Admission, admission_id)
    if admission and admission.status == "admitted":
        admission.status = "discharged"
        admission.discharge_date = datetime.now()
        db.commit()
    return RedirectResponse("/patients", status_code=303)
