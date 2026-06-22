# ChatFlow Architecture Documentation

## System Architecture

### Overview

ChatFlow follows a **Modular Monolith** architecture pattern. This design allows for:
- Clear module boundaries
- Independent development
- Easy testing
- Future migration to microservices

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                      Client Layer                        │
│  (Postman, Swagger UI, WebSocket Clients, Mobile Apps)  │
└─────────────────────┬───────────────────────────────────┘
                      │
                      │ HTTP/HTTPS, WebSocket
                      │
┌─────────────────────▼───────────────────────────────────┐
│                    Nginx (Reverse Proxy)                 │
│  - Load Balancing                                        │
│  - SSL Termination                                       │
│  - Request Routing                                       │
└─────────────────────┬───────────────────────────────────┘
                      │
                      │
┌─────────────────────▼───────────────────────────────────┐
│              FastAPI Application Server                  │
│                                                           │
│  ┌─────────────────────────────────────────────────┐   │
│  │            Application Modules                   │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐     │   │
│  │  │   Auth   │  │  Users   │  │   Chat   │     │   │
│  │  └──────────┘  └──────────┘  └──────────┘     │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐     │   │
│  │  │WebSocket │  │  Files   │  │  Notify  │     │   │
│  │  └──────────┘  └──────────┘  └──────────┘     │   │
│  └─────────────────────────────────────────────────┘   │
│                                                           │
│  ┌─────────────────────────────────────────────────┐   │
│  │            Common Layer                          │   │
│  │  - Config    - Database    - Middleware         │   │
│  │  - Utils     - Logging     - Security           │   │
│  └─────────────────────────────────────────────────┘   │
└───────┬───────────────┬──────────────┬─────────────────┘
        │               │              │
        │               │              │
┌───────▼───────┐ ┌────▼─────┐ ┌─────▼──────┐ ┌──────────┐
│   MongoDB     │ │  Redis   │ │  RabbitMQ  │ │Local FS  │
│               │ │          │ │            │ │ (Files)  │
│ - Users       │ │- Cache   │ │- Queues    │ │          │
│ - Chats       │ │- Sessions│ │- Events    │ │          │
│ - Messages    │ │- Online  │ │- Pub/Sub   │ │          │
│ - Files       │ │          │ │            │ │          │
└───────────────┘ └──────────┘ └────────────┘ └──────────┘
```

## Module Architecture

### 1. Authentication Module (`auth/`)

**Responsibility**: User registration, login, JWT token management

**Components**:
- **Models**: User document schema
- **Schemas**: Request/response validation
- **Services**: Business logic (register, login, token generation)
- **Routes**: API endpoints

**Database Collections**: `users`

**External Dependencies**: 
- Redis (session caching - optional)
- None (stateless JWT)

**Scalability Notes**:
- Stateless JWT allows horizontal scaling without shared sessions
- Can be extracted as separate Auth Service
- Token refresh mechanism for security

### 2. Users Module (`users/`)

**Responsibility**: User profile management, online status

**Components**:
- **Schemas**: Profile update schemas
- **Services**: Profile operations, online status tracking
- **Routes**: Profile API endpoints

**Database Collections**: `users` (shared with auth)

**External Dependencies**:
- Redis (online users tracking)

**Scalability Notes**:
- Online status cached in Redis for fast access
- Last seen timestamps updated asynchronously

### 3. Chat Module (`chat/`)

**Responsibility**: Chat creation, message sending, message retrieval

**Components**:
- **Models**: Chat and Message documents
- **Schemas**: Chat and message schemas
- **Services**: Chat operations, message CRUD
- **Routes**: Chat API endpoints

**Database Collections**: `chats`, `messages`

**External Dependencies**:
- RabbitMQ (notification events)
- Redis (recent messages cache)

**Scalability Notes**:
- Messages can be sharded by chat_id
- Old messages can be archived
- Recent chats cached in Redis

### 4. WebSocket Module (`websocket/`)

**Responsibility**: Real-time communication, online presence, typing indicators

**Components**:
- **Services**: ConnectionManager for WebSocket lifecycle
- **Routes**: WebSocket endpoint

**Database Collections**: None (stateful in-memory)

**External Dependencies**:
- Redis (online users, typing status)
- Redis Pub/Sub (for multi-server scaling)

**Scalability Notes**:
- In-memory connections per server
- Redis Pub/Sub for broadcasting across servers
- Sticky sessions required for load balancing

### 5. Files Module (`files/`)

**Responsibility**: File upload, storage, retrieval

**Components**:
- **Models**: FileMetadata document
- **Schemas**: File upload response
- **Services**: File operations, storage management
- **Routes**: Upload/download endpoints

**Database Collections**: `files`

**External Dependencies**:
- Local filesystem (development)
- S3 (production)

**Scalability Notes**:
- Migrate to S3 for production
- Use CDN for file delivery
- Implement presigned URLs for direct upload

### 6. Notifications Module (`notifications/`)

**Responsibility**: Asynchronous event processing

**Components**:
- **Services**: RabbitMQ producer
- **Consumers**: RabbitMQ consumer (background task)

**Database Collections**: None

**External Dependencies**:
- RabbitMQ

**Scalability Notes**:
- Multiple consumers for parallel processing
- Can be extracted as separate service
- Dead letter queue for failed messages

### 7. Common Module (`common/`)

**Responsibility**: Shared utilities, configuration, middleware

**Components**:
- **Config**: Environment configuration
- **Database**: DB connection management
- **Middleware**: Authentication middleware
- **Utils**: Logging, security helpers

## Data Flow

### 1. User Registration Flow

```
Client → POST /auth/register
    ↓
