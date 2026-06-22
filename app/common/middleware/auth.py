"""
Authentication Middleware and Dependencies

FastAPI dependency injection for authentication and authorization.

DEPENDENCY INJECTION PATTERN:
- Reusable authentication logic
- Clean separation of concerns
- Easy to test and mock
- Type-safe with Pydantic

AUTHORIZATION PATTERNS:
- Role-Based Access Control (RBAC): Users have roles, roles have permissions
- Attribute-Based Access Control (ABAC): Fine-grained access based on attributes
- For this app, we use simple JWT-based authentication
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from app.common.utils import decode_access_token
from app.auth.models import User

# HTTP Bearer token security scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """
    Dependency to get current authenticated user from JWT token
    
    This dependency can be injected into any route that requires authentication.
    
    Example:
        @router.get("/profile")
        async def get_profile(current_user: User = Depends(get_current_user)):
            return current_user
    
    Args:
        credentials: HTTP Bearer token from request header
        
    Returns:
        Authenticated User object
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Extract token
    token = credentials.credentials
    
    # Decode token
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    # Extract user_id from token
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    # Fetch user from database
    user = await User.get(user_id)
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current active user
    
    Can be extended to check if user is banned, email verified, etc.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Active User object
        
    Raises:
        HTTPException: If user is inactive
    """
    # Can add additional checks here
    # For example: if not current_user.is_active: raise exception
    
    return current_user
