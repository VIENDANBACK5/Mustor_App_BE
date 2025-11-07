from sqlalchemy import Column, String, Boolean, Float
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from app.models.model_base import BareBaseModel


class User(BareBaseModel):
    """
    User model - Simplified for username/password authentication
    """
    __tablename__ = "users"
    
    # Core authentication fields
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Optional profile fields
    full_name = Column(String, index=True)
    phone = Column(String, index=True)
    address = Column(String, index=True)
    
    # Legacy/optional SSO fields (for future)
    sso_sub = Column(String, unique=True, index=True)
    dob = Column(Float, index=True)
    gender = Column(String, index=True)
    first_name = Column(String, index=True)
    last_name = Column(String, index=True)
    identity_card = Column(String, index=True)
    identity_card_date = Column(Float, index=True)
    identity_card_place = Column(String, index=True)
    last_login = Column(Float)
    roles = Column(ARRAY(String), default=list)
    
    # Spotify integration (optional)
    spotify_access_token = Column(String)
    spotify_refresh_token = Column(String)
    spotify_token_expires_at = Column(Float)
    
    # Relationships
    listening_history = relationship("ListeningHistory", back_populates="user", cascade="all, delete-orphan")

