from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from app.core.config import settings


class RegisterRequest(BaseModel):
    """Simple user registration"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = Field(None, max_length=100)
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "email": "john@example.com", 
                "password": "secure123",
                "full_name": "John Doe"
            }
        }


class LoginRequest(BaseModel):
    username: str
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "password": "secure123"
            }
        }


class UserResponse(BaseModel):
    """User information response"""
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class TokenRequest(BaseModel):
    exp: float
    auth_time: float
    sub: str
    typ: Optional[str] = "Bearer"
    email: Optional[EmailStr] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "Bearer"
    expires_in: int = settings.ACCESS_TOKEN_EXPIRE_SECONDS
    user: UserResponse


class UpdateUserRequest(BaseModel):
    """Schema for updating user profile"""
    full_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = Field(None, max_length=500)
    
    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "John Doe Updated",
                "phone": "+84123456789",
                "address": "123 Street, City"
            }
        }


class ChangePasswordRequest(BaseModel):
    """Schema for changing password"""
    old_password: str = Field(..., min_length=6)
    new_password: str = Field(..., min_length=6)
    
    class Config:
        json_schema_extra = {
            "example": {
                "old_password": "old_password123",
                "new_password": "new_password456"
            }
        }

