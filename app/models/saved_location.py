from app.core.database import Base
from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import relationship

class SavedLocation(Base):
    __tablename__ = "saved_locations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    city_name = Column(String(255), nullable=False)
    latitude = Column(String(50), nullable=False)
    longitude = Column(String(50), nullable=False)
    label = Column(String(255), nullable=True)
    pinned = Column(Boolean, default=0)

    created_at = Column(String(20), nullable=False)

    def __repr__(self):
        return f"<SavedLocation(id={self.id}, user_id={self.user_id}, city_name='{self.city_name}')>"
    
    user = relationship("User", back_populates="saved_locations")