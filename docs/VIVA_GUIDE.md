# System Design Viva Preparation Guide

## Project Overview

**Project Name**: ChatFlow  
**Type**: Scalable Real-Time Messaging Platform  
**Architecture**: Modular Monolith (Microservices-ready)  
**Focus**: Backend-only, System Design, Scalability

---

## Quick Facts to Remember

### Tech Stack
- **Backend**: Python FastAPI (Async)
- **Database**: MongoDB (Document Database)
- **Cache**: Redis
- **Message Queue**: RabbitMQ
- **WebSocket**: FastAPI WebSockets
- **Proxy**: Nginx
- **Deployment**: Docker + Docker Compose

### Key Metrics
- **Modules**: 7 (Auth, Users, Chat, WebSocket, Files, Notifications, Common)
- **Collections**: 4 (Users, Chats, Messages, Files)
- **API Endpoints**: 15+
- **Real-time Features**: WebSocket, Typing Indicators, Online Status

---

## Common Viva Questions & Answers

### 1. Architecture & Design

**Q: Why did you choose a modular monolith instead of microservices?**

A: 
- Simpler to develop and deploy initially
- Lower operational complexity (one deployment)
- Easier debugging (all code in one place)
- Can be migrated to microservices later
- Good for college projects and MVPs
- Each module has clear boundaries for future extraction

**Q: Explain your architecture.**

A:
```
Client → Nginx → FastAPI → MongoDB/Redis/RabbitMQ

Modules:
- Auth: User registration, login, JWT tokens
- Users: Profile management, online status
- Chat: Chat creation, message operations
- WebSocket: Real-time communication
- Files: Upload/download functionality
- Notifications: Async event processing
- Common: Shared utilities, config, middleware
```

**Q: What design patterns did you use?**

A:
- **Repository Pattern**: Data access abstraction (implicitly via Beanie ODM)
- **Service Layer Pattern**: Business logic separation
- **Dependency Injection**: FastAPI's DI for clean architecture
- **Factory Pattern**: Connection managers for DB, Redis, RabbitMQ
- **Observer Pattern**: WebSocket event broadcasting
- **Producer-Consumer Pattern**: RabbitMQ message queue

---

### 2. Scalability

**Q: How would you scale this application to 1 million users?**

A: Multi-layer scaling approach:

1. **Application Layer**:
   - Deploy multiple FastAPI instances (3-10+)
   - Use load balancer (Nginx/ALB) with sticky sessions for WebSocket
   - Implement Redis Pub/Sub for inter-server WebSocket communication

2. **Database Layer**:
   - MongoDB Replica Set (1 Primary + 2 Secondaries) for HA
   - Read replicas for read-heavy queries
   - MongoDB Sharding for horizontal data distribution
   - Shard key: `chat_id` for messages, `user_id` for users

3. **Cache Layer**:
   - Redis Cluster (3+ master nodes with replicas)
   - Cache online users, typing status, recent chats
   - TTL-based expiration for stale data

4. **Message Queue**:
   - RabbitMQ Cluster (3 nodes)
   - Multiple consumers for parallel processing

5. **File Storage**:
   - Migrate from local storage to S3
   - CloudFront CDN for global delivery
   - Direct upload using presigned URLs

6. **Infrastructure**:
   - Kubernetes for orchestration
   - Auto-scaling based on CPU/memory
   - Multiple availability zones

**Q: What is horizontal vs vertical scaling?**

A:
- **Horizontal Scaling**: Add more servers (preferred)
  - Example: 1 server → 5 servers
  - Better fault tolerance
  - No downtime for adding capacity
  
- **Vertical Scaling**: Increase server resources
  - Example: 4GB RAM → 16GB RAM
  - Limited by hardware
  - Requires downtime
  - Eventually hits ceiling

**Q: How do you handle scaling WebSocket connections?**

A: WebSocket scaling is challenging because connections are stateful:

