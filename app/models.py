"""Shared SQLAlchemy metadata, assembled from the original five member domains."""

from .member5_auth_admin.models import UserAccount, ContactRequest
from .member1_database_patients.models import Patient, Admission
from .member2_doctors_medical.models import Department, Doctor, DepartmentLocation, TreatmentRelationship, Medication, Prescription, PrescriptionItem
from .member3_operating_rooms.models import Room, Operation, OperationTeam, RoomReservation
from .member4_appointments_payments.models import Appointment, Payment, Refund

__all__ = [
    "UserAccount", "ContactRequest", "Patient", "Admission", "Department", "Doctor",
    "DepartmentLocation", "TreatmentRelationship", "Medication", "Prescription",
    "PrescriptionItem", "Room", "Operation", "OperationTeam", "RoomReservation",
    "Appointment", "Payment", "Refund",
]
