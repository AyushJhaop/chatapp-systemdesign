"""
Authentication Schemas (Pydantic Models)

Request and response schemas for API validation.

VALIDATION BENEFITS:
- Automatic request validation
- Clear API documentation in Swagger
- Type safety
- Data serialization/deserialization
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime


class UserRegisterRequest(BaseModel):
    """Request schema for user registration"""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)
    full_name: Optional[str] = Field(None, max_length=100)
    
    @field_validator('username')
    @classmethod
    def username_alphanumeric(cls, v):
        if not v.replace('_', '').isalnum():
            raise ValueError('Username must be alphanumeric (underscore allowed)')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "john@example.com",
                "username": "johndoe",
                "password": "securepass123",
                "full_name": "John Doe"
            }
        }


class UserLoginRequest(BaseModel):
    """Request schema for user login"""
    email: EmailStr
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "john@example.com",
                "password": "securepass123"
            }
        }


class TokenResponse(BaseModel):
    """Response schema for authentication token"""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
    email: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user_id": "507f1f77bcf86cd799439011",
                "username": "johndoe",
                "email": "john@example.com"
            }
        }


class UserResponse(BaseModel):
    """Response schema for user data"""
    id: str
    email: EmailStr
    username: str
    full_name: Optional[str]
    created_at: datetime
    last_seen: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "email": "john@example.com",
                "username": "johndoe",
                "full_name": "John Doe",
                "created_at": "2024-01-01T00:00:00",
                "last_seen": "2024-01-01T12:00:00"
            }
        }