1. **Current (Single Server)**: In-memory connection manager
2. **Multi-Server Solution**: 
   - Use sticky sessions (ip_hash in Nginx)
   - Implement Redis Pub/Sub
   - When Server 1 receives message, publishes to Redis
   - Server 2 subscribes and forwards to its connected clients
3. **Production**: Separate WebSocket service with Redis Pub/Sub

---

### 3. Database Design

**Q: Why MongoDB over SQL database?**

A:
- **Flexible Schema**: Chat messages can have varying structures
- **Document Model**: Natural fit for JSON-like data
- **Horizontal Scalability**: Built-in sharding support
- **Performance**: Fast reads/writes for chat data
- **Developer Experience**: Easy integration with Python

**Q: Explain your database schema.**

A:

**Users Collection**:
- Stores user accounts
- Indexed on email (unique), username, last_seen
- Used for authentication and profile

**Chats Collection**:
- Stores chat metadata
- participant_ids array for access control
- Indexed on participant_ids and updated_at

**Messages Collection**:
- Stores individual messages
- Compound index on (chat_id, created_at) for efficient queries
- Soft delete with is_deleted flag

**Files Collection**:
- Stores file metadata
- Actual files on disk (or S3 in production)
- Indexed on uploaded_by and created_at

**Q: What are indexes and why are they important?**

A:
- Indexes are data structures that improve query performance
- Without index: O(n) - scan entire collection
- With index: O(log n) - binary search-like lookup
- Trade-off: Faster reads, slower writes, more storage

Our indexes:
- `email` (unique): Fast user lookup during login
- `chat_id, created_at`: Fast message retrieval
- `participant_ids`: Fast chat listing for users

**Q: What is sharding? How would you implement it?**

A:
- **Sharding**: Horizontal data partitioning across multiple machines
- Each shard holds subset of data
- Required when data exceeds single server capacity

Implementation:
1. Choose shard key: `chat_id` for messages
2. MongoDB routes queries based on key
3. Example: chat_id hash determines shard
4. Config servers manage metadata
5. Mongos router directs queries to correct shard

Benefits:
- Distribute 100TB data across 10 servers = 10TB per server
- Parallel query processing
- Higher throughput

---

### 4. Caching

**Q: Why do you need caching? What do you cache?**

A: Caching reduces database load and improves response time.

What we cache:
- **Online Users**: Redis Set, no TTL (manually managed)
- **Typing Status**: Redis String, TTL 10 seconds
- **Recent Messages**: Redis String, TTL 1 hour
- **User Sessions**: Redis String, TTL matches token expiry

Benefits:
- 10-100x faster than database queries
- Reduces database load
- Better user experience (faster responses)

**Q: What is cache eviction? What policies exist?**

A:
- **Cache Eviction**: Removing items when cache is full

Policies:
- **LRU** (Least Recently Used): Remove items not accessed recently
- **LFU** (Least Frequently Used): Remove items accessed least often
- **TTL** (Time To Live): Automatic expiration
- **FIFO**: First In First Out

We use: TTL for auto-expiration + manual removal

**Q: What is cache invalidation? Why is it hard?**

A:
- **Cache Invalidation**: Ensuring cache matches database
- Famous quote: "There are only two hard things in Computer Science: cache invalidation and naming things"

Challenges:
- Distributed systems: Multiple cache instances
- Timing: When to invalidate?
- Consistency: Eventual vs strong

Our approach:
- TTL-based expiration for non-critical data
- Manual invalidation on updates (e.g., user profile change)
- Pub/Sub for multi-server invalidation

---

### 5. Message Queue

**Q: What is RabbitMQ? Why use it?**

A:
- **RabbitMQ**: Message broker implementing AMQP protocol
- Enables async communication between services

Use in ChatFlow:
- Decouple message sending from notification processing
- When message sent → publish event to queue
- Notification service consumes and processes asynchronously

Benefits:
- **Decoupling**: Services don't need to know about each other
- **Reliability**: Messages persisted until processed
- **Load Leveling**: Handle traffic spikes smoothly
- **Scalability**: Multiple consumers process in parallel

