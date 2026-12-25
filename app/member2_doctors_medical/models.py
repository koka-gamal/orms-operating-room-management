from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, CHAR, Date, DateTime, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base

ID = BIGINT(unsigned=True)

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
