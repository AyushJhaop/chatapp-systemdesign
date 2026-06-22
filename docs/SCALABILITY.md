# Scalability Deep Dive

## Current Architecture Capacity

### Single Server Setup

```
Hardware: 4 CPU cores, 8GB RAM
Capacity:
- ~500-1000 concurrent WebSocket connections
- ~1000 requests/second (REST API)
- ~100GB database storage
- ~1GB Redis cache
```

**Bottlenecks**:
1. WebSocket connections limited by single server memory
2. Database queries slow down with millions of documents
3. File storage limited by disk space
4. Single point of failure

---

## Scaling to 10,000 Users

### Changes Required

1. **Application Tier**
   ```
   1 server → 3 servers behind load balancer
   ```

2. **Database**
   ```
   Single MongoDB → MongoDB Replica Set
   Primary (write) + 2 Secondaries (read)
   ```

3. **Cache**
   ```
   Single Redis → Redis with persistence enabled
   ```

4. **Infrastructure**
   ```
   Add monitoring (Prometheus + Grafana)
   Add logging aggregation (ELK)
   ```

**Expected Capacity**: 10,000 concurrent users, 99% uptime

---

## Scaling to 100,000 Users

### Horizontal Scaling

#### Application Layer

```
Before: 3 FastAPI instances
After: 10+ FastAPI instances with auto-scaling

Configuration:
- Min instances: 5
- Max instances: 20
- Scale up: CPU > 70%
- Scale down: CPU < 30%
```

**Implementation**:
```yaml
# Kubernetes HPA
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: chatflow-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: chatflow-api
  minReplicas: 5
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

#### Database Layer - Replica Set

```
MongoDB Replica Set:
- 1 Primary (writes)
- 2-4 Secondaries (reads)
- Automatic failover
- Read preference: secondaryPreferred

Connection String:
mongodb://primary:27017,secondary1:27017,secondary2:27017/?replicaSet=rs0
```

**Read/Write Split**:
- Writes: Always to Primary
- Reads: Distribute across Secondaries
- Ratio: 90% reads, 10% writes (typical chat app)

#### Cache Layer - Redis Cluster

```
Redis Cluster:
- 3 Master nodes
- 3 Replica nodes (1 per master)
- Automatic sharding
- High availability

Benefits:
- 3x capacity
- Automatic failover
- Data partitioning
```

#### WebSocket Scaling - Redis Pub/Sub

**Problem**: User A on Server 1, User B on Server 2

**Solution**: Redis Pub/Sub for inter-server communication

```python
# When Server 1 receives message
await redis.publish('chat_messages', json.dumps(message_data))

# Server 2 subscribes and broadcasts to its connections
async def listen_to_messages():
    pubsub = redis.pubsub()
    await pubsub.subscribe('chat_messages')
    async for message in pubsub.listen():
        await broadcast_to_local_connections(message)
```

**Expected Capacity**: 100,000 concurrent users, 99.9% uptime

---

## Scaling to 1 Million Users

### Database Sharding

**Why**: Single replica set maxes out at ~100K ops/sec

**Shard Key Selection**:
```
Messages Collection: chat_id
- Keeps all messages of a chat together
- Even distribution (users create chats evenly)
- Efficient range queries

Users Collection: _id
- Natural MongoDB key
- Even distribution
```

**Architecture**:
```
Client
  ↓
Mongos Router (query router)
  ↓
Config Servers (metadata)
  ↓
├── Shard 1 (Replica Set) - chat_ids 0-333333
├── Shard 2 (Replica Set) - chat_ids 333334-666666
└── Shard 3 (Replica Set) - chat_ids 666667-999999

Each shard is a replica set:
- 1 Primary + 2 Secondaries
```

**Benefits**:
- 3x write capacity
- 9x read capacity (3 shards × 3 replicas)
- Distribute 10TB data across 3 shards

### File Storage - Migration to S3

**Current**: Local filesystem  
**Target**: AWS S3 + CloudFront CDN

**Architecture**:
```
Client Upload Request
  ↓
