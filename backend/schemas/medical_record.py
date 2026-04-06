"""Medical record schemas."""

from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class MedicalRecordCreate(BaseModel):
    visit_date: date
    type: str  # checkup, vaccination, emergency, surgery
    name: str
    veterinarian: Optional[str] = None
    clinic: Optional[str] = None
    diagnosis: Optional[str] = None
    weight: Optional[float] = None
    notes: Optional[str] = None
    follow_up_date: Optional[date] = None


class MedicalRecordResponse(BaseModel):
    id: int
    pet_id: int
    visit_date: date
    type: str
    name: str
    veterinarian: Optional[str]
    clinic: Optional[str]
    diagnosis: Optional[str]
    weight: Optional[float]
    notes: Optional[str]
    follow_up_date: Optional[date]
    created_at: datetime

    model_config = {"from_attributes": True}
