from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    CHAR,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base

ID = BIGINT(unsigned=True)


class UserAccount(Base):
    __tablename__ = "user_account"
    __table_args__ = (
        CheckConstraint("role IN ('admin','doctor','nurse','staff','patient')", name="ck_user_role"),
        CheckConstraint("status IN ('active','disabled')", name="ck_user_status"),
    )

    user_id: Mapped[int] = mapped_column(ID, primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class Department(Base):
    __tablename__ = "department"

    department_id: Mapped[int] = mapped_column(ID, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    chair_doctor_id: Mapped[int | None] = mapped_column(
        ID, ForeignKey("doctor.doctor_id", name="fk_department_chair"), nullable=True
    )
    management_start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)


class Patient(Base):
    __tablename__ = "patient"

    patient_id: Mapped[int] = mapped_column(ID, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ID, ForeignKey("user_account.user_id", name="fk_patient_account"), unique=True)
    patient_number: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    ssn: Mapped[str | None] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    sex: Mapped[str | None] = mapped_column(String(24))
    birth_date: Mapped[date | None] = mapped_column(Date)
    phone: Mapped[str | None] = mapped_column(String(40))
    email: Mapped[str | None] = mapped_column(String(254))
    address: Mapped[str | None] = mapped_column(String(300))
    medical_history: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)


class Doctor(Base):
    __tablename__ = "doctor"

    doctor_id: Mapped[int] = mapped_column(ID, primary_key=True)
    user_id: Mapped[int] = mapped_column(ID, ForeignKey("user_account.user_id", name="fk_doctor_account"), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    sex: Mapped[str | None] = mapped_column(String(24))
    birth_date: Mapped[date | None] = mapped_column(Date)
    ssn: Mapped[str | None] = mapped_column(String(32), unique=True)
    specialty: Mapped[str] = mapped_column(String(120), nullable=False)
    degree: Mapped[str | None] = mapped_column(String(120))
    department_id: Mapped[int | None] = mapped_column(ID, ForeignKey("department.department_id", name="fk_doctor_department"))
    start_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)


class DepartmentLocation(Base):
    __tablename__ = "department_location"

    department_id: Mapped[int] = mapped_column(ID, ForeignKey("department.department_id", name="fk_location_department"), primary_key=True)
    location_no: Mapped[int] = mapped_column(ID, primary_key=True)
    location_name: Mapped[str] = mapped_column(String(120), nullable=False)
    address: Mapped[str | None] = mapped_column(String(250))
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)


class Room(Base):
    __tablename__ = "room"
    __table_args__ = (
        ForeignKeyConstraint(
            ["department_id", "location_no"],
            ["department_location.department_id", "department_location.location_no"],
            name="fk_room_location",
        ),
        UniqueConstraint("department_id", "location_no", "room_number", name="uq_room_location_number"),
    )

    room_id: Mapped[int] = mapped_column(ID, primary_key=True)
    department_id: Mapped[int] = mapped_column(ID, nullable=False)
    location_no: Mapped[int] = mapped_column(ID, nullable=False)
    room_number: Mapped[str] = mapped_column(String(32), nullable=False)
    suitability: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="available", nullable=False)
    notes: Mapped[str | None] = mapped_column(String(300))


class Operation(Base):
    __tablename__ = "operation"
    __table_args__ = (
        CheckConstraint("planned_end > planned_start", name="ck_operation_time_range"),
        CheckConstraint("status IN ('planned','in_progress','completed','cancelled')", name="ck_operation_status"),
    )

    operation_id: Mapped[int] = mapped_column(ID, primary_key=True)
    patient_id: Mapped[int] = mapped_column(ID, ForeignKey("patient.patient_id", name="fk_operation_patient"), nullable=False)
    lead_doctor_id: Mapped[int] = mapped_column(ID, ForeignKey("doctor.doctor_id", name="fk_operation_doctor"), nullable=False)
    procedure_name: Mapped[str] = mapped_column(String(180), nullable=False)
    planned_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    planned_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="planned", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class OperationTeam(Base):
    __tablename__ = "operation_team"
    __table_args__ = (CheckConstraint("team_role <> ''", name="ck_operation_team_role"),)

    operation_id: Mapped[int] = mapped_column(ID, ForeignKey("operation.operation_id", name="fk_team_operation", ondelete="CASCADE"), primary_key=True)
    doctor_id: Mapped[int] = mapped_column(ID, ForeignKey("doctor.doctor_id", name="fk_team_doctor"), primary_key=True)
    team_role: Mapped[str] = mapped_column(String(80), nullable=False)
    assigned_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class RoomReservation(Base):
    __tablename__ = "room_reservation"
    __table_args__ = (
        CheckConstraint("end_time > start_time", name="ck_reservation_time_range"),
        CheckConstraint("status IN ('reserved','confirmed','cancelled','completed')", name="ck_reservation_status"),
    )

    reservation_id: Mapped[int] = mapped_column(ID, primary_key=True)
    room_id: Mapped[int] = mapped_column(ID, ForeignKey("room.room_id", name="fk_reservation_room"), nullable=False)
    operation_id: Mapped[int] = mapped_column(ID, ForeignKey("operation.operation_id", name="fk_reservation_operation"), unique=True, nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="reserved", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class Appointment(Base):
    __tablename__ = "appointment"
    __table_args__ = (CheckConstraint("status IN ('scheduled','completed','cancelled','no_show')", name="ck_appointment_status"),)

    appointment_id: Mapped[int] = mapped_column(ID, primary_key=True)
    patient_id: Mapped[int] = mapped_column(ID, ForeignKey("patient.patient_id", name="fk_appointment_patient"), nullable=False)
    doctor_id: Mapped[int] = mapped_column(ID, ForeignKey("doctor.doctor_id", name="fk_appointment_doctor"), nullable=False)
    date_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    booked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="scheduled", nullable=False)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime)
    cancellation_reason: Mapped[str | None] = mapped_column(String(300))


