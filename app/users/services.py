"""
User Service Layer
"""

from typing import Optional
from fastapi import HTTPException, status
from app.auth.models import User
from app.users.schemas import UpdateProfileRequest
from app.common.database import RedisClient
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class UserService:
    """Service class for user operations"""
    
    ONLINE_THRESHOLD_MINUTES = 5  # User is online if seen within 5 minutes
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[User]:
        """Get user by ID"""
        user = await User.get(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user
    
    @staticmethod
    async def update_profile(user: User, update_data: UpdateProfileRequest) -> User:
        """
        Update user profile
        
        Args:
            user: Current user object
            update_data: Profile update data
            
        Returns:
            Updated user object
        """
        # Check if username is taken (if being updated)
        if update_data.username and update_data.username != user.username:
            existing = await User.find_one(User.username == update_data.username)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )
            user.username = update_data.username
        
        if update_data.full_name is not None:
            user.full_name = update_data.full_name
        
        user.updated_at = datetime.utcnow()
        await user.save()
        
        logger.info(f"Profile updated for user: {user.email}")
        return user
    
    @staticmethod
    async def update_last_seen(user_id: str):
        """
        Update user's last seen timestamp
        
        Also updates online status in Redis cache
        """
        user = await User.get(user_id)
        if user:
            user.last_seen = datetime.utcnow()
            await user.save()
            
            # Update online status in Redis
            await RedisClient.add_to_set("online_users", user_id)
            await RedisClient.set_value(
                f"user:lastseen:{user_id}",
                datetime.utcnow().isoformat(),
                expire=300  # 5 minutes
            )
    
    @staticmethod
    async def is_user_online(user_id: str) -> bool:
        """
        Check if user is online
        
        User is considered online if:
        1. Present in Redis online_users set
        2. Last seen within threshold
        """
        # Check Redis cache first
        is_online = await RedisClient.is_member("online_users", user_id)
        if is_online:
            return True
        
        # Fallback to database
        user = await User.get(user_id)
        if user:
            time_diff = datetime.utcnow() - user.last_seen
            return time_diff < timedelta(minutes=UserService.ONLINE_THRESHOLD_MINUTES)
        
        return False
