from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, CHAR, Date, DateTime, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base

ID = BIGINT(unsigned=True)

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
