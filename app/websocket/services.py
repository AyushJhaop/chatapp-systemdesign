"""
WebSocket Connection Manager

Manages WebSocket connections for real-time features:
- Online users tracking
- Typing indicators
- Real-time message delivery

WEBSOCKET SCALABILITY:
============================================

1. CURRENT IMPLEMENTATION:
   - Single server handles all WebSocket connections
   - Connections stored in-memory
   - Good for: Development and small deployments
   
2. HORIZONTAL SCALING CHALLENGES:
   
   Problem: User A connects to Server 1, User B connects to Server 2
   How does Server 1 send message to User B?
   
   Solutions:
   
   A. STICKY SESSIONS (Session Affinity):
      - Load balancer routes user to same server
      - Simple but limits true load distribution
      - If server crashes, all connections lost
   
   B. REDIS PUB/SUB:
      - All servers subscribe to Redis channels
      - When Server 1 receives message, publishes to Redis
      - Server 2 receives from Redis and sends to User B
      - Enables true horizontal scaling
      - Implementation: Add Redis Pub/Sub to this manager
   
   C. MESSAGE QUEUE (RabbitMQ/Kafka):
      - Similar to Redis Pub/Sub but with persistence
      - Messages not lost if consumer is down
      - Better for guaranteed delivery
   
   D. DEDICATED WEBSOCKET SERVICE:
      - Separate service handles only WebSocket connections
      - Backend services publish to this service
      - Scales independently from API servers
      - Example: Socket.IO, Pusher, Ably

3. PRODUCTION ARCHITECTURE:

   Client <-> Load Balancer <-> WebSocket Servers <-> Redis Pub/Sub <-> API Servers <-> Database
   
   - WebSocket servers are stateful (maintain connections)
   - API servers are stateless (handle business logic)
   - Redis enables inter-server communication
   - Can scale each layer independently

4. MIGRATION PATH:
   - Step 1: Add Redis Pub/Sub to ConnectionManager
   - Step 2: Deploy multiple instances behind load balancer
   - Step 3: Extract to separate WebSocket service
   - Step 4: Use managed service (AWS API Gateway WebSocket, Azure SignalR)
"""

from typing import Dict, Set
from fastapi import WebSocket
from app.common.database import RedisClient
import logging
import json

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages active WebSocket connections
    
    IMPORTANT: This is an in-memory implementation.
    For production with multiple servers, implement Redis Pub/Sub.
    """
    
    def __init__(self):
        # user_id -> set of WebSocket connections
        # User can have multiple connections (multiple devices/tabs)
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """
        Connect a WebSocket for a user
        
        Args:
            websocket: WebSocket connection
            user_id: User ID
        """
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        
        self.active_connections[user_id].add(websocket)
        
        # Add to Redis online users set
        await RedisClient.add_to_set("online_users", user_id)
        
        logger.info(f"User {user_id} connected. Total connections: {len(self.active_connections[user_id])}")
    
    def disconnect(self, websocket: WebSocket, user_id: str):
        """
        Disconnect a WebSocket for a user
        
        Args:
            websocket: WebSocket connection
            user_id: User ID
        """
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            # If user has no more connections, remove from active users
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        logger.info(f"User {user_id} disconnected")
    
    async def send_personal_message(self, message: dict, user_id: str):
        """
        Send a message to a specific user (all their connections)
        
        Args:
            message: Message data (will be JSON serialized)
            user_id: Target user ID
        """
        if user_id in self.active_connections:
            # Send to all connections for this user
            disconnected = set()
            for websocket in self.active_connections[user_id]:
                try:
                    await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"Error sending message to user {user_id}: {e}")
                    disconnected.add(websocket)
            
            # Clean up disconnected websockets
            for ws in disconnected:
                self.active_connections[user_id].discard(ws)
    
    async def broadcast_to_chat(self, message: dict, chat_id: str, participant_ids: list):
        """
        Broadcast a message to all participants in a chat
        
        Args:
            message: Message data
            chat_id: Chat ID
            participant_ids: List of participant user IDs
        """
        for user_id in participant_ids:
            await self.send_personal_message(message, user_id)
    
    async def notify_typing(self, chat_id: str, user_id: str, participant_ids: list, is_typing: bool):
        """
        Notify chat participants about typing status
        
        Args:
            chat_id: Chat ID
            user_id: User who is typing
            participant_ids: List of participant user IDs
            is_typing: True if user started typing, False if stopped
        """
        # Store typing status in Redis with expiration
        redis_key = f"typing:{chat_id}:{user_id}"
        
        if is_typing:
            await RedisClient.set_value(redis_key, "1", expire=10)  # 10 seconds
        else:
            await RedisClient.delete_key(redis_key)
        
        # Notify other participants
        typing_event = {
            "type": "typing",
            "chat_id": chat_id,
            "user_id": user_id,
            "is_typing": is_typing
        }
        
        for participant_id in participant_ids:
            if participant_id != user_id:  # Don't notify the typing user
                await self.send_personal_message(typing_event, participant_id)
    
    def get_online_users(self) -> Set[str]:
        """
        Get set of currently online user IDs
        
        Returns:
            Set of user IDs
        """
        return set(self.active_connections.keys())
    
    async def broadcast_online_status(self, user_id: str, is_online: bool):
        """
        Broadcast user's online status to all connected users
        
        Args:
            user_id: User ID
            is_online: Online status
        """
        status_event = {
            "type": "user_status",
            "user_id": user_id,
            "is_online": is_online
        }
        
        # Broadcast to all connected users
        # In production, optimize this to only notify relevant users (friends, chat participants)
        for uid in self.get_online_users():
            if uid != user_id:
                await self.send_personal_message(status_event, uid)


# Global connection manager instance
connection_manager = ConnectionManager()
