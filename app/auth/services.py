"""
Authentication Service Layer

Business logic for authentication operations.

SERVICE LAYER PATTERN:
- Separates business logic from API routes
- Reusable across different interfaces (REST, GraphQL, gRPC)
- Easy to test independently
- Single Responsibility Principle

REPOSITORY PATTERN (implicit with Beanie):
- Data access abstraction
- Can switch database without changing business logic
- Beanie ODM provides repository-like interface
"""

from typing import Optional
from fastapi import HTTPException, status
from app.auth.models import User
from app.auth.schemas import UserRegisterRequest, UserLoginRequest, TokenResponse
from app.common.utils import hash_password, verify_password, create_access_token
from datetime import timedelta
from app.common.config import settings
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """Service class for authentication operations"""
    
    @staticmethod
    async def register_user(user_data: UserRegisterRequest) -> User:
        """
        Register a new user
        
        Args:
            user_data: User registration data
            
        Returns:
            Created User object
            
        Raises:
            HTTPException: If email or username already exists
        """
        # Check if user already exists
        existing_user = await User.find_one(User.email == user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        existing_username = await User.find_one(User.username == user_data.username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Hash password
        hashed_password = hash_password(user_data.password)
        
        # Create user
        user = User(
            email=user_data.email,
            username=user_data.username,
            hashed_password=hashed_password,
            full_name=user_data.full_name
        )
        
        await user.insert()
        logger.info(f"User registered: {user.email}")
        
        return user
    
    @staticmethod
    async def login_user(login_data: UserLoginRequest) -> TokenResponse:
        """
        Authenticate user and generate access token
        
        Args:
            login_data: User login credentials
            
        Returns:
            Token response with access token
            
        Raises:
            HTTPException: If credentials are invalid
        """
        # Find user by email
        user = await User.find_one(User.email == login_data.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Verify password
        if not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Create access token
        access_token = create_access_token(
            data={"sub": str(user.id)},
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )
        
        logger.info(f"User logged in: {user.email}")
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user_id=str(user.id),
            username=user.username,
            email=user.email
        )
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[User]:
        """
        Get user by ID
        
        Args:
            user_id: User ID
            
        Returns:
            User object or None
        """
        return await User.get(user_id)
