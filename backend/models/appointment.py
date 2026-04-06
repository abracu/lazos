"""Appointment model."""

import datetime
from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, ForeignKey, Date
from database import Base


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(50), nullable=False)  # vaccination, checkup, grooming, specialist
    name = Column(String(200), nullable=False)
    scheduled_date = Column(Date, nullable=False, index=True)
    reminder_days = Column(Integer, default=7)
    completed = Column(Boolean, default=False, index=True)
    completed_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    recurrence_months = Column(Integer, nullable=True)  # e.g. 12 for annual vaccines
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc), nullable=False)

    def __repr__(self):
        return f"<Appointment id={self.id} pet_id={self.pet_id} scheduled={self.scheduled_date}>"
