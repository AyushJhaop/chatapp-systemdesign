"""
Redis Cache Client Module

Redis is used for caching frequently accessed data and real-time state management.

USE CASES IN ChatFlow:
- Online users tracking
- Active WebSocket connections
- Typing indicators
- Recent chat cache
- Session management
- Rate limiting

SCALABILITY CONSIDERATIONS:
============================================

1. REDIS CLUSTER (Horizontal Scaling):
   - Automatic data partitioning across multiple Redis nodes
   - 16,384 hash slots distributed across master nodes
   - Each master has replica nodes for high availability
   - Client-side routing to correct node based on key hash
   - Configuration: redis://node1:6379,node2:6379,node3:6379

2. REDIS SENTINEL (High Availability):
   - Monitoring: Checks if masters and replicas are working
   - Notification: Alert admins via API when something is wrong
   - Automatic Failover: Promotes replica to master if master fails
   - Configuration Provider: Clients ask Sentinel for current master address

3. CACHE EVICTION POLICIES:
   - LRU (Least Recently Used): Good for general caching
   - LFU (Least Frequently Used): Good for popular items
   - TTL (Time To Live): Automatic expiration
   - maxmemory-policy: Configure based on use case

4. CACHE STRATEGIES:
   - Cache-Aside (Lazy Loading): App checks cache first, loads from DB on miss
   - Write-Through: Write to cache and DB simultaneously
   - Write-Behind: Write to cache immediately, async write to DB
   - We use Cache-Aside pattern in this application

5. DISTRIBUTED CACHE CONSIDERATIONS:
   - Cache invalidation is complex in distributed systems
   - Use Pub/Sub for cache invalidation across multiple app servers
   - Consider eventual consistency tradeoffs
   - Implement cache warming strategies for critical data

6. MIGRATION TO MICROSERVICES:
   - Central Redis cluster shared across services OR
   - Service-specific Redis instances for isolation
   - Implement Redis Pub/Sub for inter-service communication
"""

import redis.asyncio as redis
from app.common.config import settings
import logging
import json
from typing import Optional, Any

logger = logging.getLogger(__name__)


class RedisClient:
    """Redis client manager with helper methods"""
    
    client: redis.Redis = None
    
    @classmethod
    async def connect_redis(cls):
        """Establish Redis connection"""
        try:
            cls.client = await redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                password=settings.redis_password if settings.redis_password else None,
                decode_responses=True,  # Automatically decode bytes to strings
                socket_connect_timeout=5,
                socket_keepalive=True,
            )
            
            # Test connection
            await cls.client.ping()
            logger.info("✅ Connected to Redis successfully")
            
        except Exception as e:
            logger.error(f"❌ Redis connection failed: {e}")
            raise
    
    @classmethod
    async def close_redis(cls):
        """Close Redis connection"""
        if cls.client:
            await cls.client.close()
            logger.info("🔌 Redis connection closed")
    
    # Helper methods for common operations
    
    @classmethod
    async def set_value(cls, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """
        Set a key-value pair with optional expiration
        
        Args:
            key: Cache key
            value: Value to store (will be JSON serialized if not string)
            expire: Expiration time in seconds
        """
        try:
            if not isinstance(value, str):
                value = json.dumps(value)
            
            if expire:
                await cls.client.setex(key, expire, value)
            else:
                await cls.client.set(key, value)
            return True
        except Exception as e:
            logger.error(f"Redis SET error: {e}")
            return False
    
    @classmethod
    async def get_value(cls, key: str) -> Optional[Any]:
        """Get value by key"""
        try:
            value = await cls.client.get(key)
            if value:
                try:
                    return json.loads(value)
                except:
                    return value
            return None
        except Exception as e:
            logger.error(f"Redis GET error: {e}")
            return None
    
    @classmethod
    async def delete_key(cls, key: str) -> bool:
        """Delete a key"""
        try:
            await cls.client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Redis DELETE error: {e}")
            return False
    
    @classmethod
    async def add_to_set(cls, key: str, value: str) -> bool:
        """Add value to a set"""
        try:
            await cls.client.sadd(key, value)
            return True
        except Exception as e:
            logger.error(f"Redis SADD error: {e}")
            return False
    
    @classmethod
    async def remove_from_set(cls, key: str, value: str) -> bool:
        """Remove value from a set"""
        try:
            await cls.client.srem(key, value)
            return True
        except Exception as e:
            logger.error(f"Redis SREM error: {e}")
            return False
    
    @classmethod
    async def get_set_members(cls, key: str) -> set:
        """Get all members of a set"""
        try:
            return await cls.client.smembers(key)
        except Exception as e:
            logger.error(f"Redis SMEMBERS error: {e}")
            return set()
    
    @classmethod
    async def is_member(cls, key: str, value: str) -> bool:
        """Check if value is member of set"""
        try:
            return await cls.client.sismember(key, value)
        except Exception as e:
            logger.error(f"Redis SISMEMBER error: {e}")
            return False


# Helper function for dependency injection
def get_redis() -> redis.Redis:
    """Get Redis client instance"""
    return RedisClient.client
