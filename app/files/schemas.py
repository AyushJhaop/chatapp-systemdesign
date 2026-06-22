"""
File Module Schemas
"""

from pydantic import BaseModel
from datetime import datetime


class FileUploadResponse(BaseModel):
    """Response schema for file upload"""
    id: str
    filename: str
    file_size: int
    file_type: str
    created_at: datetime
    download_url: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439020",
                "filename": "profile.jpg",
                "file_size": 102400,
                "file_type": "image/jpeg",
                "created_at": "2024-01-01T00:00:00",
                "download_url": "/files/507f1f77bcf86cd799439020"
            }
        }
