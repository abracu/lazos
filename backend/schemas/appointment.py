"""Appointment schemas."""

from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class AppointmentCreate(BaseModel):
    type: str  # vaccination, checkup, grooming, specialist
    name: str
    scheduled_date: date
    reminder_days: Optional[int] = 7
    notes: Optional[str] = None
    recurrence_months: Optional[int] = None


class AppointmentUpdate(BaseModel):
    completed: Optional[bool] = None
    completed_date: Optional[date] = None
    notes: Optional[str] = None


class AppointmentResponse(BaseModel):
    id: int
    pet_id: int
    type: str
    name: str
    scheduled_date: date
    reminder_days: int
    completed: bool
    completed_date: Optional[date]
    notes: Optional[str]
    recurrence_months: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}
