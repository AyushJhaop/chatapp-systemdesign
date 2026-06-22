"""
Chat API Routes
"""

from fastapi import APIRouter, Depends, Query, Request
from typing import List
from app.chat.schemas import (
    CreateChatRequest,
    SendMessageRequest,
    MessageResponse,
    ChatResponse,
    ReadReceiptRequest
)
from app.chat.services import ChatService
from app.auth.models import User
from app.common.middleware import get_current_user

router = APIRouter(prefix="/chats", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def create_chat(
    chat_data: CreateChatRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Create a new chat or get existing chat with another user
    
    - **participant_id**: ID of the other user
    
    Returns chat object.
    """
    chat = await ChatService.create_or_get_chat(
        str(current_user.id),
        chat_data.participant_id
    )
    
    # Get participant usernames
    participant_usernames = []
    for user_id in chat.participant_ids:
        user = await User.get(user_id)
        if user:
            participant_usernames.append(user.username)
    
    unread_count = await ChatService.get_unread_count(str(chat.id), str(current_user.id))
    
    return ChatResponse(
        id=str(chat.id),
        participant_ids=chat.participant_ids,
        participant_usernames=participant_usernames,
        created_at=chat.created_at,
        last_message=chat.last_message,
        last_message_at=chat.last_message_at,
        unread_count=unread_count
    )


@router.get("", response_model=List[ChatResponse])
async def get_user_chats(current_user: User = Depends(get_current_user)):
    """
    Get all chats for current user
    
    Returns list of chats ordered by most recent activity.
    """
    chats = await ChatService.get_user_chats(str(current_user.id))
    
    chat_responses = []
    for chat in chats:
        # Get participant usernames
        participant_usernames = []
        for user_id in chat.participant_ids:
            user = await User.get(user_id)
            if user:
                participant_usernames.append(user.username)
        
        unread_count = await ChatService.get_unread_count(str(chat.id), str(current_user.id))
        
        chat_responses.append(ChatResponse(
            id=str(chat.id),
            participant_ids=chat.participant_ids,
            participant_usernames=participant_usernames,
            created_at=chat.created_at,
            last_message=chat.last_message,
            last_message_at=chat.last_message_at,
            unread_count=unread_count
        ))
    
    return chat_responses


@router.post("/{chat_id}/messages", response_model=MessageResponse)
async def send_message(
    chat_id: str,
    message_data: SendMessageRequest,
    request: Request,
    current_user: User = Depends(get_current_user)
):
    """
    Send a message in a chat
    
    - **content**: Message text (1-5000 characters)
    - **message_type**: Type of message (text, image, file)
    - **file_id**: Optional file ID if attaching a file
    
    Returns created message.
    Publishes notification event to RabbitMQ.
    """
    # Get RabbitMQ channel from app state (if available)
    rabbitmq_channel = getattr(request.app.state, "rabbitmq_channel", None)
    
    message = await ChatService.send_message(
        chat_id,
        str(current_user.id),
        message_data,
        rabbitmq_channel
    )
    
    return MessageResponse(
        id=str(message.id),
        chat_id=message.chat_id,
        sender_id=message.sender_id,
        sender_username=current_user.username,
        content=message.content,
        message_type=message.message_type,
        file_id=message.file_id,
        created_at=message.created_at,
        is_edited=message.is_edited,
        is_deleted=message.is_deleted,
        read_by=message.read_by
    )


@router.get("/{chat_id}/messages", response_model=List[MessageResponse])
async def get_messages(
    chat_id: str,
    limit: int = Query(50, ge=1, le=100),
    skip: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user)
):
    """
    Get messages from a chat
    
    - **limit**: Number of messages to retrieve (1-100, default 50)
    - **skip**: Number of messages to skip for pagination (default 0)
    
    Returns list of messages in reverse chronological order (newest first).
    """
    messages = await ChatService.get_messages(
        chat_id,
        str(current_user.id),
        limit,
        skip
    )
    
    message_responses = []
    for message in messages:
        sender = await User.get(message.sender_id)
        sender_username = sender.username if sender else "Unknown"
        
        message_responses.append(MessageResponse(
            id=str(message.id),
            chat_id=message.chat_id,
            sender_id=message.sender_id,
            sender_username=sender_username,
            content=message.content,
            message_type=message.message_type,
            file_id=message.file_id,
            created_at=message.created_at,
            is_edited=message.is_edited,
            is_deleted=message.is_deleted,
            read_by=message.read_by
        ))
    
    return message_responses


@router.delete("/{chat_id}/messages/{message_id}")
async def delete_message(
    chat_id: str,
    message_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Delete a message (soft delete)
    
    Only the sender can delete their own messages.
    """
    await ChatService.delete_message(message_id, str(current_user.id))
    return {"message": "Message deleted successfully"}


@router.post("/{chat_id}/read", status_code=204)
async def mark_as_read(
    chat_id: str,
    read_data: ReadReceiptRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Mark messages as read
    
    - **message_ids**: List of message IDs to mark as read
    
    Used for read receipts feature.
    """
    await ChatService.mark_messages_as_read(read_data.message_ids, str(current_user.id))
