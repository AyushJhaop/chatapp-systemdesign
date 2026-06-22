# API Usage Guide

## Base URL

```
Local Development: http://localhost:80
```

## Authentication

All protected endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <your_jwt_token>
```

## API Endpoints

### 1. Authentication

#### Register User

**Endpoint**: `POST /auth/register`

**Request Body**:
```json
{
  "email": "john@example.com",
  "username": "johndoe",
  "password": "securepass123",
  "full_name": "John Doe"
}
```

**Response** (201 Created):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_id": "507f1f77bcf86cd799439011",
  "username": "johndoe",
  "email": "john@example.com"
}
```

#### Login

**Endpoint**: `POST /auth/login`

**Request Body**:
```json
{
  "email": "john@example.com",
  "password": "securepass123"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_id": "507f1f77bcf86cd799439011",
  "username": "johndoe",
  "email": "john@example.com"
}
```

#### Get Current User

**Endpoint**: `GET /auth/me`

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439011",
  "email": "john@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "created_at": "2024-01-01T00:00:00",
  "last_seen": "2024-01-01T12:00:00"
}
```

---

### 2. Users

#### Get User Profile

**Endpoint**: `GET /users/{user_id}`

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439011",
  "email": "john@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "created_at": "2024-01-01T00:00:00",
  "last_seen": "2024-01-01T12:00:00",
  "is_online": true
}
```

#### Update Profile

**Endpoint**: `PUT /users/profile`

**Headers**: `Authorization: Bearer <token>`

**Request Body**:
```json
{
  "username": "john_updated",
  "full_name": "John Updated Doe"
}
```

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439011",
  "email": "john@example.com",
  "username": "john_updated",
  "full_name": "John Updated Doe",
  "created_at": "2024-01-01T00:00:00",
  "last_seen": "2024-01-01T12:00:00",
  "is_online": true
}
```

#### Update Last Seen

**Endpoint**: `POST /users/last-seen`

**Headers**: `Authorization: Bearer <token>`

**Response** (204 No Content)

---

### 3. Chat

#### Create or Get Chat

**Endpoint**: `POST /chats`

**Headers**: `Authorization: Bearer <token>`

**Request Body**:
```json
{
  "participant_id": "507f1f77bcf86cd799439012"
}
```

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439013",
  "participant_ids": ["507f1f77bcf86cd799439011", "507f1f77bcf86cd799439012"],
  "participant_usernames": ["johndoe", "janedoe"],
  "created_at": "2024-01-01T00:00:00",
  "last_message": null,
  "last_message_at": null,
  "unread_count": 0
}
```

#### Get All Chats

**Endpoint**: `GET /chats`

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
[
  {
    "id": "507f1f77bcf86cd799439013",
    "participant_ids": ["507f1f77bcf86cd799439011", "507f1f77bcf86cd799439012"],
    "participant_usernames": ["johndoe", "janedoe"],
    "created_at": "2024-01-01T00:00:00",
    "last_message": "Hello!",
    "last_message_at": "2024-01-01T12:00:00",
    "unread_count": 2
  }
]
```

#### Send Message

**Endpoint**: `POST /chats/{chat_id}/messages`

**Headers**: `Authorization: Bearer <token>`

**Request Body**:
```json
{
  "content": "Hello, how are you?",
  "message_type": "text"
}
```

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439015",
  "chat_id": "507f1f77bcf86cd799439013",
  "sender_id": "507f1f77bcf86cd799439011",
  "sender_username": "johndoe",
  "content": "Hello, how are you?",
  "message_type": "text",
  "file_id": null,
  "created_at": "2024-01-01T12:00:00",
  "is_edited": false,
  "is_deleted": false,
  "read_by": []
}
```

#### Get Messages

**Endpoint**: `GET /chats/{chat_id}/messages?limit=50&skip=0`

**Headers**: `Authorization: Bearer <token>`

**Query Parameters**:
- `limit`: Number of messages (default: 50, max: 100)
- `skip`: Pagination offset (default: 0)

**Response** (200 OK):
```json
[
  {
    "id": "507f1f77bcf86cd799439015",
    "chat_id": "507f1f77bcf86cd799439013",
    "sender_id": "507f1f77bcf86cd799439011",
    "sender_username": "johndoe",
    "content": "Hello, how are you?",
    "message_type": "text",
    "file_id": null,
    "created_at": "2024-01-01T12:00:00",
    "is_edited": false,
    "is_deleted": false,
    "read_by": ["507f1f77bcf86cd799439012"]
  }
]
```

#### Delete Message

