# ChatFlow - Scalable Real-Time Messaging Platform

A backend-only real-time messaging platform built with Python FastAPI, designed to demonstrate **System Design** concepts, **Scalability Patterns**, and **Distributed Systems** architecture for college projects and viva presentations.

[![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-7.0-47A248?logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![Redis](https://img.shields.io/badge/Redis-7.0-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![RabbitMQ](https://img.shields.io/badge/RabbitMQ-3.12-FF6600?logo=rabbitmq&logoColor=white)](https://www.rabbitmq.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/AyushJhaop/chatapp-systemdesign?style=social)](https://github.com/AyushJhaop/chatapp-systemdesign)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [System Design Concepts](#system-design-concepts)
- [Scalability](#scalability)
- [Future Enhancements](#future-enhancements)
- [Viva Preparation](#viva-preparation)

---

## 🎯 Overview

ChatFlow is a **production-grade backend** for a real-time messaging application. It's designed as a **modular monolith** that can be scaled horizontally and eventually migrated to **microservices**.

### Why ChatFlow?

✅ **Educational**: Perfect for learning system design and distributed systems  
✅ **Practical**: Implements real-world scalability patterns  
✅ **Well-Documented**: Every module includes architecture notes and scalability considerations  
✅ **Viva-Ready**: Covers topics commonly asked in system design interviews and vivas  
✅ **Production-Aware**: Code includes comments explaining production enhancements  

---

## 🏗️ Architecture

### High-Level Architecture

```
┌─────────────┐
│   Clients   │ (Postman, Swagger, WebSocket Client)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│    Nginx    │ (Reverse Proxy + Load Balancer)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  FastAPI    │ (Application Server - Can scale horizontally)
│  (Modules)  │
└──────┬──────┘
       │
       ├──────────────────┬─────────────────┬──────────────────┐
       ▼                  ▼                 ▼                  ▼
  ┌─────────┐      ┌──────────┐      ┌─────────┐       ┌──────────┐
  │ MongoDB │      │  Redis   │      │RabbitMQ │       │Local FS  │
  │  (DB)   │      │ (Cache)  │      │ (Queue) │       │ (Files)  │
  └─────────┘      └──────────┘      └─────────┘       └──────────┘
```

### Modular Monolith Design

The application is organized into independent modules:

```
app/
├── auth/          # Authentication & JWT
├── users/         # User management
├── chat/          # Chat & messaging
├── websocket/     # Real-time communication
├── files/         # File uploads
├── notifications/ # Async notifications (RabbitMQ)
└── common/        # Shared utilities
```

Each module can be extracted into a separate **microservice** with minimal changes.

---

## ✨ Features

### Core Features

- ✅ **User Authentication**: JWT-based authentication with bcrypt password hashing
- ✅ **Real-time Messaging**: WebSocket for instant message delivery
- ✅ **Chat Management**: Create chats, send/receive messages, delete messages
- ✅ **Online Status**: Track user online/offline status with Redis
- ✅ **Typing Indicators**: Real-time typing notifications
- ✅ **Read Receipts**: Track message read status
- ✅ **File Uploads**: Image and file sharing with metadata storage
- ✅ **Async Notifications**: RabbitMQ for decoupled notification processing
- ✅ **Caching**: Redis for performance optimization
- ✅ **Health Checks**: `/health` and `/metrics` endpoints for monitoring

### Technical Features

- ✅ **Async Python**: Full async/await support with FastAPI
- ✅ **Repository Pattern**: Clean separation of data access
- ✅ **Service Layer**: Business logic isolation
- ✅ **Dependency Injection**: FastAPI's DI for clean architecture
- ✅ **Pydantic Validation**: Strong type checking and validation
- ✅ **Structured Logging**: JSON logging for production monitoring
- ✅ **Docker Compose**: Full containerization with all services
- ✅ **API Documentation**: Auto-generated OpenAPI/Swagger docs

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | FastAPI 0.109 | Async web framework |
| **Database** | MongoDB 7.0 | Document database |
| **Cache** | Redis 7.0 | Caching & real-time state |
| **Message Queue** | RabbitMQ 3.12 | Async task processing |
| **ODM** | Beanie | Async MongoDB ODM |
| **Authentication** | JWT + bcrypt | Secure auth |
| **WebSocket** | FastAPI WebSockets | Real-time communication |
| **Proxy** | Nginx | Reverse proxy & load balancer |
| **Containerization** | Docker + Docker Compose | Service orchestration |

---

## 📁 Project Structure

```
ChatFlow/
├── app/
│   ├── auth/              # Authentication module
│   │   ├── models.py      # User model
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── services.py    # Business logic
│   │   └── routes.py      # API endpoints
│   ├── users/             # User management module
│   ├── chat/              # Chat & messaging module
│   ├── websocket/         # WebSocket module
│   ├── files/             # File upload module
│   ├── notifications/     # RabbitMQ module
│   ├── common/            # Shared utilities
│   │   ├── config/        # Configuration
│   │   ├── database/      # DB connections
│   │   ├── middleware/    # Auth middleware
│   │   └── utils/         # Helper functions
│   └── main.py            # Application entry point
├── docs/                  # Documentation
├── data/uploads/          # Uploaded files
├── logs/                  # Application logs
├── requirements.txt       # Python dependencies
├── Dockerfile             # Docker image
├── docker-compose.yml     # Multi-container setup
├── nginx.conf             # Nginx configuration
├── .env.example           # Environment variables template
└── README.md              # This file
```

---

## 🚀 Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Postman or any HTTP client

### Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ChatFlow
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```
   
   ⚠️ **Important**: Change the `SECRET_KEY` in `.env` for production!

3. **Start all services**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - API: http://localhost:80
   - Swagger UI: http://localhost:80/docs
   - RabbitMQ Management: http://localhost:15672 (guest/guest)

5. **Test the API**
   - Open Swagger UI at http://localhost:80/docs
   - Register a user
   - Login to get JWT token
   - Use token for authenticated endpoints

### Local Development (Without Docker)

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start required services**
   ```bash
   # Start MongoDB, Redis, and RabbitMQ locally or use Docker:
   docker-compose up mongodb redis rabbitmq
   ```

3. **Update .env**
   ```env
   MONGODB_URL=mongodb://localhost:27017
   REDIS_HOST=localhost
   RABBITMQ_HOST=localhost
   ```

4. **Run the application**
   ```bash
   python -m app.main
   # OR
   uvicorn app.main:app --reload
   ```

---

## 📚 API Documentation

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login and get JWT token |
| GET | `/auth/me` | Get current user profile |

### Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/{user_id}` | Get user profile |
| PUT | `/users/profile` | Update own profile |
| POST | `/users/last-seen` | Update last seen |

### Chat

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chats` | Create or get chat |
| GET | `/chats` | Get all user chats |
| POST | `/chats/{chat_id}/messages` | Send message |
| GET | `/chats/{chat_id}/messages` | Get messages |
| DELETE | `/chats/{chat_id}/messages/{message_id}` | Delete message |
| POST | `/chats/{chat_id}/read` | Mark messages as read |

### Files

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/files/upload` | Upload file |
| GET | `/files/{file_id}` | Download file |

### WebSocket

| Endpoint | Description |
|----------|-------------|
| `ws://localhost/ws?token=<jwt>` | WebSocket connection |

**WebSocket Events:**
- `ping/pong`: Keep-alive
- `typing`: Typing indicators
- `new_message`: Real-time message delivery
- `user_status`: Online/offline status

### Monitoring

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/metrics` | Application metrics |

---

## 🧪 Testing

### Using Swagger UI

1. Open http://localhost:80/docs
2. Click on `/auth/register` endpoint
3. Click "Try it out"
4. Fill in user details and execute
5. Copy the `access_token` from response
6. Click "Authorize" button at top
7. Paste token in format: `Bearer <token>`
8. Now you can test all protected endpoints

### Using Postman

Import the provided Postman collection (if available) or:

1. **Register**
   ```
   POST http://localhost:80/auth/register
   Body: {
     "email": "test@example.com",
     "username": "testuser",
     "password": "password123"
   }
   ```

2. **Login**
   ```
   POST http://localhost:80/auth/login
   Body: {
     "email": "test@example.com",
     "password": "password123"
   }
   ```

3. **Use Token**
   Add header to all requests:
   ```
   Authorization: Bearer <your_token>
   ```

### WebSocket Testing

Use a WebSocket client (e.g., wscat, websocat, or browser extension):

```bash
# Install wscat
npm install -g wscat

# Connect
wscat -c "ws://localhost/ws?token=<your_jwt_token>"

# Send ping
{"type": "ping"}

# Send typing indicator
{"type": "typing", "chat_id": "...", "is_typing": true}
```

---

## 🎓 System Design Concepts

This project demonstrates the following system design concepts:

### 1. **Scalability**
- **Horizontal Scaling**: Add more servers behind load balancer
- **Vertical Scaling**: Increase server resources
- **Database Scaling**: Replication and sharding
- **Caching Strategy**: Redis for frequently accessed data

### 2. **High Availability**
- **Load Balancing**: Nginx distributes traffic
- **Database Replication**: MongoDB replica sets
- **Failover**: Automatic recovery from failures
- **Health Checks**: Monitor service health

### 3. **CAP Theorem**
- **Consistency**: Eventual consistency with MongoDB
- **Availability**: System remains available during partitions
- **Partition Tolerance**: Handles network failures

### 4. **Data Storage**
- **Document Database**: MongoDB for flexible schema
- **Indexing**: Optimized queries with indexes
- **Sharding**: Distribute data across multiple servers

### 5. **Caching**
- **Cache-Aside Pattern**: Load data on cache miss
- **TTL**: Automatic expiration of stale data
- **Distributed Cache**: Redis for shared cache across servers

### 6. **Message Queue**
- **Asynchronous Processing**: RabbitMQ for non-blocking operations
- **Decoupling**: Producer and consumer are independent
- **Reliability**: Message persistence and acknowledgments

### 7. **Real-time Communication**
- **WebSockets**: Bi-directional persistent connections
- **Pub/Sub Pattern**: Broadcast to multiple clients
- **Sticky Sessions**: Maintain connection to same server

### 8. **Monitoring & Observability**
- **Structured Logging**: JSON logs for analysis
- **Health Checks**: /health endpoint
- **Metrics**: /metrics endpoint (Prometheus-ready)

---

## 📈 Scalability

### Current Setup (Single Server)

```
1 Nginx + 1 FastAPI + 1 MongoDB + 1 Redis + 1 RabbitMQ
```

**Handles**: ~1000 concurrent users

### Scaled Setup (Production)

```
                     ┌──────────────┐
                     │Load Balancer │
                     └──────┬───────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
         ┌────────┐    ┌────────┐    ┌────────┐
         │FastAPI │    │FastAPI │    │FastAPI │
         │Server 1│    │Server 2│    │Server 3│
         └────┬───┘    └────┬───┘    └────┬───┘
              │             │             │
              └─────────────┼─────────────┘
                            │
              ┌─────────────┼─────────────┬─────────────┐
              ▼             ▼             ▼             ▼
         ┌─────────┐   ┌───────┐    ┌────────┐   ┌──────┐
         │MongoDB  │   │ Redis │    │RabbitMQ│   │  S3  │
         │Replica  │   │Cluster│    │Cluster │   │Files │
         └─────────┘   └───────┘    └────────┘   └──────┘
```

**Handles**: 100,000+ concurrent users

### Scalability Strategies

1. **Application Layer**
   - Deploy multiple FastAPI instances
   - Use load balancer (Nginx, AWS ALB)
   - Implement sticky sessions for WebSockets
   - Use Redis Pub/Sub for inter-server communication

2. **Database Layer**
   - MongoDB Replica Set (High Availability)
   - MongoDB Sharding (Horizontal Scaling)
   - Read replicas for read-heavy workloads
   - Indexes for query optimization

3. **Cache Layer**
   - Redis Cluster for distributed caching
   - Redis Sentinel for high availability
   - Cache frequently accessed data
   - Implement cache warming

4. **Message Queue**
   - RabbitMQ Cluster for high availability
   - Multiple consumers for parallel processing
   - Dead letter queues for failed messages

5. **File Storage**
   - Move to S3/Cloud Storage
   - CDN for global file delivery
   - Direct upload to S3 (presigned URLs)

6. **WebSocket Scaling**
   - Redis Pub/Sub for message broadcasting
   - Sticky sessions via load balancer
   - Separate WebSocket service

### Migration to Microservices

Extract modules into separate services:

```
API Gateway
    ├── Auth Service (users DB)
    ├── Chat Service (chats DB)
    ├── File Service (files DB + S3)
    ├── Notification Service (RabbitMQ consumer)
    └── WebSocket Service (stateful connections)
```

**Benefits**:
- Independent scaling
- Technology flexibility
- Better fault isolation
- Independent deployment

---

## 🔮 Future Enhancements

### Features
- [ ] Group chats
- [ ] Message reactions (emoji)
- [ ] Voice/video calling (WebRTC)
- [ ] End-to-end encryption
- [ ] Push notifications (FCM)
- [ ] Email notifications
- [ ] User blocking
- [ ] Message search
- [ ] Chat export

### Technical
- [ ] GraphQL API
- [ ] gRPC for internal services
- [ ] Kubernetes deployment
- [ ] Prometheus + Grafana monitoring
- [ ] ELK stack for logging
- [ ] CI/CD pipeline
- [ ] Integration tests
- [ ] Performance tests (Locust/JMeter)
- [ ] API rate limiting
- [ ] Content moderation

---

## 🎤 Viva Preparation

### Topics Covered

1. **System Design**
   - Modular architecture
   - Load balancing
   - Horizontal vs vertical scaling
   - Database design

2. **Distributed Systems**
   - CAP theorem
   - Eventual consistency
   - Message queues
   - Caching strategies

3. **Database**
   - MongoDB document model
   - Indexing strategies
   - Replication
   - Sharding

4. **Real-time Communication**
   - WebSocket protocol
   - Pub/Sub pattern
   - Scaling WebSockets

5. **Caching**
   - Cache-aside pattern
   - Redis data structures
   - Cache invalidation
   - Distributed caching

6. **Message Queue**
   - Producer-consumer pattern
   - Queue persistence
   - Competing consumers
   - Event-driven architecture

### Common Viva Questions

**Q: How would you scale this to 1 million users?**
A: Horizontal scaling with load balancer, MongoDB sharding, Redis cluster, multiple RabbitMQ nodes, and CDN for files.

**Q: What happens if MongoDB goes down?**
A: Implement replica set. If primary fails, a secondary is automatically promoted to primary.

**Q: How do WebSockets work across multiple servers?**
A: Use Redis Pub/Sub. When Server 1 receives a message, it publishes to Redis. Server 2 subscribes and sends to connected clients.

**Q: Why use message queue instead of direct API calls?**
A: Decoupling, asynchronous processing, load leveling, reliability, and scalability.

**Q: How would you prevent duplicate messages?**
A: Implement idempotency keys, use message deduplication, or maintain processed message IDs in cache.

**Q: Explain the CAP theorem in context of this application.**
A: We prioritize Availability and Partition tolerance (AP). Messages may be eventually consistent across replicas.

---

## 📄 License

This project is created for educational purposes.

---

## 👨‍💻 Author

Created for college System Design viva demonstration.

---

## 🙏 Acknowledgments

- FastAPI documentation
- MongoDB documentation
- Redis documentation
- RabbitMQ tutorials
- System Design Primer
- Designing Data-Intensive Applications

---

## 📞 Support

For questions or issues:
1. Check the inline code comments (extensive documentation)
2. Review the docs/ folder for detailed guides
3. Read the architecture notes in each module

---

**Happy Learning! 🚀**