API generates presigned URL
  ↓
Client uploads directly to S3
  ↓
Client notifies API of completion
  ↓
API saves metadata to MongoDB
```

**Benefits**:
- Unlimited storage
- 99.999999999% durability
- Global CDN delivery
- Offload traffic from API servers

**Implementation**:
```python
import boto3

def generate_presigned_url(filename, expiration=3600):
    s3_client = boto3.client('s3')
    return s3_client.generate_presigned_url(
        'put_object',
        Params={
            'Bucket': 'chatflow-uploads',
            'Key': filename
        },
        ExpiresIn=expiration
    )
```

### Message Queue - RabbitMQ Cluster

**Current**: Single RabbitMQ node  
**Target**: RabbitMQ Cluster (3 nodes)

**Configuration**:
```
3 nodes in cluster:
- rabbit@node1
- rabbit@node2
- rabbit@node3

Queue Mirroring:
- Queues replicated across all nodes
- Messages survive node failures
- Automatic failover
```

**Multiple Consumers**:
```
Notification Queue → 10 consumers (parallel processing)
- Each consumer handles notifications independently
- Throughput: 10x single consumer
- Round-robin message distribution
```

### Geographic Distribution

**Problem**: Users in US, Europe, Asia experience different latencies

**Solution**: Multi-region deployment

```
Region: US-East
├── Load Balancer
├── 10 App Servers
├── MongoDB Cluster
└── Redis Cluster

Region: EU-West
├── Load Balancer
├── 10 App Servers
├── MongoDB Cluster (replica from US)
└── Redis Cluster

Region: Asia-Pacific
├── Load Balancer
├── 10 App Servers
├── MongoDB Cluster (replica from US)
└── Redis Cluster

Global DNS (Route 53):
- Geographic routing
- Health checks
- Automatic failover
```

**Expected Capacity**: 1M+ concurrent users, 99.99% uptime

---

## Scaling Beyond 10 Million Users

### Microservices Architecture

**Extract modules into independent services**:

```
┌─────────────────┐
│   API Gateway   │ (Kong, AWS API Gateway)
└────────┬────────┘
         │
    ┌────┼────┬────────┬──────────┐
    ▼    ▼    ▼        ▼          ▼
┌──────┐ │  ┌─────┐ ┌──────┐  ┌──────┐
│Auth  │ │  │Chat │ │File  │  │User  │
│Service│ │ │Svc  │ │Svc   │  │Svc   │
└──┬───┘ │  └──┬──┘ └──┬───┘  └──┬───┘
   │     │     │       │         │
   ▼     ▼     ▼       ▼         ▼
┌────────────────────────────────────┐
│     Event Bus (Kafka/RabbitMQ)     │
└────────────────────────────────────┘
```

**Service Boundaries**:

1. **Auth Service**
   - Database: auth_db (users)
   - Responsibilities: Registration, login, token validation
   - API: /auth/*

2. **User Service**
   - Database: user_db (profiles)
   - Responsibilities: Profile management, presence
   - API: /users/*

3. **Chat Service**
   - Database: chat_db (chats, messages)
   - Responsibilities: Message CRUD, chat operations
   - API: /chats/*
   - Sharding: By chat_id

4. **File Service**
   - Storage: S3
   - Database: file_db (metadata)
   - Responsibilities: Upload/download, CDN
   - API: /files/*

5. **WebSocket Service**
   - Stateful connections
   - Redis Pub/Sub for broadcasting
   - Separate from stateless services

6. **Notification Service**
   - Event consumer
   - Push notifications, emails
   - No external API

**Communication**:
- **Synchronous**: gRPC for internal APIs (faster than REST)
- **Asynchronous**: Kafka for event streaming
- **Service Discovery**: Consul or Kubernetes DNS

### Event-Driven Architecture

**Events**:
```
user.registered
user.logged_in
message.sent
message.read
file.uploaded
user.online
user.offline
```

**Event Flow**:
```
Chat Service publishes: message.sent
    ↓
