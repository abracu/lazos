"""Pets router - CRUD operations for pet profiles."""

import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.pet import Pet
from schemas.pet import PetCreate, PetUpdate, PetResponse, PetPublic, PetOwnerInfo
from utils.auth import get_current_user
from utils.slug import generate_unique_slug
from models.scan import Scan
from models.friendship import Friendship

router = APIRouter(prefix="/pets", tags=["pets"])


@router.post("", response_model=PetResponse, status_code=status.HTTP_201_CREATED)
def create_pet(
    pet_data: PetCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new pet profile (owner only)."""
    slug = generate_unique_slug(pet_data.name, db)

    pet = Pet(
        owner_id=user.id,
        name=pet_data.name,
        slug=slug,
        species=pet_data.species,
        breed=pet_data.breed,
        birthday=pet_data.birthday,
        bio=pet_data.bio,
        photo_url=pet_data.photo_url,
        medical_info=pet_data.medical_info.model_dump() if pet_data.medical_info else {},
    )
    db.add(pet)
    db.commit()
    db.refresh(pet)
    return pet


@router.get("", response_model=list[PetResponse])
def list_pets(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all pets owned by the current user."""
    return db.query(Pet).filter(Pet.owner_id == user.id).all()


@router.get("/{slug}", response_model=PetPublic)
def get_pet(slug: str, db: Session = Depends(get_db)):
    """Get public pet profile by slug (anyone can access)."""
    pet = db.query(Pet).filter(Pet.slug == slug).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    owner = db.query(User).filter(User.id == pet.owner_id).first()

    stats = {
        "friends": db.query(Friendship).filter(
            (Friendship.pet_id_1 == pet.id) | (Friendship.pet_id_2 == pet.id)
        ).count(),
        "walks": 0,
        "checkins": db.query(Scan).filter(Scan.pet_id == pet.id).count(),
    }

    return PetPublic(
        id=pet.id,
        name=pet.name,
        slug=pet.slug,
        species=pet.species,
        breed=pet.breed,
        birthday=pet.birthday,
        bio=pet.bio,
        photo_url=pet.photo_url,
        is_lost=pet.is_lost,
        lost_location=pet.lost_location,
        lost_date=pet.lost_date,
        medical_info=pet.medical_info,
        owner=PetOwnerInfo(
            name=owner.name if owner else "Desconocido",
            phone=owner.phone if owner else "",
            email=owner.email if owner else "",
        ),
        stats=stats,
    )


@router.get("/{slug}/contact")
def get_pet_contact(slug: str, db: Session = Depends(get_db)):
    """Get owner contact info for emergency (public)."""
    pet = db.query(Pet).filter(Pet.slug == slug).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    owner = db.query(User).filter(User.id == pet.owner_id).first()
    if not owner:
        raise HTTPException(status_code=404, detail="Dueo no encontrado")

    return {
        "name": owner.name,
        "phone": owner.phone or "",
        "email": owner.email,
    }


@router.put("/{pet_id}", response_model=PetResponse)
def update_pet(
    pet_id: int,
    data: PetUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update pet profile (owner only)."""
    pet = db.query(Pet).filter(Pet.id == pet_id, Pet.owner_id == user.id).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(pet, key, value)

    db.commit()
    db.refresh(pet)
    return pet


@router.patch("/{pet_id}/lost", response_model=PetResponse)
def toggle_lost_mode(
    pet_id: int,
    data: dict,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Toggle lost mode for a pet."""
    pet = db.query(Pet).filter(Pet.id == pet_id, Pet.owner_id == user.id).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    is_lost = data.get("is_lost", not pet.is_lost)
    pet.is_lost = is_lost
    if is_lost:
        pet.lost_date = datetime.datetime.now(datetime.timezone.utc)
    else:
        pet.lost_location = None
        pet.lost_date = None

    db.commit()
    db.refresh(pet)
    return pet
