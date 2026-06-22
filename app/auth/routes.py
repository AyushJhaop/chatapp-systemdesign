"""
Authentication API Routes

REST API endpoints for authentication operations.

REST API DESIGN:
- POST /auth/register: Create new user
- POST /auth/login: Authenticate user
- GET /auth/me: Get current user

HTTP STATUS CODES:
- 200: Success
- 201: Created
- 400: Bad Request
- 401: Unauthorized
- 404: Not Found
- 500: Internal Server Error
"""

from fastapi import APIRouter, Depends, status
from app.auth.schemas import UserRegisterRequest, UserLoginRequest, TokenResponse, UserResponse
from app.auth.services import AuthService
from app.auth.models import User
from app.common.middleware import get_current_user
from datetime import datetime

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegisterRequest):
    """
    Register a new user
    
    - **email**: Valid email address (unique)
    - **username**: Alphanumeric username (unique)
    - **password**: Minimum 6 characters
    - **full_name**: Optional full name
    
    Returns access token for immediate login after registration.
    """
    # Register user
    user = await AuthService.register_user(user_data)
    
    # Auto-login: Generate token
    login_request = UserLoginRequest(email=user_data.email, password=user_data.password)
    token_response = await AuthService.login_user(login_request)
    
    return token_response


@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLoginRequest):
    """
    Login user and get access token
    
    - **email**: Registered email address
    - **password**: User password
    
    Returns JWT access token for authenticated requests.
    Use this token in Authorization header: Bearer <token>
    """
    return await AuthService.login_user(login_data)


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user profile
    
    Requires authentication token in header:
    Authorization: Bearer <token>
    
    Returns current user information.
    """
    # Update last_seen
    current_user.last_seen = datetime.utcnow()
    await current_user.save()
    
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        created_at=current_user.created_at,
        last_seen=current_user.last_seen
    )
