"""
File Metadata Model

Stores metadata about uploaded files in MongoDB.
Actual file content is stored on disk (or S3 in production).

STORAGE SCALABILITY:
============================================

1. CURRENT IMPLEMENTATION:
   - Files stored locally on disk
   - Metadata in MongoDB
   - Good for: Development and small scale
   
2. PRODUCTION STORAGE:
   
   A. OBJECT STORAGE (Recommended):
      - AWS S3, Google Cloud Storage, Azure Blob Storage
      - Unlimited scalability
      - High availability and durability (99.999999999%)
      - CDN integration for fast delivery
      - Automatic backup and versioning
      
   B. DISTRIBUTED FILE SYSTEMS:
      - Ceph, GlusterFS, HDFS
      - Self-hosted alternative to cloud storage
      - More complex to manage
   
3. CDN INTEGRATION:
   - CloudFront (AWS), CloudFlare, Akamai
   - Cache files at edge locations
   - Reduce latency for global users
   - Offload traffic from origin server
   
4. FILE UPLOAD OPTIMIZATION:
   
   A. DIRECT UPLOAD TO S3:
      - Client uploads directly to S3 using presigned URL
      - Reduces load on API server
      - Better for large files
      - Steps:
        1. Client requests presigned URL from API
        2. Client uploads file directly to S3
        3. Client notifies API of successful upload
        4. API saves metadata
   
   B. MULTIPART UPLOAD:
      - Split large files into chunks
      - Upload chunks in parallel
      - Resume failed uploads
      - Better reliability for large files
   
5. MIGRATION PATH:
   - Step 1: Abstract storage interface (StorageService)
   - Step 2: Implement S3StorageService
   - Step 3: Migrate existing files to S3
   - Step 4: Switch to S3 in production
"""

from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime
from typing import Optional


class FileMetadata(Document):
    """
    File metadata document
    
    Attributes:
        filename: Original filename
        file_path: Storage path (local or S3 key)
        file_size: File size in bytes
        file_type: MIME type
        uploaded_by: User ID who uploaded the file
        created_at: Upload timestamp
    """
    
    filename: str
    file_path: str  # Local path or S3 key
    file_size: int  # Bytes
    file_type: str  # MIME type
    uploaded_by: Indexed(str)  # User ID
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "files"
        indexes = [
            "uploaded_by",
            "created_at"
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "filename": "profile.jpg",
                "file_path": "uploads/abc123.jpg",
                "file_size": 102400,
                "file_type": "image/jpeg",
                "uploaded_by": "507f1f77bcf86cd799439011"
            }
        }
