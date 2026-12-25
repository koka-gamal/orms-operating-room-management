from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, CHAR, Date, DateTime, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base

ID = BIGINT(unsigned=True)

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