**Q: What is the Producer-Consumer pattern?**

A:
- **Producer**: Creates and sends messages (Chat Service)
- **Queue**: Holds messages (RabbitMQ)
- **Consumer**: Receives and processes messages (Notification Service)

Flow:
```
Chat Service → [Queue] → Notification Service
(Producer)              (Consumer)
```

Benefits:
- Producer doesn't wait for consumer
- Consumer processes at its own pace
- Multiple consumers for parallel processing

**Q: RabbitMQ vs Kafka?**

A:

**RabbitMQ**:
- Traditional message queue
- Pull-based (consumers pull messages)
- Good for: Task queues, RPC
- Lower throughput

**Kafka**:
- Distributed streaming platform
- Log-based persistence
- Good for: Event streaming, high throughput
- Better for millions of messages/sec

Choice: RabbitMQ sufficient for our use case

---

### 6. Real-time Communication

**Q: How does WebSocket work?**

A:
- **HTTP**: Request-response (stateless)
- **WebSocket**: Persistent bidirectional connection (stateful)

Handshake:
1. Client sends HTTP Upgrade request
2. Server accepts and upgrades connection
3. Full-duplex communication established
4. Both can send messages anytime

Benefits:
- Real-time updates without polling
- Lower latency
- Reduced overhead

**Q: How do you handle WebSocket disconnections?**

A:
- Client disconnects → remove from connection manager
- Update online status in Redis
- Broadcast offline status to other users
- Client should implement auto-reconnect with exponential backoff

**Q: How do typing indicators work?**

A:
1. User types → send `typing` event via WebSocket
2. Server stores in Redis with 10-second TTL
3. Broadcast to other chat participants
4. Auto-expires after 10 seconds if no update

---

### 7. Security

**Q: How do you ensure security?**

A:

1. **Authentication**: JWT tokens (stateless)
2. **Password Security**: bcrypt hashing (slow by design)
3. **Authorization**: Middleware validates token on protected routes
4. **Input Validation**: Pydantic schemas validate all inputs
5. **HTTPS**: SSL/TLS in production (Nginx termination)
6. **CORS**: Restricted origins
7. **Rate Limiting**: (Production: implement with Redis)

**Q: What is JWT? How does it work?**

A:
- **JWT**: JSON Web Token (stateless authentication)

Structure: `header.payload.signature`
- Header: Algorithm and token type
- Payload: User data (user_id, expiration)
- Signature: HMAC(header + payload, secret_key)

Flow:
1. User logs in with email/password
2. Server generates JWT with user_id
3. Client stores token (localStorage/cookie)
4. Client sends token in Authorization header
5. Server verifies signature and extracts user_id

Benefits:
- Stateless (no session storage)
- Scalable (works across multiple servers)
- Self-contained (includes user data)

**Q: Why bcrypt for password hashing?**

