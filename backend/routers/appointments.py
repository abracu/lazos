"""Appointments router."""

from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models.appointment import Appointment
from schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from utils.auth import get_current_user
from models.user import User
from models.pet import Pet

router = APIRouter(prefix="/pets", tags=["appointments"])


@router.get("/{pet_id}/appointments", response_model=list[AppointmentResponse])
def list_appointments(
    pet_id: int,
    completed: bool | None = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List appointments for a pet (owner only)."""
    pet = db.query(Pet).filter(Pet.id == pet_id, Pet.owner_id == user.id).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    q = db.query(Appointment).filter(Appointment.pet_id == pet.id)
    if completed is not None:
        q = q.filter(Appointment.completed == completed)
    return q.order_by(Appointment.scheduled_date.asc()).all()


@router.get("/{slug}/appointments/upcoming", response_model=list[AppointmentResponse])
def get_upcoming_appointments(slug: str, db: Session = Depends(get_db)):
    """Get upcoming (pending) appointments for a pet profile (public)."""
    pet = db.query(Pet).filter(Pet.slug == slug).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    today = date.today()
    return (
        db.query(Appointment)
        .filter(
            Appointment.pet_id == pet.id,
            Appointment.completed == False,
            Appointment.scheduled_date >= today,
        )
        .order_by(Appointment.scheduled_date.asc())
        .all()
    )


@router.post("/{pet_id}/appointments", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    data: AppointmentCreate,
    pet_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create an appointment (owner only)."""
    pet = db.query(Pet).filter(Pet.id == pet_id, Pet.owner_id == user.id).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    appt = Appointment(pet_id=pet.id, **data.model_dump())
    db.add(appt)
    db.commit()
    db.refresh(appt)
    return appt


@router.patch("/{pet_id}/appointments/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(
    appointment_id: int,
    pet_id: int,
    data: AppointmentUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update an appointment (owner only)."""
    pet = db.query(Pet).filter(Pet.id == pet_id, Pet.owner_id == user.id).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    appt = (
        db.query(Appointment)
        .filter(Appointment.id == appointment_id, Appointment.pet_id == pet.id)
        .first()
    )
    if not appt:
        raise HTTPException(status_code=404, detail="Cita no encontrada")

    update_data = data.model_dump(exclude_unset=True)
    if data.completed and not appt.completed:
        update_data["completed_date"] = date.today()

    for key, value in update_data.items():
        setattr(appt, key, value)

    db.commit()
    db.refresh(appt)
    return appt
