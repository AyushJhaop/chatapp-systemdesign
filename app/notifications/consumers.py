"""
Notification Consumer

RabbitMQ consumer that processes notification events.

This runs as a background task in the FastAPI application.
In production, this could be a separate service/process.

CONSUMER IMPLEMENTATION:
- Listens to notification queue
- Processes events asynchronously
- In this demo, just logs the events
- Can be extended to send:
  * Push notifications (Firebase, OneSignal)
  * Email notifications (SendGrid, AWS SES)
  * SMS notifications (Twilio, AWS SNS)
  * In-app notifications
"""

import aio_pika
from app.common.config import settings
import logging
import json
import asyncio

logger = logging.getLogger(__name__)


class NotificationConsumer:
    """Consumer for processing notification events"""
    
    def __init__(self):
        self.connection = None
        self.channel = None
        self.queue = None
    
    async def connect(self):
        """Establish RabbitMQ connection for consumer"""
        try:
            self.connection = await aio_pika.connect_robust(
                settings.rabbitmq_url,
                timeout=10
            )
            self.channel = await self.connection.channel()
            
            # Set prefetch count (number of messages to process concurrently)
            await self.channel.set_qos(prefetch_count=10)
            
            # Get queue
            self.queue = await self.channel.declare_queue(
                settings.notification_queue,
                durable=True
            )
            
            logger.info("✅ Notification consumer connected to RabbitMQ")
            
        except Exception as e:
            logger.error(f"❌ Consumer connection failed: {e}")
            raise
    
    async def process_message(self, message: aio_pika.IncomingMessage):
        """
        Process a notification message
        
        Args:
            message: RabbitMQ message
        """
        async with message.process():
            try:
                # Parse message body
                body = json.loads(message.body.decode())
                event_type = body.get("event_type")
                data = body.get("data")
                
                logger.info(f"📬 Processing notification: {event_type}")
                logger.info(f"Data: {data}")
                
                # Process based on event type
                if event_type == "new_message":
                    await self._handle_new_message(data)
                elif event_type == "user_online":
                    await self._handle_user_online(data)
                else:
                    logger.warning(f"Unknown event type: {event_type}")
                
                # Message is automatically acknowledged when exiting 'async with' block
                
            except Exception as e:
                logger.error(f"Error processing notification: {e}")
                # Message will be requeued if processing fails
    
    async def _handle_new_message(self, data: dict):
        """
        Handle new message notification
        
        In production, this would:
        - Send push notification to recipient's devices
        - Send email if user has email notifications enabled
        - Update notification badge count
        - Store in-app notification
        """
        chat_id = data.get("chat_id")
        sender_id = data.get("sender_id")
        recipient_ids = data.get("recipient_ids", [])
        content = data.get("content", "")
        
        logger.info(f"New message in chat {chat_id} from {sender_id}")
        logger.info(f"Recipients: {recipient_ids}")
        logger.info(f"Content preview: {content}")
        
        # Simulate notification sending
        for recipient_id in recipient_ids:
            logger.info(f"📱 [SIMULATED] Push notification sent to user {recipient_id}")
            # In production: send_push_notification(recipient_id, content)
    
    async def _handle_user_online(self, data: dict):
        """Handle user online status notification"""
        user_id = data.get("user_id")
        is_online = data.get("is_online")
        
        logger.info(f"User {user_id} is {'online' if is_online else 'offline'}")
        # In production: update online status, notify friends, etc.
    
    async def start_consuming(self):
        """Start consuming messages from queue"""
        logger.info("🎧 Starting notification consumer...")
        
        try:
            await self.queue.consume(self.process_message)
            logger.info("✅ Notification consumer started")
            
            # Keep consumer running
            await asyncio.Future()
            
        except Exception as e:
            logger.error(f"Consumer error: {e}")
    
    async def close(self):
        """Close consumer connection"""
        if self.connection:
            await self.connection.close()
            logger.info("🔌 Consumer connection closed")


# Global consumer instance
notification_consumer = NotificationConsumer()
