"""Friendship model."""

import datetime
from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint

from database import Base


class Friendship(Base):
    __tablename__ = "friendships"

    id = Column(Integer, primary_key=True, index=True)
    pet_id_1 = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    pet_id_2 = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("pet_id_1", "pet_id_2", name="uq_friendship_pair"),
    )

    def __repr__(self):
        return f"<Friendship id={self.id} pet1={self.pet_id_1} pet2={self.pet_id_2}>"
