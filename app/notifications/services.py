"""
Notification Service

RabbitMQ producer for publishing notification events.

RABBITMQ IN DISTRIBUTED SYSTEMS:
============================================

1. MESSAGE QUEUE BENEFITS:
   - Asynchronous Processing: Don't block API response
   - Decoupling: Producer doesn't need to know about consumers
   - Load Leveling: Handle traffic spikes smoothly
   - Reliability: Messages persisted until processed
   - Scalability: Multiple consumers can process in parallel

2. RABBITMQ CONCEPTS:
   
   A. EXCHANGE:
      - Receives messages from producers
      - Routes messages to queues based on routing rules
      - Types: direct, topic, fanout, headers
      
   B. QUEUE:
      - Stores messages until consumed
      - Can be durable (survives broker restart)
      - Can have multiple consumers
      
   C. ROUTING KEY:
      - Used by exchange to route messages
      - Pattern matching for topic exchanges
   
3. OUR IMPLEMENTATION:
   - Simple direct exchange (default)
   - One queue: "notifications"
   - Producer: Chat service (publishes on new message)
   - Consumer: Notification service (processes and logs)

4. PRODUCTION ENHANCEMENTS:
   
   A. DEAD LETTER QUEUE:
      - Failed messages go to DLQ
      - Can be retried or analyzed
      
   B. MESSAGE PRIORITY:
      - High priority for important notifications
      - Low priority for bulk notifications
      
   C. MESSAGE PERSISTENCE:
      - Durable queues and persistent messages
      - Survive broker restart
      
   D. CONSUMER ACKNOWLEDGMENT:
      - Manual ack after processing
      - Ensures no message loss
   
   E. PREFETCH COUNT:
      - Limit messages per consumer
      - Fair distribution across consumers

5. SCALING PATTERNS:
   
   A. COMPETING CONSUMERS:
      - Multiple consumers on same queue
      - RabbitMQ distributes messages round-robin
      - Horizontal scaling of consumers
      
   B. WORK QUEUES:
      - Long-running tasks distributed across workers
      - Each message processed by one worker
      
   C. PUB/SUB:
      - Fanout exchange broadcasts to all subscribers
      - Multiple services can react to same event

6. ALTERNATIVE TECHNOLOGIES:
   - Apache Kafka: Better for high-throughput event streaming
   - AWS SQS: Managed message queue service
   - Redis Pub/Sub: Lightweight but no persistence
   - Google Cloud Pub/Sub: Managed service with global scale

7. MIGRATION TO MICROSERVICES:
   - Event-driven architecture
   - Services communicate via events
   - Loose coupling between services
   - Example: Message Service publishes "message.sent" event
            Notification Service subscribes and sends push notification
            Analytics Service subscribes and logs metrics
"""

import aio_pika
from app.common.config import settings
import logging
import json

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for publishing notification events to RabbitMQ"""
    
    connection = None
    channel = None
    
    @classmethod
    async def connect(cls):
        """Establish RabbitMQ connection"""
        try:
            cls.connection = await aio_pika.connect_robust(
                settings.rabbitmq_url,
                timeout=10
            )
            cls.channel = await cls.connection.channel()
            
            # Declare queue (idempotent - creates if doesn't exist)
            await cls.channel.declare_queue(
                settings.notification_queue,
                durable=True  # Queue survives broker restart
            )
            
            logger.info("✅ Connected to RabbitMQ successfully")
            
        except Exception as e:
            logger.error(f"❌ RabbitMQ connection failed: {e}")
            raise
    
    @classmethod
    async def close(cls):
        """Close RabbitMQ connection"""
        if cls.connection:
            await cls.connection.close()
            logger.info("🔌 RabbitMQ connection closed")
    
    @classmethod
    async def publish_notification(cls, event_type: str, data: dict):
        """
        Publish a notification event
        
        Args:
            event_type: Type of notification (new_message, user_online, etc.)
            data: Event data
        """
        if not cls.channel:
            logger.error("RabbitMQ channel not initialized")
            return
        
        notification = {
            "event_type": event_type,
            "data": data
        }
        
        try:
            message = aio_pika.Message(
                body=json.dumps(notification).encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT  # Message survives broker restart
            )
            
            await cls.channel.default_exchange.publish(
                message,
                routing_key=settings.notification_queue
            )
            
            logger.info(f"Notification published: {event_type}")
            
        except Exception as e:
            logger.error(f"Failed to publish notification: {e}")
