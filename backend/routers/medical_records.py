"""Medical records router."""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.medical_record import MedicalRecord
from schemas.medical_record import MedicalRecordCreate, MedicalRecordResponse
from utils.auth import get_current_user
from models.user import User
from models.pet import Pet

router = APIRouter(prefix="/pets", tags=["medical-records"])


@router.get("/{slug}/medical-records", response_model=list[MedicalRecordResponse])
def list_medical_records(slug: str, db: Session = Depends(get_db)):
    """Get medical records for a pet (public)."""
    pet = db.query(Pet).filter(Pet.slug == slug).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    return (
        db.query(MedicalRecord)
        .filter(MedicalRecord.pet_id == pet.id)
        .order_by(MedicalRecord.visit_date.desc())
        .all()
    )


@router.post("/{pet_id}/medical-records", response_model=MedicalRecordResponse, status_code=status.HTTP_201_CREATED)
def create_medical_record(
    data: MedicalRecordCreate,
    pet_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a medical record (owner only)."""
    pet = db.query(Pet).filter(Pet.id == pet_id, Pet.owner_id == user.id).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    record = MedicalRecord(pet_id=pet.id, **data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
