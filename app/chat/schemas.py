"""
Chat Module Schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class CreateChatRequest(BaseModel):
    """Request schema for creating a chat"""
    participant_id: str  # Other user's ID (for 1-on-1 chat)
    
    class Config:
        json_schema_extra = {
            "example": {
                "participant_id": "507f1f77bcf86cd799439012"
            }
        }


class SendMessageRequest(BaseModel):
    """Request schema for sending a message"""
    content: str = Field(..., min_length=1, max_length=5000)
    message_type: str = "text"
    file_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "Hello, how are you?",
                "message_type": "text"
            }
        }


class MessageResponse(BaseModel):
    """Response schema for a message"""
    id: str
    chat_id: str
    sender_id: str
    sender_username: str
    content: str
    message_type: str
    file_id: Optional[str]
    created_at: datetime
    is_edited: bool
    is_deleted: bool
    read_by: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439015",
                "chat_id": "507f1f77bcf86cd799439013",
                "sender_id": "507f1f77bcf86cd799439011",
                "sender_username": "johndoe",
                "content": "Hello, how are you?",
                "message_type": "text",
                "file_id": None,
                "created_at": "2024-01-01T00:00:00",
                "is_edited": False,
                "is_deleted": False,
                "read_by": []
            }
        }


class ChatResponse(BaseModel):
    """Response schema for a chat"""
    id: str
    participant_ids: List[str]
    participant_usernames: List[str]
    created_at: datetime
    last_message: Optional[str]
    last_message_at: Optional[datetime]
    unread_count: int = 0
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439013",
                "participant_ids": ["507f1f77bcf86cd799439011", "507f1f77bcf86cd799439012"],
                "participant_usernames": ["johndoe", "janedoe"],
                "created_at": "2024-01-01T00:00:00",
                "last_message": "Hello, how are you?",
                "last_message_at": "2024-01-01T12:00:00",
                "unread_count": 2
            }
        }


class ReadReceiptRequest(BaseModel):
    """Request schema for marking messages as read"""
    message_ids: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "message_ids": ["507f1f77bcf86cd799439015", "507f1f77bcf86cd799439016"]
            }
        }