Kafka Topic: messages
    ↓
Consumers:
├── Notification Service → Send push notification
├── Analytics Service → Log metrics
├── Search Service → Index message for search
└── AI Service → Content moderation
```

**Benefits**:
- Services decoupled
- Add new features without changing existing services
- Easy to replay events
- Audit trail

### Database per Service

**Current**: Shared MongoDB

**Target**: Separate databases

```
Auth Service → auth_db (PostgreSQL for ACID)
User Service → user_db (MongoDB)
Chat Service → chat_db (MongoDB + Cassandra for messages)
File Service → S3 + file_db (MongoDB)
Analytics → ClickHouse (OLAP)
```

**Data Consistency**:
- **Saga Pattern**: Distributed transactions
- **Event Sourcing**: All changes as events
- **CQRS**: Separate read and write models

### Message Storage Optimization

**Problem**: Billions of messages, 100TB+ data

**Solution**: Multi-tier storage

```
Hot Storage (Recent messages):
- MongoDB (last 30 days)
- Fast SSD
- Full-text search enabled

Warm Storage (Older messages):
- Compressed in S3
- Indexed in Elasticsearch
- Load on demand

Cold Storage (Archive):
- S3 Glacier
- Compliance/legal requirements
- Rare access
```

**Implementation**:
```python
# Background job runs daily
async def archive_old_messages():
    # Messages older than 30 days
    old_messages = await Message.find(
        Message.created_at < datetime.now() - timedelta(days=30)
    ).to_list()
    
    # Upload to S3
    s3.put_object(
        Bucket='chatflow-archive',
        Key=f'messages/{date}.json.gz',
        Body=gzip.compress(json.dumps(old_messages))
    )
    
    # Delete from MongoDB
    await Message.delete_many(
        Message.created_at < datetime.now() - timedelta(days=30)
    )
```

### Advanced Caching

**Multi-level Cache**:

```
Level 1: Application Memory (LRU Cache)
- Most recent chats in memory
- 100ms access time

Level 2: Redis Cache
- Online users, typing status
- 1-5ms access time

Level 3: MongoDB
- Persistent storage
- 10-50ms access time
```

**Cache Prewarming**:
```python
# On user login, preload their data
async def preload_user_data(user_id):
    # Load recent chats
    chats = await get_user_chats(user_id)
    await redis.set(f"user_chats:{user_id}", chats, ex=3600)
    
    # Load frequent contacts
    contacts = await get_frequent_contacts(user_id)
    await redis.set(f"contacts:{user_id}", contacts, ex=3600)
```

### CDN Strategy

**Content Delivery Network**:

```
User in Tokyo
    ↓
Tokyo Edge Location (CloudFront)
    ↓ (cache miss)
Origin (S3 US-East)
```

**Cached Content**:
- User profile images (1 day TTL)
- Shared files (7 days TTL)
- Static assets (30 days TTL)

**Benefits**:
- 10-100x faster for global users
- Reduced origin server load
- 90%+ cache hit rate

---

## Performance Optimization

### Database Query Optimization

**Slow Query**:
```javascript
// No index, O(n) scan
db.messages.find({ chat_id: "123" })
```

**Optimized**:
```javascript
// Compound index: (chat_id, created_at)
db.messages.find({ chat_id: "123" }).sort({ created_at: -1 }).limit(50)
// Uses index, O(log n)
```

**Explain Query**:
```javascript
db.messages.find({ chat_id: "123" }).explain("executionStats")
// Check: executionTimeMillis, totalDocsExamined
```

### Connection Pooling

**Problem**: Creating connections is expensive

**Solution**: Connection pool

```python
# Motor MongoDB connection pool
client = AsyncIOMotorClient(
    mongodb_url,
    maxPoolSize=100,  # Max connections
    minPoolSize=10    # Keep alive
)
```

**Benefits**:
- Reuse connections
- Faster query execution
- Handle connection failures

### API Response Optimization

**Pagination**:
```python
# Instead of returning all messages
GET /chats/{id}/messages?limit=50&skip=0