A:
- **Slow by design**: ~100ms per hash
- Prevents brute force attacks
- Configurable cost factor (higher = slower = more secure)
- Automatic salt generation
- One-way function (can't reverse)

---

### 8. System Design Concepts

**Q: Explain CAP theorem.**

A: In distributed systems, you can only guarantee 2 of 3:

- **Consistency**: All nodes see same data at same time
- **Availability**: System responds to all requests
- **Partition Tolerance**: System works despite network failures

ChatFlow: **AP** (Availability + Partition Tolerance)
- System stays available during network issues
- Eventual consistency acceptable for chat messages
- Example: Message might reach users at slightly different times

**Q: What is eventual consistency?**

A:
- Data becomes consistent eventually, not immediately
- Acceptable when strong consistency not required
- Example: Online status might be 1-2 seconds stale

Trade-off:
- Better availability and performance
- Acceptable for non-critical data

**Q: What is a load balancer? How does it work?**

A:
- Distributes incoming traffic across multiple servers

Nginx as Load Balancer:
- Receives client request
- Chooses backend server (round-robin, least connections, etc.)
- Forwards request to selected server
- Returns response to client

Benefits:
- No single point of failure
- Horizontal scaling
- SSL termination
- Health checks (removes failed servers)

Algorithms:
- **Round Robin**: Rotate servers evenly
- **Least Connections**: Server with fewest active connections
- **IP Hash**: Same client → same server (sticky sessions)

---

### 9. Monitoring & Reliability

**Q: How do you monitor the application?**

A:

1. **Health Checks**: `/health` endpoint
   - Load balancers check every 30 seconds
   - Kubernetes liveness/readiness probes

2. **Metrics**: `/metrics` endpoint
   - Active connections, online users
   - Can integrate with Prometheus

3. **Logging**: Structured JSON logs
   - All requests logged
   - Errors with stack traces
   - Aggregated with ELK stack

4. **Alerting**: (Production)
   - Error rate > 1%
   - Response time > 1 second
   - CPU/Memory > 80%

**Q: What happens if MongoDB goes down?**

A:

Without Replica Set:
- Application crashes
- Data loss risk
- Downtime until manual recovery

With Replica Set (Production):
- Primary fails → automatic failover
- Secondary promoted to primary
- Application reconnects automatically
- Zero downtime
- No data loss

---

### 10. Future Enhancements

**Q: How would you add group chats?**

A:

1. Modify Chat model:
   - Add `chat_type` field (1-on-1, group)
   - Add `group_name` field
   - Add `admin_ids` array

2. Update access control:
   - Check if user is in participant_ids
   - Admin-only operations (add/remove users)

3. Update WebSocket logic:
   - Broadcast to all group members

4. Add features:
   - Group invite links
   - User roles (admin, member)
   - Group settings

**Q: How would you implement video calling?**

A:
- Use WebRTC (peer-to-peer)
- Signaling server for connection setup (WebSocket)
- TURN/STUN servers for NAT traversal
- Alternative: Integrate Twilio/Agora SDK

---

## Elevator Pitch (30 seconds)

"ChatFlow is a scalable real-time messaging platform built with Python FastAPI. It demonstrates production-grade backend architecture with MongoDB for data persistence, Redis for caching, RabbitMQ for async processing, and WebSockets for real-time communication. The modular monolith design allows easy extraction to microservices. It covers key system design concepts including horizontal scaling, database sharding, caching strategies, message queues, and the CAP theorem. The application is fully Dockerized and includes comprehensive monitoring endpoints."

---

## Key Talking Points

1. **Modular Design**: Each module can become a microservice
2. **Async Everything**: FastAPI, Motor, Redis, RabbitMQ
3. **Production-Ready Patterns**: Repository, Service Layer, DI
4. **Scalability Built-in**: Designed for horizontal scaling
5. **Real-time**: WebSocket for instant messaging
6. **Comprehensive**: Auth, Chat, Files, Notifications
7. **Well-Documented**: Extensive comments explaining scalability

---

## Demo Flow

1. **Show Architecture Diagram**: Explain components
2. **Start Services**: `docker-compose up`
3. **Open Swagger**: Show API documentation
4. **Register Users**: Create 2 test users
5. **Create Chat**: Start conversation
6. **Send Messages**: Via REST API
7. **WebSocket**: Connect and show real-time delivery
8. **Check MongoDB**: Show stored data
9. **Check Redis**: Show cached online users
10. **Check RabbitMQ**: Show notification queue

---

## Confidence Boosters

- "I can explain any module in detail"
- "Each file has extensive architecture comments"
- "I've considered production deployment scenarios"
- "The code follows industry best practices"
- "I understand the tradeoffs of each design decision"

---

## Final Tips

1. **Be Honest**: If you don't know, say so
2. **Show Enthusiasm**: You built this!
3. **Explain Tradeoffs**: Every decision has pros/cons
4. **Use Diagrams**: Draw if needed
5. **Relate to Real-World**: WhatsApp, Slack, Discord
6. **Know the Code**: You wrote it, you should know it
7. **Scalability Focus**: Always think "how would this scale?"

---

Good luck with your viva! 🚀
