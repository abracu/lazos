"""Friendships router."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.pet import Pet
from models.friendship import Friendship
from utils.auth import get_current_user
from models.user import User

router = APIRouter(prefix="/friendships", tags=["friendships"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_friendship(
    data: dict,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a friendship between two pets (NFC bump)."""
    pet_id_1 = data.get("pet_id_1")
    pet_id_2 = data.get("pet_id_2")

    if not pet_id_1 or not pet_id_2:
        raise HTTPException(status_code=400, detail="Se requieren pet_id_1 y pet_id_2")
    if pet_id_1 == pet_id_2:
        raise HTTPException(status_code=400, detail="Una mascota no puede ser amiga de s misma")

    if pet_id_1 > pet_id_2:
        pet_id_1, pet_id_2 = pet_id_2, pet_id_1

    existing = db.query(Friendship).filter(
        Friendship.pet_id_1 == pet_id_1,
        Friendship.pet_id_2 == pet_id_2,
    ).first()

    if existing:
        return {"message": "Ya son amigos", "id": existing.id}

    pets = db.query(Pet).filter(Pet.id.in_([pet_id_1, pet_id_2])).all()
    if len(pets) != 2:
        raise HTTPException(status_code=404, detail="Una o ambas mascotas no existen")

    if not all(p.owner_id == user.id for p in pets):
        raise HTTPException(status_code=403, detail="Solo puedes conectar tus mascotas")

    friendship = Friendship(pet_id_1=pet_id_1, pet_id_2=pet_id_2)
    db.add(friendship)
    db.commit()
    db.refresh(friendship)
    return {"message": "Amistad creada", "id": friendship.id}


@router.get("/pet/{pet_id}")
def get_pet_friends(pet_id: int, db: Session = Depends(get_db)):
    """Get all friends of a pet."""
    friendships = db.query(Friendship).filter(
        (Friendship.pet_id_1 == pet_id) | (Friendship.pet_id_2 == pet_id)
    ).all()

    friend_ids = []
    for f in friendships:
        friend_ids.append(f.pet_id_2 if f.pet_id_1 == pet_id else f.pet_id_1)

    friends = db.query(Pet).filter(Pet.id.in_(friend_ids)).all()
    return [{"id": p.id, "name": p.name, "slug": p.slug, "breed": p.breed} for p in friends]
