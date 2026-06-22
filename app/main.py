"""
ChatFlow - Scalable Real-Time Messaging Platform
================================================

Main application entry point.

ARCHITECTURE OVERVIEW:
=====================

1. MODULAR MONOLITH:
   - Organized into logical modules
   - Each module is self-contained
   - Can be extracted into microservices

2. MODULES:
   - auth: Authentication and user management
   - users: User profile operations
   - chat: Chat and messaging
   - websocket: Real-time communication
   - files: File upload and storage
   - notifications: Asynchronous notifications via RabbitMQ
   - common: Shared utilities and configuration

3. TECHNOLOGY STACK:
   - FastAPI: Async web framework
   - MongoDB: Document database
   - Redis: Caching and real-time state
   - RabbitMQ: Message queue
   - WebSockets: Real-time bidirectional communication

4. SCALABILITY PATTERNS:
   - Horizontal Scaling: Add more servers
   - Load Balancer: Distribute traffic
   - Database Replication: Read replicas
   - Database Sharding: Partition data
   - Caching: Reduce database load
   - Message Queue: Async processing
   - Microservices: Independent scaling

5. MONITORING & HEALTH:
   - /health: Health check endpoint
   - /metrics: Application metrics
   - Structured JSON logging
   - Ready for Prometheus & Grafana

MIGRATION TO MICROSERVICES:
===========================

Current: Single FastAPI application
        ↓
Step 1: Extract services one by one
        ↓
Target: Independent microservices

Services:
- Auth Service (users database)
- Chat Service (chats, messages database)
- File Service (files database, S3)
- Notification Service (RabbitMQ consumer)
- WebSocket Service (stateful connections)
- API Gateway (routes requests, authentication)

Communication:
- REST APIs for synchronous calls
- RabbitMQ/Kafka for async events
- gRPC for internal service-to-service calls (optional)

Benefits:
- Independent deployment
- Technology flexibility
- Better fault isolation
- Independent scaling
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from app.common.config import settings
from app.common.database import MongoDB, RedisClient
from app.common.utils import logger
from app.notifications import NotificationService, notification_consumer

# Import routers
from app.auth import router as auth_router
from app.users import router as users_router
from app.chat import router as chat_router
from app.files import router as files_router
from app.websocket import router as websocket_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    
    Handles startup and shutdown events:
    - Connect to databases
    - Start background tasks
    - Clean up on shutdown
    """
    # Startup
    logger.info("🚀 Starting ChatFlow application...")
    
    # Connect to MongoDB
    await MongoDB.connect_db()
    
    # Connect to Redis
    await RedisClient.connect_redis()
    
    # Connect to RabbitMQ (producer)
    await NotificationService.connect()
    
    # Store RabbitMQ channel in app state for access in routes
    app.state.rabbitmq_channel = NotificationService.channel
    
    # Start notification consumer in background
    asyncio.create_task(start_notification_consumer())
    
    logger.info("✅ ChatFlow started successfully!")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down ChatFlow...")
    
    await MongoDB.close_db()
    await RedisClient.close_redis()
    await NotificationService.close()
    await notification_consumer.close()
    
    logger.info("👋 ChatFlow shutdown complete")


async def start_notification_consumer():
    """Start the notification consumer in background"""
    try:
        await notification_consumer.connect()
        await notification_consumer.start_consuming()
    except Exception as e:
        logger.error(f"Notification consumer error: {e}")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    ChatFlow - Scalable Real-Time Messaging Platform
    
    ## Features
    
    * **Authentication**: JWT-based user authentication
    * **User Management**: Profile management and online status
    * **Real-time Messaging**: WebSocket-based chat
    * **File Uploads**: Image and file sharing
    * **Notifications**: Asynchronous event processing via RabbitMQ
    * **Caching**: Redis for performance optimization
    
    ## Architecture Highlights
    
    * Modular monolith design
    * Async Python with FastAPI
    * MongoDB for data persistence
    * Redis for caching and real-time state
    * RabbitMQ for message queuing
    * WebSocket for real-time communication
    
    ## Testing
    
    Use the Swagger UI below to test all API endpoints.
    For WebSocket testing, use a WebSocket client with the token from login.
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(chat_router)
app.include_router(files_router)
app.include_router(websocket_router)


# Health Check Endpoints
@app.get("/health", tags=["Monitoring"])
async def health_check():
    """
    Health check endpoint
    
    Used by load balancers and monitoring tools to check if application is healthy.
    
    PRODUCTION MONITORING:
    - Kubernetes uses this for liveness and readiness probes
    - Load balancers route traffic only to healthy instances
    - Monitoring tools (Datadog, New Relic) poll this endpoint
    
    Returns:
        status: "healthy" if all systems operational
        services: Status of each dependency
    """
    health_status = {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "services": {
            "mongodb": "connected",  # Add actual checks in production
            "redis": "connected",
            "rabbitmq": "connected"
        }
    }
    return health_status


@app.get("/metrics", tags=["Monitoring"])
async def metrics():
    """
    Application metrics endpoint
    
    Provides application-level metrics for monitoring and alerting.
    
    PROMETHEUS INTEGRATION (Production):
    ====================================
    
    1. Install: pip install prometheus-client
    2. Expose metrics in Prometheus format
    3. Configure Prometheus to scrape this endpoint
    4. Create Grafana dashboards for visualization
    
    Metrics to track:
    - Request count and rate
    - Response time (latency percentiles: p50, p95, p99)
    - Error rate
    - Active WebSocket connections
    - Database query time
    - Cache hit rate
    - Message queue depth
    - CPU and memory usage
    
    ALERTING:
    - Set up alerts on error rate > threshold
    - Alert on response time p95 > threshold
    - Alert on database connection failures
    - Alert on message queue backlog
    
    GRAFANA DASHBOARDS:
    - Real-time request rate
    - Error rate trends
    - Latency heatmaps
    - Active users graph
    - System resource utilization
    """
    from app.websocket import connection_manager
    
    metrics_data = {
        "app": settings.app_name,
        "version": settings.app_version,
        "active_websocket_connections": len(connection_manager.get_online_users()),
        "online_users": len(connection_manager.get_online_users()),
        # In production, add more metrics:
        # "total_requests": request_counter.value,
        # "error_rate": error_counter.value / request_counter.value,
        # "average_response_time_ms": response_time_histogram.mean,
        # "cache_hit_rate": cache_hits / (cache_hits + cache_misses),
    }
    return metrics_data


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint
    
    Provides basic information about the API.
    """
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "description": "Scalable Real-Time Messaging Platform",
        "documentation": "/docs",
        "health": "/health",
        "metrics": "/metrics"
    }


if __name__ == "__main__":
    import uvicorn
    
    # Run application
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
