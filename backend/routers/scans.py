"""Scans router - record NFC tag scans."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from database import get_db
from models.pet import Pet
from models.scan import Scan
from schemas.scan import ScanCreate, ScanResponse

router = APIRouter(prefix="/scans", tags=["scans"])


@router.post("", response_model=ScanResponse, status_code=status.HTTP_201_CREATED)
def record_scan(
    scan_data: ScanCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    """Record an NFC tag scan (public endpoint)."""
    pet = db.query(Pet).filter(Pet.slug == scan_data.pet_slug).first()
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")

    scanner_ip = request.client.host if request.client else None

    scan = Scan(
        pet_id=pet.id,
        scanner_ip=scanner_ip,
        lat=scan_data.lat,
        lng=scan_data.lng,
        user_agent=request.headers.get("user-agent", "")[:500],
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return scan
