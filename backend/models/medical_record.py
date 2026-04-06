"""Medical record model."""

import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, Date
from database import Base


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    visit_date = Column(Date, nullable=False, index=True)
    type = Column(String(50), nullable=False)  # checkup, vaccination, emergency, surgery
    name = Column(String(200), nullable=False)
    veterinarian = Column(String(100), nullable=True)
    clinic = Column(String(200), nullable=True)
    diagnosis = Column(Text, nullable=True)
    weight = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    follow_up_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc), nullable=False)

    def __repr__(self):
        return f"<MedicalRecord id={self.id} pet_id={self.pet_id} type={self.type}>"
