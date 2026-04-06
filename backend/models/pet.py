"""Pet model."""

import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, Text, Date

from database import Base


class Pet(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    species = Column(String(50), nullable=False, default="dog")
    breed = Column(String(100), nullable=False)
    birthday = Column(Date, nullable=True)
    bio = Column(Text, default="")
    photo_url = Column(Text, default="")
    is_lost = Column(Boolean, default=False, index=True)
    lost_location = Column(String(500), nullable=True)
    lost_date = Column(DateTime, nullable=True)
    medical_info = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Pet id={self.id} name={self.name} slug={self.slug}>"