**Endpoint**: `DELETE /chats/{chat_id}/messages/{message_id}`

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "message": "Message deleted successfully"
}
```

#### Mark Messages as Read

**Endpoint**: `POST /chats/{chat_id}/read`

**Headers**: `Authorization: Bearer <token>`

**Request Body**:
```json
{
  "message_ids": ["507f1f77bcf86cd799439015", "507f1f77bcf86cd799439016"]
}
```

**Response** (204 No Content)

---

### 4. Files

#### Upload File

**Endpoint**: `POST /files/upload`

**Headers**: 
- `Authorization: Bearer <token>`
- `Content-Type: multipart/form-data`

**Request Body**: Form data with `file` field

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439020",
  "filename": "profile.jpg",
  "file_size": 102400,
  "file_type": "image/jpeg",
  "created_at": "2024-01-01T00:00:00",
  "download_url": "/files/507f1f77bcf86cd799439020"
}
```

#### Download File

**Endpoint**: `GET /files/{file_id}`

**Headers**: `Authorization: Bearer <token>`

**Response**: Binary file content

---

### 5. WebSocket

#### Connect

**Endpoint**: `ws://localhost/ws?token=<jwt_token>`

**Protocol**: WebSocket

#### Client → Server Messages

**Ping**:
```json
{
  "type": "ping"
}
```

**Typing Indicator**:
```json
{
  "type": "typing",
  "chat_id": "507f1f77bcf86cd799439013",
  "is_typing": true
}
```

#### Server → Client Messages

**Pong**:
```json
{
  "type": "pong"
}
```

**Typing Notification**:
```json
{
  "type": "typing",
  "chat_id": "507f1f77bcf86cd799439013",
  "user_id": "507f1f77bcf86cd799439012",
  "is_typing": true
}
```

**New Message**:
```json
{
  "type": "new_message",
  "message": {
    "id": "507f1f77bcf86cd799439015",
    "chat_id": "507f1f77bcf86cd799439013",
    "sender_id": "507f1f77bcf86cd799439012",
    "content": "Hi!",
    "created_at": "2024-01-01T12:00:00"
  }
}
```

**User Status**:
```json
{
  "type": "user_status",
  "user_id": "507f1f77bcf86cd799439012",
  "is_online": true
}
```

**Error**:
```json
{
  "type": "error",
  "message": "Invalid message format"
}
```

---

### 6. Monitoring

#### Health Check

**Endpoint**: `GET /health`

**Response** (200 OK):
```json
{
  "status": "healthy",
  "app": "ChatFlow",
  "version": "1.0.0",
  "services": {
    "mongodb": "connected",
    "redis": "connected",
    "rabbitmq": "connected"
  }
}
```

#### Metrics

**Endpoint**: `GET /metrics`

**Response** (200 OK):
```json
{
  "app": "ChatFlow",
  "version": "1.0.0",
  "active_websocket_connections": 42,
  "online_users": 42
}
```

---

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message here"
}
```

### Common Status Codes

- `200 OK`: Success
- `201 Created`: Resource created
- `204 No Content`: Success with no response body
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

---

## Complete Usage Example

### 1. Register Two Users

**User 1**:
```bash
curl -X POST http://localhost/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "username": "alice",
    "password": "password123",
    "full_name": "Alice Smith"
  }'
```

**User 2**:
```bash
curl -X POST http://localhost/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "bob@example.com",
    "username": "bob",
    "password": "password123",
    "full_name": "Bob Jones"
  }'
```

### 2. Login as Alice

```bash
curl -X POST http://localhost/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "password": "password123"
  }'
```

Save the `access_token` from response.

### 3. Create Chat with Bob

```bash
curl -X POST http://localhost/chats \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <alice_token>" \
  -d '{
    "participant_id": "<bob_user_id>"
  }'
```

### 4. Send Message

```bash
curl -X POST http://localhost/chats/<chat_id>/messages \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <alice_token>" \
  -d '{
    "content": "Hello Bob!",
    "message_type": "text"
  }'
```

### 5. Get Messages

```bash
curl -X GET "http://localhost/chats/<chat_id>/messages?limit=50" \
  -H "Authorization: Bearer <alice_token>"
```

### 6. Connect WebSocket

Using `wscat`:
```bash
wscat -c "ws://localhost/ws?token=<alice_token>"
```

Send ping:
```json
{"type": "ping"}
```

---

## Postman Collection

A Postman collection is available in the `docs/` folder for easy testing.

---

## Rate Limiting (Production)

In production, implement rate limiting:

```
100 requests per minute per IP
1000 requests per hour per user
```

---

## Pagination

Large result sets support pagination:

```
GET /chats/{chat_id}/messages?limit=50&skip=0
```

- `limit`: Items per page (max 100)
- `skip`: Number of items to skip

---

## WebSocket Best Practices

1. **Ping regularly** to keep connection alive
2. **Handle reconnection** on disconnect
3. **Validate token** before connecting
4. **Handle errors** gracefully

---

## Security

1. **Always use HTTPS** in production
2. **Never log tokens** or passwords
3. **Validate all inputs** on client side
4. **Handle errors** without exposing internals
5. **Implement rate limiting**
