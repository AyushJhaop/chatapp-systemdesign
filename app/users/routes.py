"""
User API Routes
"""

from fastapi import APIRouter, Depends, status
from app.users.schemas import UpdateProfileRequest, UserProfileResponse
from app.users.services import UserService
from app.auth.models import User
from app.common.middleware import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/{user_id}", response_model=UserProfileResponse)
async def get_user(user_id: str, current_user: User = Depends(get_current_user)):
    """
    Get user profile by ID
    
    Requires authentication.
    Returns user profile with online status.
    """
    user = await UserService.get_user_by_id(user_id)
    is_online = await UserService.is_user_online(user_id)
    
    return UserProfileResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        created_at=user.created_at,
        last_seen=user.last_seen,
        is_online=is_online
    )


@router.put("/profile", response_model=UserProfileResponse)
async def update_profile(
    update_data: UpdateProfileRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Update current user's profile
    
    Requires authentication.
    Can update username and full_name.
    """
    updated_user = await UserService.update_profile(current_user, update_data)
    is_online = await UserService.is_user_online(str(updated_user.id))
    
    return UserProfileResponse(
        id=str(updated_user.id),
        email=updated_user.email,
        username=updated_user.username,
        full_name=updated_user.full_name,
        created_at=updated_user.created_at,
        last_seen=updated_user.last_seen,
        is_online=is_online
    )


@router.post("/last-seen", status_code=status.HTTP_204_NO_CONTENT)
async def update_last_seen(current_user: User = Depends(get_current_user)):
    """
    Update user's last seen timestamp
    
    Call this endpoint periodically to maintain online status.
    """
    await UserService.update_last_seen(str(current_user.id))
