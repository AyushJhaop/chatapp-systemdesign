"""
Chat Service Layer

Handles all chat and messaging business logic.

MESSAGE QUEUE INTEGRATION:
- Publishes notification events to RabbitMQ when messages are sent
- Decouples message delivery from notification sending
- Enables asynchronous processing
"""

from typing import List, Optional
from fastapi import HTTPException, status
from app.chat.models import Chat, Message
from app.chat.schemas import CreateChatRequest, SendMessageRequest
from app.auth.models import User
from app.common.database import RedisClient
from datetime import datetime
import logging
import json

logger = logging.getLogger(__name__)


class ChatService:
    """Service class for chat operations"""
    
    @staticmethod
    async def create_or_get_chat(user_id: str, other_user_id: str) -> Chat:
        """
        Create a new chat or return existing chat between two users
        
        Args:
            user_id: Current user ID
            other_user_id: Other participant ID
            
        Returns:
            Chat object
        """
        # Check if other user exists
        other_user = await User.get(other_user_id)
        if not other_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check if chat already exists
        existing_chat = await Chat.find_one(
            Chat.participant_ids.all([user_id, other_user_id])
        )
        
        if existing_chat:
            return existing_chat
        
        # Create new chat
        chat = Chat(participant_ids=[user_id, other_user_id])
        await chat.insert()
        
        logger.info(f"Chat created between {user_id} and {other_user_id}")
        return chat
    
    @staticmethod
    async def get_user_chats(user_id: str) -> List[Chat]:
        """
        Get all chats for a user
        
        Args:
            user_id: User ID
            
        Returns:
            List of Chat objects
        """
        chats = await Chat.find(
            Chat.participant_ids == user_id
        ).sort(-Chat.updated_at).to_list()
        
        return chats
    
    @staticmethod
    async def send_message(
        chat_id: str,
        sender_id: str,
        message_data: SendMessageRequest,
        rabbitmq_channel=None
    ) -> Message:
        """
        Send a message in a chat
        
        Args:
            chat_id: Chat ID
            sender_id: Sender user ID
            message_data: Message content and metadata
            rabbitmq_channel: RabbitMQ channel for publishing notifications
            
        Returns:
            Created Message object
        """
        # Verify chat exists and user is participant
        chat = await Chat.get(chat_id)
        if not chat:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat not found"
            )
        
        if sender_id not in chat.participant_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a participant in this chat"
            )
        
        # Create message
        message = Message(
            chat_id=chat_id,
            sender_id=sender_id,
            content=message_data.content,
            message_type=message_data.message_type,
            file_id=message_data.file_id
        )
        await message.insert()
        
        # Update chat's last message
        chat.last_message = message_data.content[:100]  # Preview
        chat.last_message_at = message.created_at
        chat.updated_at = datetime.utcnow()
        await chat.save()
        
        # Cache recent message in Redis
        await RedisClient.set_value(
            f"chat:lastmsg:{chat_id}",
            message_data.content[:100],
            expire=3600  # 1 hour
        )
        
        # Publish notification event to RabbitMQ
        if rabbitmq_channel:
            notification_event = {
                "type": "new_message",
                "chat_id": chat_id,
                "message_id": str(message.id),
                "sender_id": sender_id,
                "recipient_ids": [uid for uid in chat.participant_ids if uid != sender_id],
                "content": message_data.content[:50],
                "timestamp": datetime.utcnow().isoformat()
            }
            
            try:
                await rabbitmq_channel.default_exchange.publish(
                    aio_pika.Message(body=json.dumps(notification_event).encode()),
                    routing_key="notifications"
                )
                logger.info(f"Notification event published for message {message.id}")
            except Exception as e:
                logger.error(f"Failed to publish notification: {e}")
        
        logger.info(f"Message sent in chat {chat_id} by user {sender_id}")
        return message
    
    @staticmethod
    async def get_messages(
        chat_id: str,
        user_id: str,
        limit: int = 50,
        skip: int = 0
    ) -> List[Message]:
        """
        Get messages from a chat
        
        Args:
            chat_id: Chat ID
            user_id: Current user ID (for access control)
            limit: Number of messages to retrieve
            skip: Number of messages to skip (pagination)
            
        Returns:
            List of Message objects
        """
        # Verify user is participant
        chat = await Chat.get(chat_id)
        if not chat:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat not found"
            )
        
        if user_id not in chat.participant_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a participant in this chat"
            )
        
        # Get messages
        messages = await Message.find(
            Message.chat_id == chat_id,
            Message.is_deleted == False
        ).sort(-Message.created_at).skip(skip).limit(limit).to_list()
        
        return messages
    
    @staticmethod
    async def delete_message(message_id: str, user_id: str) -> bool:
        """
        Soft delete a message
        
        Args:
            message_id: Message ID
            user_id: User ID (only sender can delete)
            
        Returns:
            True if deleted successfully
        """
        message = await Message.get(message_id)
        if not message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found"
            )
        
        if message.sender_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own messages"
            )
        
        message.is_deleted = True
        message.updated_at = datetime.utcnow()
        await message.save()
        
        logger.info(f"Message {message_id} deleted by user {user_id}")
        return True
    
    @staticmethod
    async def mark_messages_as_read(message_ids: List[str], user_id: str):
        """
        Mark messages as read by user
        
        Args:
            message_ids: List of message IDs
            user_id: User ID
        """
        for message_id in message_ids:
            message = await Message.get(message_id)
            if message and user_id not in message.read_by:
                message.read_by.append(user_id)
                await message.save()
        
        logger.info(f"User {user_id} marked {len(message_ids)} messages as read")
    
    @staticmethod
    async def get_unread_count(chat_id: str, user_id: str) -> int:
        """
        Get count of unread messages in a chat
        
        Args:
            chat_id: Chat ID
            user_id: Current user ID
            
        Returns:
            Number of unread messages
        """
        count = await Message.find(
            Message.chat_id == chat_id,
            Message.sender_id != user_id,  # Not sent by current user
            Message.read_by.not_in([user_id]),  # Not read by current user
            Message.is_deleted == False
        ).count()
        
        return count


# Import for RabbitMQ (lazy import to avoid circular dependency)
import aio_pika
