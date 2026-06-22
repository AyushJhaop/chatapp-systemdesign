"""
User Model (Authentication Module)

MongoDB document model using Beanie ODM.

DATABASE DESIGN CONSIDERATIONS:
============================================

1. INDEXES:
   - Unique index on email for fast user lookup and uniqueness
   - Index on username for search functionality
   - Compound index on (email, password) for login queries
   
2. SHARDING KEY:
   - If using MongoDB sharding, consider user_id as shard key
   - Ensures even distribution of users across shards
   - Login queries will be routed to correct shard
   
3. DATA MODELING:
   - Embedded document pattern (user data in single document)
   - Suitable for data accessed together
   - Alternative: Reference pattern for normalized data
   
4. MIGRATION TO MICROSERVICES:
   - This model belongs to Auth Service
   - Separate database: auth_db
   - Other services access user data via Auth Service API
   - Use User ID as foreign key reference
"""

from beanie import Document, Indexed
from pydantic import EmailStr, Field
from datetime import datetime
from typing import Optional
from bson import ObjectId


class User(Document):
    """
    User document model
    
    Attributes:
        email: Unique email address (indexed)
        username: Display name (indexed)
        hashed_password: Bcrypt hashed password
        full_name: Optional full name
        created_at: Account creation timestamp
        updated_at: Last update timestamp
        last_seen: Last activity timestamp (for online status)
    """
    
    email: Indexed(EmailStr, unique=True)  # Unique index for fast lookup
    username: Indexed(str)  # Index for search
    hashed_password: str
    full_name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_seen: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "users"  # MongoDB collection name
        
        # Indexes for performance
        indexes = [
            "email",
            "username",
            "last_seen"
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "john@example.com",
                "username": "johndoe",
                "full_name": "John Doe"
            }
        }
    
    def dict(self, *args, **kwargs):
        """Override dict to exclude sensitive data"""
        d = super().dict(*args, **kwargs)
        d.pop('hashed_password', None)  # Never expose password
        return d
