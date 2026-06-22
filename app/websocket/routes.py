"""
WebSocket API Routes

Real-time communication endpoints.

WEBSOCKET PROTOCOL:
==================

Client -> Server Messages:
- {"type": "ping"}: Keep-alive ping
- {"type": "typing", "chat_id": "...", "is_typing": true/false}: Typing indicator
- {"type": "message", "chat_id": "...", "content": "..."}: Send message (alternative to REST API)

Server -> Client Messages:
- {"type": "pong"}: Ping response
- {"type": "typing", "chat_id": "...", "user_id": "...", "is_typing": true/false}: Someone is typing
- {"type": "new_message", "message": {...}}: New message received
- {"type": "user_status", "user_id": "...", "is_online": true/false}: User online status
- {"type": "error", "message": "..."}: Error message

AUTHENTICATION:
- Pass JWT token as query parameter: /ws?token=<jwt_token>
- Validate token before accepting connection
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from app.websocket.services import connection_manager
from app.common.utils import decode_access_token
from app.auth.models import User
from app.users.services import UserService
import logging
import json

router = APIRouter(tags=["WebSocket"])

logger = logging.getLogger(__name__)


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...)
):
    """
    WebSocket endpoint for real-time communication
    
    Connection URL: ws://localhost:8000/ws?token=<your_jwt_token>
    
    Features:
    - Real-time message delivery
    - Typing indicators
    - Online status updates
    - Ping/pong for connection health
    
    Authentication:
    - Pass JWT token as query parameter
    - Connection rejected if token is invalid
    """
    
    # Authenticate user from token
    payload = decode_access_token(token)
    if not payload:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    user_id = payload.get("sub")
    if not user_id:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    # Verify user exists
    user = await User.get(user_id)
    if not user:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    # Accept connection
    await connection_manager.connect(websocket, user_id)
    
    # Update user's last seen
    await UserService.update_last_seen(user_id)
    
    # Broadcast online status
    await connection_manager.broadcast_online_status(user_id, is_online=True)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                message_type = message.get("type")
                
                # Handle different message types
                if message_type == "ping":
                    # Respond to ping with pong
                    await websocket.send_json({"type": "pong"})
                    
                    # Update last seen
                    await UserService.update_last_seen(user_id)
                
                elif message_type == "typing":
                    # Handle typing indicator
                    chat_id = message.get("chat_id")
                    is_typing = message.get("is_typing", False)
                    
                    if chat_id:
                        # Get chat participants
                        from app.chat.models import Chat
                        chat = await Chat.get(chat_id)
                        if chat and user_id in chat.participant_ids:
                            await connection_manager.notify_typing(
                                chat_id,
                                user_id,
                                chat.participant_ids,
                                is_typing
                            )
                
                else:
                    # Unknown message type
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Unknown message type: {message_type}"
                    })
            
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON"
                })
            except Exception as e:
                logger.error(f"Error processing WebSocket message: {e}")
                await websocket.send_json({
                    "type": "error",
                    "message": "Internal server error"
                })
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for user {user_id}")
    
    finally:
        # Clean up connection
        connection_manager.disconnect(websocket, user_id)
        
        # Remove from online users if no more connections
        if user_id not in connection_manager.get_online_users():
            await RedisClient.remove_from_set("online_users", user_id)
            
            # Broadcast offline status
            await connection_manager.broadcast_online_status(user_id, is_online=False)


# Import Redis client
from app.common.database import RedisClient
