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

@router.get("/rooms", response_class=HTMLResponse)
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
        "member_3_scheduling/rooms.html",
        user,
        rooms=rooms,
        locations=locations,
        error=request.query_params.get("error"),
        success=request.query_params.get("success"),
    )

@router.post("/rooms")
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

@router.get("/operations", response_class=HTMLResponse)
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
        "member_3_scheduling/operations.html",
        user,
        operations=operations,
        patients=patients,
        doctors=doctors,
        rooms=rooms,
        error=request.query_params.get("error"),
    )

@router.post("/operations")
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

@router.post("/operations/{operation_id}/cancel")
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
