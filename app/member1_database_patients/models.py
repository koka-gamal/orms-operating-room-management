from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, CHAR, Date, DateTime, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base

ID = BIGINT(unsigned=True)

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
    blood_pressure: Mapped[str | None] = mapped_column(String(32))
    heart_rate: Mapped[int | None] = mapped_column(Integer)
    temperature: Mapped[Decimal | None] = mapped_column(Numeric(4, 1))
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)


class Admission(Base):
    __tablename__ = "admission"
    __table_args__ = (
        CheckConstraint("discharge_date IS NULL OR discharge_date >= admission_date", name="ck_admission_dates"),
        CheckConstraint("status IN ('admitted','discharged','cancelled')", name="ck_admission_status"),
    )

    admission_id: Mapped[int] = mapped_column(ID, primary_key=True)
    patient_id: Mapped[int] = mapped_column(ID, ForeignKey("patient.patient_id", name="fk_admission_patient"), nullable=False)
    department_id: Mapped[int] = mapped_column(ID, ForeignKey("department.department_id", name="fk_admission_department"), nullable=False)
    admission_date: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    discharge_date: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(24), default="admitted", nullable=False)