Auth Routes → Auth Service
    ↓
Validate data (Pydantic)
    ↓
Hash password (bcrypt)
    ↓
Save to MongoDB (users collection)
    ↓
Generate JWT token
    ↓
Return token to client
```

### 2. Message Sending Flow

```
Client → POST /chats/{chat_id}/messages
    ↓
Authenticate (JWT middleware)
    ↓
Chat Routes → Chat Service
    ↓
Validate access (user is participant)
    ↓
Save message to MongoDB
    ↓
Publish event to RabbitMQ
    ↓
Update chat last_message
    ↓
Cache in Redis
    ↓
Broadcast via WebSocket (if online)
    ↓
Return message to client
```

### 3. Real-time Message Delivery

```
Message saved in MongoDB
    ↓
Event published to RabbitMQ
    ↓
Notification Consumer processes event
    ↓
WebSocket ConnectionManager
    ↓
Send to all recipient connections
    ↓
Clients receive real-time message
```

## Database Design

### Collections

#### 1. Users Collection

```javascript
{
  _id: ObjectId,
  email: String (unique, indexed),
  username: String (indexed),
  hashed_password: String,
  full_name: String,
  created_at: DateTime,
  updated_at: DateTime,
  last_seen: DateTime (indexed)
}
```

**Indexes**:
- `email` (unique)
- `username`
- `last_seen`

#### 2. Chats Collection

```javascript
{
  _id: ObjectId,
  participant_ids: [String] (indexed),
  created_at: DateTime,
  updated_at: DateTime (indexed),
  last_message: String,
  last_message_at: DateTime
}
```

**Indexes**:
- `participant_ids`
- `updated_at`

#### 3. Messages Collection

```javascript
{
  _id: ObjectId,
  chat_id: String (indexed),
  sender_id: String (indexed),
  content: String,
  message_type: String,
  file_id: String,
  created_at: DateTime (indexed),
  updated_at: DateTime,
  is_deleted: Boolean,
  is_edited: Boolean,
  read_by: [String]
}
```

**Indexes**:
- `chat_id`
- `sender_id`
- `created_at`
- Compound: `(chat_id, created_at)`

#### 4. Files Collection

```javascript
{
  _id: ObjectId,
  filename: String,
  file_path: String,
  file_size: Number,
  file_type: String,
  uploaded_by: String (indexed),
  created_at: DateTime (indexed)
}
```

**Indexes**:
- `uploaded_by`
- `created_at`

## Caching Strategy

### Redis Data Structures

1. **Online Users** (Set)
   ```
   Key: "online_users"
   Value: Set of user_ids
   TTL: No expiration (manually managed)
   ```

2. **User Last Seen** (String)
   ```
   Key: "user:lastseen:{user_id}"
   Value: ISO timestamp
   TTL: 300 seconds (5 minutes)
   ```

3. **Typing Status** (String)
   ```
   Key: "typing:{chat_id}:{user_id}"
   Value: "1"
   TTL: 10 seconds
   ```

4. **Recent Messages** (String)
   ```
   Key: "chat:lastmsg:{chat_id}"
   Value: Message content preview
   TTL: 3600 seconds (1 hour)
   ```

### Cache-Aside Pattern

```
GET user online status:
  1. Check Redis online_users set
  2. If not found, check MongoDB last_seen
  3. Calculate if within threshold
  4. Update Redis if needed
  5. Return status