class TreatmentRelationship(Base):
    __tablename__ = "treatment_relationship"
    __table_args__ = (
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="ck_treatment_dates"),
        CheckConstraint("weekly_hours >= 0 AND weekly_hours <= 168", name="ck_treatment_hours"),
        CheckConstraint("status IN ('active','ended')", name="ck_treatment_status"),
        UniqueConstraint("patient_id", "doctor_id", "start_date", name="uq_treatment_patient_doctor_start"),
    )

    treatment_relationship_id: Mapped[int] = mapped_column(ID, primary_key=True)
    patient_id: Mapped[int] = mapped_column(ID, ForeignKey("patient.patient_id", name="fk_treatment_patient"), nullable=False)
    doctor_id: Mapped[int] = mapped_column(ID, ForeignKey("doctor.doctor_id", name="fk_treatment_doctor"), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date)
    weekly_hours: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)


class Medication(Base):
    __tablename__ = "medication"

    medication_id: Mapped[int] = mapped_column(ID, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(300))
    strength: Mapped[str | None] = mapped_column(String(80))
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)


class Prescription(Base):
    __tablename__ = "prescription"

    prescription_id: Mapped[int] = mapped_column(ID, primary_key=True)
    doctor_id: Mapped[int] = mapped_column(ID, ForeignKey("doctor.doctor_id", name="fk_prescription_doctor"), nullable=False)
    patient_id: Mapped[int] = mapped_column(ID, ForeignKey("patient.patient_id", name="fk_prescription_patient"), nullable=False)
    prescription_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class PrescriptionItem(Base):
    __tablename__ = "prescription_item"
    __table_args__ = (
        CheckConstraint("frequency_per_day > 0", name="ck_prescription_frequency"),
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="ck_prescription_dates"),
    )

    prescription_item_id: Mapped[int] = mapped_column(ID, primary_key=True)
    prescription_id: Mapped[int] = mapped_column(ID, ForeignKey("prescription.prescription_id", name="fk_item_prescription", ondelete="CASCADE"), nullable=False)
    medication_id: Mapped[int] = mapped_column(ID, ForeignKey("medication.medication_id", name="fk_item_medication"), nullable=False)
    dose: Mapped[str] = mapped_column(String(80), nullable=False)
    frequency_per_day: Mapped[int] = mapped_column(Integer, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date)
    instructions: Mapped[str | None] = mapped_column(String(300))


class Payment(Base):
    __tablename__ = "payment"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_payment_amount"),
        CheckConstraint("(appointment_id IS NULL) <> (operation_id IS NULL)", name="ck_payment_one_target"),
        CheckConstraint("status IN ('pending','paid','failed','refunded','partially_refunded')", name="ck_payment_status"),
    )

    payment_id: Mapped[int] = mapped_column(ID, primary_key=True)
    appointment_id: Mapped[int | None] = mapped_column(ID, ForeignKey("appointment.appointment_id", name="fk_payment_appointment"))
    operation_id: Mapped[int | None] = mapped_column(ID, ForeignKey("operation.operation_id", name="fk_payment_operation"))
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), default="USD", nullable=False)
    payment_date: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(24), default="pending", nullable=False)
    method_label: Mapped[str | None] = mapped_column(String(40))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class Refund(Base):
    __tablename__ = "refund"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_refund_amount"),
        CheckConstraint("status IN ('requested','approved','rejected','completed')", name="ck_refund_status"),
    )

    refund_id: Mapped[int] = mapped_column(ID, primary_key=True)
    payment_id: Mapped[int] = mapped_column(ID, ForeignKey("payment.payment_id", name="fk_refund_payment"), nullable=False)
    request_date: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="requested", nullable=False)
    reason: Mapped[str | None] = mapped_column(String(300))
    handled_by_user_id: Mapped[int | None] = mapped_column(ID, ForeignKey("user_account.user_id", name="fk_refund_handler"))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)


class ContactRequest(Base):
    __tablename__ = "contact_request"

    request_id: Mapped[int] = mapped_column(ID, primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40))
    subject: Mapped[str] = mapped_column(String(180), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="new", nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
