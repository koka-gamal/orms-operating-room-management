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

@router.get("/appointments", response_class=HTMLResponse)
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
    return page(request, "member_4_billing/appointments.html", user, appointments=appointments, patients=patients, doctors=doctors, error=request.query_params.get("error"))

@router.post("/appointments")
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

@router.post("/appointments/{appointment_id}/cancel")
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

@router.get("/payments", response_class=HTMLResponse)
def payments_page(
    request: Request,
    user: UserAccount = Depends(require_roles("admin", "staff")),
    db: Session = Depends(get_db),
):
    payments = db.execute(select(Payment).order_by(Payment.created_at.desc(), Payment.payment_id.desc())).scalars().all()
    refunds = db.execute(select(Refund).order_by(Refund.request_date.desc())).scalars().all()
    appointments = db.execute(select(Appointment).order_by(Appointment.date_time.desc()).limit(100)).scalars().all()
    operations = db.execute(select(Operation).order_by(Operation.planned_start.desc()).limit(100)).scalars().all()
    return page(request, "member_4_billing/payments.html", user, payments=payments, refunds=refunds, appointments=appointments, operations=operations, error=request.query_params.get("error"))

@router.post("/payments")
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

@router.post("/payments/{payment_id}/refund")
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

@router.post("/refunds/{refund_id}/resolve")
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
