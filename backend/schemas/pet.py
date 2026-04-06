"""Pet schemas."""

from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class MedicalInfo(BaseModel):
    alergias: list[str] = []
    dieta: str = ""
    medicacion: str = ""
    notas: str = ""


class PetOwnerInfo(BaseModel):
    name: str
    phone: str
    email: str


class PetCreate(BaseModel):
    name: str
    species: str = "dog"
    breed: str
    birthday: Optional[date] = None
    bio: str = ""
    photo_url: str = ""
    medical_info: Optional[MedicalInfo] = None


class PetUpdate(BaseModel):
    name: Optional[str] = None
    species: Optional[str] = None
    breed: Optional[str] = None
    birthday: Optional[date] = None
    bio: Optional[str] = None
    photo_url: Optional[str] = None
    medical_info: Optional[MedicalInfo] = None


class PetResponse(BaseModel):
    id: int
    owner_id: int
    name: str
    slug: str
    species: str
    breed: str
    birthday: Optional[date]
    bio: str
    photo_url: str
    is_lost: bool
    lost_location: Optional[str]
    lost_date: Optional[datetime]
    medical_info: Optional[dict]
    created_at: datetime

    model_config = {"from_attributes": True}


class PetPublic(BaseModel):
    id: int
    name: str
    slug: str
    species: str
    breed: str
    birthday: Optional[date]
    bio: str
    photo_url: str
    is_lost: bool
    lost_location: Optional[str]
    lost_date: Optional[datetime]
    medical_info: Optional[dict]
    owner: PetOwnerInfo
    stats: dict

    model_config = {"from_attributes": True}
