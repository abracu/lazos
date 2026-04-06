"""Scan schemas."""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ScanCreate(BaseModel):
    pet_slug: str
    lat: Optional[float] = None
    lng: Optional[float] = None


class ScanResponse(BaseModel):
    id: int
    pet_id: int
    scanner_ip: Optional[str]
    lat: Optional[float]
    lng: Optional[float]
    scanned_at: datetime

    model_config = {"from_attributes": True}
