"""Scan model - records NFC tag scans."""

import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey

from database import Base


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    scanner_ip = Column(String(45), nullable=True)
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    user_agent = Column(String(500), nullable=True)
    scanned_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Scan id={self.id} pet_id={self.pet_id} scanned_at={self.scanned_at}>"
