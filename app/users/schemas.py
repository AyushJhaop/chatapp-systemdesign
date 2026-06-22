"""
User Module Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UpdateProfileRequest(BaseModel):
    """Request schema for updating user profile"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, max_length=100)
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_updated",
                "full_name": "John Updated Doe"
            }
        }


class UserProfileResponse(BaseModel):
    """Response schema for user profile"""
    id: str
    email: str
    username: str
    full_name: Optional[str]
    created_at: datetime
    last_seen: datetime
    is_online: bool = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "email": "john@example.com",
                "username": "johndoe",
                "full_name": "John Doe",
                "created_at": "2024-01-01T00:00:00",
                "last_seen": "2024-01-01T12:00:00",
                "is_online": True
            }
        }