# Cursor-based pagination (better)
GET /chats/{id}/messages?limit=50&cursor=<last_message_id>
```

**Field Selection**:
```python
# Return only needed fields
GET /users/{id}?fields=id,username,avatar

# Instead of full user object
```

**Compression**:
```python
# Enable gzip compression
from fastapi.middleware.gzip import GZipMiddleware
app.add_middleware(GZipMiddleware, minimum_size=1000)

# 70-80% size reduction
```

---

## Monitoring at Scale

### Metrics to Track

**System Metrics**:
- CPU usage per instance
- Memory usage per instance
- Network I/O
- Disk I/O

**Application Metrics**:
- Request rate (req/sec)
- Response time (p50, p95, p99)
- Error rate (%)
- Active WebSocket connections

**Business Metrics**:
- Active users (DAU/MAU)
- Messages sent per day
- Average response time
- User retention

### Alerting Rules

```yaml
# Prometheus Alert Rules
groups:
- name: chatflow
  rules:
  - alert: HighErrorRate
    expr: rate(http_errors[5m]) > 0.01
    annotations:
      summary: "Error rate above 1%"
  
  - alert: HighLatency
    expr: http_request_duration_p95 > 1
    annotations:
      summary: "95th percentile latency > 1s"
  
  - alert: DatabaseDown
    expr: mongodb_up == 0
    annotations:
      summary: "MongoDB is down"
```

### Distributed Tracing

**Tool**: Jaeger, Zipkin

**Trace Example**:
```
Request ID: abc123
├── API Gateway (2ms)
├── Auth Service (5ms)
│   └── Database query (3ms)
├── Chat Service (45ms)
│   ├── Database query (20ms)
│   ├── Redis get (1ms)
│   └── RabbitMQ publish (2ms)
└── Response (52ms total)
```

**Benefits**:
- Identify bottlenecks
- Track request flow
- Debug distributed issues

---

## Cost Optimization

### AWS Cost Breakdown (1M users)

```
EC2 (20 × c5.2xlarge): $5,000/month
DocumentDB (3 × r5.4xlarge): $6,000/month
ElastiCache (Redis Cluster): $2,000/month
S3 (1PB storage): $23,000/month
Data Transfer: $3,000/month
CloudFront: $2,000/month
RDS (for analytics): $1,000/month
───────────────────────────────────────
Total: ~$42,000/month
```

### Optimization Strategies

1. **Reserved Instances**: 30-70% discount
2. **Spot Instances**: 70-90% discount for non-critical workloads
3. **Auto-scaling**: Scale down during low traffic
4. **S3 Lifecycle**: Move old files to Glacier
5. **Data Transfer**: Use CloudFront to reduce transfer costs
6. **Right-sizing**: Monitor and adjust instance types

---

## Disaster Recovery

### Backup Strategy

**MongoDB**:
- Continuous backup (AWS Backup)
- Point-in-time recovery
- Retention: 30 days

**Redis**:
- RDB snapshots every hour
- AOF for recent changes

**Files**:
- S3 versioning enabled
- Cross-region replication

### Recovery Time Objective (RTO)

**Target**: 15 minutes

**Failover Process**:
1. Detect primary region failure (health checks)
2. DNS failover to backup region (30 seconds)
3. Promote MongoDB secondary to primary (2 minutes)
4. Scale up backup region instances (5 minutes)
5. Verify system health (5 minutes)

---

## Conclusion

ChatFlow is designed to scale from 100 users to 10M+ users through:

1. **Horizontal Scaling**: Add more servers
2. **Database Sharding**: Partition data
3. **Caching**: Reduce database load
4. **CDN**: Global content delivery
5. **Microservices**: Independent scaling
6. **Event-Driven**: Loose coupling
7. **Multi-Region**: Geographic distribution

Each scaling stage is incremental and addresses specific bottlenecks as they arise.
