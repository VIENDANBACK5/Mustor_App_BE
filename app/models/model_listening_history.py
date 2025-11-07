"""
Listening History Model - User's music listening history
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship, synonym
from datetime import datetime

from app.models.model_base import BareBaseModel


class ListeningHistory(BareBaseModel):
    __tablename__ = "listening_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Track info
    track_id = Column(String(255), nullable=False, index=True)  # Spotify track ID
    track_name = Column(String(500), nullable=False)
    artist_name = Column(String(500), nullable=False)
    album_name = Column(String(500))
    album = synonym('album_name')  # Alias for API compatibility
    duration_ms = Column(Integer)
    
    # Listening info
    listened_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    play_duration_seconds = Column(Integer)  # How long user listened
    
    # Relationship
    user = relationship("User", back_populates="listening_history")
