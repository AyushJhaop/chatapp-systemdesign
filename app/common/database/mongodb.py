"""
MongoDB Database Connection Module

This module manages MongoDB connections using Motor (async driver) and Beanie ODM.
Beanie provides Pydantic-based ODM for MongoDB with async support.

SCALABILITY CONSIDERATIONS:
============================================

1. CONNECTION POOLING:
   - Motor automatically manages connection pooling
   - Default pool size: 100 connections
   - In production, tune maxPoolSize based on expected concurrent requests

2. REPLICA SET (High Availability):
   - MongoDB Replica Set provides redundancy and automatic failover
   - Configuration: mongodb://host1:27017,host2:27017,host3:27017/?replicaSet=rs0
   - One Primary (writes) and multiple Secondaries (reads)
   - Automatic failover if Primary goes down
   - Read Preference: Configure read operations to route to secondaries

3. SHARDING (Horizontal Scaling):
   - Distribute data across multiple machines
   - Required when data exceeds single server capacity (>2TB typically)
   - Shard Key selection is critical (e.g., user_id, chat_id)
   - MongoDB automatically balances data across shards
   - Architecture: Mongos Router -> Config Servers -> Shard Servers

4. INDEXES:
   - Create indexes on frequently queried fields
   - Compound indexes for multi-field queries
   - Index on: user_id, chat_id, created_at, etc.
   - Monitor index usage with explain() queries

5. MIGRATION TO MICROSERVICES:
   - Each module can have its own database instance
   - Auth Service -> auth_db
   - Chat Service -> chat_db
   - User Service -> user_db
   - Implement Database-per-Service pattern for complete isolation
"""

from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.common.config import settings
import logging

logger = logging.getLogger(__name__)


class MongoDB:
    """MongoDB connection manager"""
    
    client: AsyncIOMotorClient = None
    
    @classmethod
    async def connect_db(cls):
        """
        Establish MongoDB connection
        
        PRODUCTION ENHANCEMENTS:
        - Add connection retry logic
        - Configure connection timeout
        - Set up connection monitoring
        - Enable SSL/TLS for secure connections
        """
        try:
            cls.client = AsyncIOMotorClient(
                settings.mongodb_url,
                maxPoolSize=100,  # Connection pool size
                minPoolSize=10,
                serverSelectionTimeoutMS=5000,  # 5 second timeout
            )
            
            # Import all models for Beanie initialization
            from app.auth.models import User
            from app.chat.models import Chat, Message
            from app.files.models import FileMetadata
            
            # Initialize Beanie with all document models
            await init_beanie(
                database=cls.client[settings.mongodb_db_name],
                document_models=[User, Chat, Message, FileMetadata]
            )
            
            logger.info("✅ Connected to MongoDB successfully")
            
        except Exception as e:
            logger.error(f"❌ MongoDB connection failed: {e}")
            raise
    
    @classmethod
    async def close_db(cls):
        """Close MongoDB connection"""
        if cls.client:
            cls.client.close()
            logger.info("🔌 MongoDB connection closed")


# Helper function to get database instance
def get_database():
    """
    Returns the database instance
    Used for dependency injection in FastAPI routes
    """
    return MongoDB.client[settings.mongodb_db_name]
