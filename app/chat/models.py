"""
Chat and Message Models

DATABASE DESIGN FOR MESSAGING:
============================================

1. CHAT COLLECTION:
   - Stores chat metadata
   - Participants list for quick access control
   - Can be extended for group chats
   
2. MESSAGE COLLECTION:
   - Stores individual messages
   - Indexed by chat_id for fast retrieval
   - Indexed by created_at for chronological ordering
   
3. INDEXING STRATEGY:
   - Compound index: (chat_id, created_at) for message retrieval
   - Index on sender_id for user's sent messages
   - Index on is_deleted for filtering
   
4. SCALABILITY CONSIDERATIONS:
   
   A. MESSAGE ARCHIVING:
      - Old messages can be archived to cold storage (S3, Glacier)
      - Keep recent messages (e.g., 90 days) in hot database
      - Reduces database size and improves query performance
   
   B. SHARDING STRATEGY:
      - Shard key: chat_id (all messages of a chat stay together)
      - Even distribution if users are evenly distributed
      - Range-based sharding for time-series queries
   
   C. TIME-SERIES OPTIMIZATION:
      - Messages are time-series data
      - Use MongoDB Time Series Collections (MongoDB 5.0+)
      - Better compression and query performance
   
   D. READ REPLICAS:
      - Route read queries to replica nodes
      - Primary handles writes only
      - Reduces load on primary database
   
5. SCHEMA DESIGN PATTERNS:
   
   A. CURRENT APPROACH (Reference Pattern):
      - Separate Message documents
      - Reference chat_id
      - Good for: Large number of messages, frequent updates
   
   B. ALTERNATIVE (Embedded Pattern):
      - Embed recent messages in Chat document
      - Archive old messages separately
      - Good for: Quick access to recent messages
      - Trade-off: Document size limit (16MB in MongoDB)
   
   C. BUCKET PATTERN:
      - Group messages into buckets (e.g., 100 messages per document)
      - Balance between embedded and reference patterns
      - Reduces number of documents while avoiding size limits

6. MIGRATION TO MICROSERVICES:
   - Chat Service: Manages chats and messages
   - Separate database: chat_db
   - Event-driven: Publish events when messages are sent
   - Other services subscribe to message events
"""

from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime
from typing import List, Optional
from bson import ObjectId


class Chat(Document):
    """
    Chat document model
    
    Represents a conversation between users (currently 1-on-1, extendable to groups)
    """
    
    participant_ids: List[str]  # List of user IDs
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_message: Optional[str] = None  # Preview of last message
    last_message_at: Optional[datetime] = None
    
    class Settings:
        name = "chats"
        indexes = [
            "participant_ids",
            "updated_at"
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "participant_ids": ["507f1f77bcf86cd799439011", "507f1f77bcf86cd799439012"],
                "created_at": "2024-01-01T00:00:00",
                "last_message": "Hello, how are you?"
            }
        }


class Message(Document):
    """
    Message document model
    
    Represents a single message in a chat
    """
    
    chat_id: Indexed(str)  # Reference to Chat
    sender_id: Indexed(str)  # Reference to User
    content: str
    message_type: str = "text"  # text, image, file, etc.
    file_id: Optional[str] = None  # Reference to FileMetadata if attached
    created_at: Indexed(datetime) = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_deleted: bool = False
    is_edited: bool = False
    read_by: List[str] = []  # List of user IDs who read the message
    
    class Settings:
        name = "messages"
        indexes = [
            "chat_id",
            "sender_id",
            "created_at",
            [("chat_id", 1), ("created_at", -1)],  # Compound index for efficient queries
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "chat_id": "507f1f77bcf86cd799439013",
                "sender_id": "507f1f77bcf86cd799439011",
                "content": "Hello, how are you?",
                "message_type": "text",
                "created_at": "2024-01-01T00:00:00"
            }
        }
