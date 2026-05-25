from app.core.database import Base
from sqlalchemy import Column, Integer, ForeignKey, Text, Boolean, TIMESTAMP
from sqlalchemy.orm import relationship
from datetime import datetime

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False
    )
    token = Column(Text, nullable=False)
    expire_at = Column(TIMESTAMP, nullable=False)
    revoked = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="refresh_tokens")

    def __repr__(self):
        return f"<RefreshToken(id={self.id}, user_id={self.user_id})>"