```

## Message Queue Design

### Queues

1. **Notifications Queue**
   - Name: `notifications`
   - Durable: Yes
   - Message Format: JSON

### Event Types

1. **new_message**
   ```json
   {
     "type": "new_message",
     "chat_id": "...",
     "message_id": "...",
     "sender_id": "...",
     "recipient_ids": ["..."],
     "content": "...",
     "timestamp": "..."
   }
   ```

2. **user_online**
   ```json
   {
     "type": "user_online",
     "user_id": "...",
     "is_online": true,
     "timestamp": "..."
   }
   ```

## Security

### Authentication

- **JWT Tokens**: Stateless authentication
- **bcrypt**: Password hashing (cost factor 12)
- **Token Expiry**: 30 minutes (configurable)

### Authorization

- **Route Protection**: Middleware validates JWT
- **Resource Access**: Users can only access their own data
- **Chat Access**: Only participants can view/send messages

### Input Validation

- **Pydantic**: All request data validated
- **File Upload**: Type and size restrictions
- **SQL Injection**: N/A (NoSQL with ODM)

### HTTPS

- Nginx configured for SSL termination
- Self-signed certs for development
- Let's Encrypt for production

## Monitoring & Observability

### Health Checks

- **Endpoint**: `/health`
- **Checks**: Database connectivity, cache, queue
- **Used By**: Load balancers, Kubernetes probes

### Metrics

- **Endpoint**: `/metrics`
- **Metrics**: Active connections, online users
- **Format**: JSON (Prometheus-compatible available)

### Logging

- **Format**: Structured JSON
- **Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Output**: stdout (captured by Docker logs)
- **Production**: ELK stack, CloudWatch

## Scalability Patterns

### Horizontal Scaling

```
Before:
  1 App Server

After:
  N App Servers behind Load Balancer
```

**Changes Required**:
- Redis Pub/Sub for WebSocket broadcasting
- Sticky sessions for WebSocket
- Shared Redis cache
- Shared MongoDB

### Database Scaling

#### Replication

```
Primary (Write) → Secondary (Read) → Secondary (Read)
```

**Configuration**:
```
mongodb://primary:27017,secondary1:27017,secondary2:27017/?replicaSet=rs0
```

#### Sharding

```
Mongos Router → Config Servers → Shard Servers
```

**Shard Keys**:
- Messages: `chat_id` (keeps chat messages together)
- Users: `_id` (even distribution)

### Cache Scaling

```
Redis Cluster: Multiple master nodes with replicas
```

**Configuration**:
```
redis://node1:6379,node2:6379,node3:6379
```

### Message Queue Scaling

```
RabbitMQ Cluster: Multiple nodes for HA
Multiple Consumers: Parallel message processing
```

## Migration to Microservices

### Step 1: Extract Services

1. **Auth Service**
   - Database: `auth_db`
   - API: `/auth/*`

2. **Chat Service**
   - Database: `chat_db`
   - API: `/chats/*`

3. **File Service**
   - Database: `files_db`
   - Storage: S3
   - API: `/files/*`

4. **Notification Service**
   - Dedicated RabbitMQ consumer
   - No API (event-driven)

5. **WebSocket Service**
   - Stateful connections
   - API: `/ws`

### Step 2: API Gateway

```
Client → API Gateway
    ↓
    ├─→ Auth Service
    ├─→ Chat Service
    ├─→ File Service
    └─→ WebSocket Service
```

### Step 3: Service Communication

- **Synchronous**: REST APIs, gRPC
- **Asynchronous**: RabbitMQ/Kafka events
- **Service Discovery**: Consul, Eureka

### Step 4: Data Management

- **Database per Service**: Complete isolation
- **Saga Pattern**: Distributed transactions
- **Event Sourcing**: Audit trail and recovery

## Deployment

### Development

```bash
docker-compose up
```

### Production

**Option 1: Docker Swarm**
```bash
docker stack deploy -c docker-compose.yml chatflow
```

**Option 2: Kubernetes**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chatflow-api
spec:
  replicas: 3
  ...
```

**Option 3: Cloud Services**
- AWS: ECS, EKS, Lambda
- GCP: GKE, Cloud Run
- Azure: AKS, Container Instances

## Performance Optimization

### Database

- Indexes on frequently queried fields
- Compound indexes for complex queries
- Connection pooling (100 connections)
- Query optimization with explain()

### Cache

- Cache frequently accessed data
- Set appropriate TTL
- Cache warming for critical data
- Implement cache invalidation strategy

### API

- Async/await for non-blocking I/O
- Connection pooling
- Response compression (gzip)
- Pagination for large result sets

### WebSocket

- Ping/pong for connection health
- Automatic reconnection
- Message batching
- Compression

## Disaster Recovery

### Backup

- **MongoDB**: Daily automated backups
- **Redis**: RDB snapshots + AOF
- **Files**: S3 versioning

### Recovery

- **Database**: Restore from backup
- **Cache**: Rebuild from database
- **Files**: Restore from S3

### Monitoring

- Automated alerts on failures
- Health check failures trigger alerts
- Error rate monitoring
- Performance degradation alerts

---

## Conclusion

ChatFlow's architecture is designed for:
- **Scalability**: Horizontal scaling with load balancing
- **Reliability**: Redundancy and failover
- **Maintainability**: Clean modular design
- **Observability**: Comprehensive monitoring and logging
- **Evolvability**: Easy migration to microservices
