# Troubleshooting Guide

## Common Issues and Solutions

### 1. Docker Container Issues

#### Problem: Containers won't start

**Symptoms**:
```bash
docker-compose up
# Error: Port already in use
```

**Solution**:
```bash
# Check what's using the port
lsof -i :80
lsof -i :8000
lsof -i :27017

# Stop the process or change port in docker-compose.yml
# Kill process: kill -9 <PID>

# Alternative: Use different ports
# Edit docker-compose.yml to use 8080 instead of 80
```

#### Problem: Out of disk space

**Symptoms**:
```
Error: no space left on device
```

**Solution**:
```bash
# Clean up Docker
docker system prune -a --volumes

# This removes:
# - Stopped containers
# - Unused networks
# - Dangling images
# - Build cache
```

#### Problem: Containers keep restarting

**Solution**:
```bash
# Check logs
docker-compose logs app

# Common issues:
# 1. Missing environment variables
# 2. Database not ready
# 3. Syntax error in code

# Restart with build
docker-compose down
docker-compose up --build
```

---

### 2. MongoDB Issues

#### Problem: Connection refused

**Symptoms**:
```
pymongo.errors.ServerSelectionTimeoutError: connection refused
```

**Solution**:
```bash
# Check if MongoDB is running
docker-compose ps mongodb

# If not running, start it
docker-compose up -d mongodb

# Check logs
docker-compose logs mongodb

# Restart MongoDB
docker-compose restart mongodb

# If still failing, clean restart
docker-compose down -v
docker-compose up -d mongodb
```

#### Problem: Authentication failed

**Symptoms**:
```
Authentication failed
```

**Solution**:
```bash
# Check .env file
cat .env | grep MONGODB

# Verify MongoDB URL
# Should be: mongodb://mongodb:27017 (not localhost)

# If using authentication:
MONGODB_URL=mongodb://username:password@mongodb:27017
```

#### Problem: Slow queries

**Solution**:
```bash
# Connect to MongoDB
docker exec -it chatflow-mongodb mongosh

# Check slow queries
use chatflow
db.setProfilingLevel(1, 100)  # Log queries > 100ms
db.system.profile.find().sort({ts:-1}).limit(5)

# Check if indexes exist
db.messages.getIndexes()

# Create missing indexes
db.messages.createIndex({ chat_id: 1, created_at: -1 })
```

---

### 3. Redis Issues

#### Problem: Redis connection error

**Symptoms**:
```
redis.exceptions.ConnectionError: Error connecting to Redis
```

**Solution**:
```bash
# Check if Redis is running
docker-compose ps redis

# Test Redis connection
docker exec -it chatflow-redis redis-cli ping
# Should return: PONG

# Check logs
docker-compose logs redis

# Restart Redis
docker-compose restart redis
```

#### Problem: Redis out of memory

**Symptoms**:
```
OOM command not allowed when used memory > 'maxmemory'
```

**Solution**:
```bash
# Check memory usage
docker exec -it chatflow-redis redis-cli info memory

# Increase maxmemory in docker-compose.yml
redis:
  command: redis-server --maxmemory 512mb --maxmemory-policy allkeys-lru

# Or clear cache
docker exec -it chatflow-redis redis-cli FLUSHALL
```

---

### 4. RabbitMQ Issues

#### Problem: RabbitMQ not accessible

**Symptoms**:
```
Connection refused to RabbitMQ
```

**Solution**:
```bash
# Check if RabbitMQ is running
docker-compose ps rabbitmq

# Check logs
docker-compose logs rabbitmq

# Access management UI
# http://localhost:15672
# Login: guest/guest

# Restart RabbitMQ
docker-compose restart rabbitmq
```

#### Problem: Queue filling up

**Solution**:
```bash
# Check queue depth via management UI
# Or via CLI
docker exec -it chatflow-rabbitmq rabbitmqctl list_queues

# Purge queue if needed (development only!)
docker exec -it chatflow-rabbitmq rabbitmqctl purge_queue notifications

# Scale consumers
# Ensure notification consumer is running
docker-compose logs app | grep "Notification consumer"
```

---

### 5. API Issues

#### Problem: 401 Unauthorized

**Symptoms**:
```json
{
  "detail": "Could not validate credentials"
}
```

**Solution**:
- Check if token is included in header: `Authorization: Bearer <token>`
- Verify token hasn't expired (30 minutes default)
- Login again to get new token
- Check SECRET_KEY hasn't changed

#### Problem: 500 Internal Server Error

**Solution**:
```bash
# Check application logs
docker-compose logs app

# Look for Python exceptions
# Common issues:
# 1. Database connection lost
# 2. Unhandled exception in code
# 3. Invalid data format

# Restart app
docker-compose restart app
```

#### Problem: Slow API responses

**Solution**:
```bash
# Check response times in logs

# Profile slow endpoints
# Add timing middleware to log request duration

# Common causes:
# 1. Missing database indexes
# 2. N+1 query problem
# 3. Large data transfer
# 4. No caching

# Check database performance
docker exec -it chatflow-mongodb mongosh
use chatflow
db.messages.find({chat_id: "..."}).explain("executionStats")
```

---

### 6. WebSocket Issues

#### Problem: WebSocket connection fails

**Symptoms**:
```
WebSocket connection failed
```

**Solution**:
- Verify URL: `ws://localhost/ws?token=<your_token>`
- Check token is valid (not expired)
- Ensure Nginx WebSocket proxy is configured
- Check firewall/antivirus isn't blocking WebSocket

**Test with wscat**:
```bash
npm install -g wscat
wscat -c "ws://localhost/ws?token=YOUR_TOKEN"
```

#### Problem: WebSocket disconnects randomly

**Solution**:
- Implement ping/pong keep-alive (already implemented)
- Check Nginx timeout settings
- Increase timeout in nginx.conf:
  ```nginx
  proxy_read_timeout 7d;
  proxy_send_timeout 7d;
  ```

#### Problem: Messages not received in real-time

**Solution**:
```bash
# Check if user is connected
# Via Redis
docker exec -it chatflow-redis redis-cli
SMEMBERS online_users

# Check WebSocket connections
docker-compose logs app | grep WebSocket

# Verify message is being sent via WebSocket
# Check send_personal_message function logs
```

---

### 7. File Upload Issues

#### Problem: File upload fails

**Symptoms**:
```json
{
  "detail": "File too large"
}
```

**Solution**:
```bash
# Check MAX_FILE_SIZE in .env
cat .env | grep MAX_FILE_SIZE

# Increase if needed
MAX_FILE_SIZE=10485760  # 10MB

# Restart app
docker-compose restart app

# Check upload directory permissions
ls -la data/uploads

# Fix permissions if needed
chmod 755 data/uploads
```

#### Problem: File not found after upload

**Solution**:
```bash
# Check if file exists
ls -la data/uploads/

# Check MongoDB for file metadata
docker exec -it chatflow-mongodb mongosh
use chatflow
db.files.find()

# Verify file_path in document matches actual file location
```

---

### 8. Performance Issues

#### Problem: High CPU usage

**Solution**:
```bash
# Check container CPU usage
docker stats

# Check which container is using CPU
# Common causes:
# 1. Infinite loop in code
# 2. Too many requests
# 3. Inefficient queries
# 4. Memory leak causing GC thrashing

# Scale horizontally if needed
docker-compose up --scale app=3
```

#### Problem: High memory usage

**Solution**:
```bash
# Check memory usage
docker stats

# Check for memory leaks
# Monitor memory over time

# Restart services
docker-compose restart

# Increase memory limits in docker-compose.yml
services:
  app:
    deploy:
      resources:
        limits:
          memory: 2G
```

---

### 9. Development Issues

#### Problem: Code changes not reflecting

**Solution**:
```bash
# If using volume mounts
# Changes should reflect automatically with --reload

# If not working:
# 1. Rebuild container
docker-compose up --build

# 2. Check if reload is enabled
# In Dockerfile: CMD ["uvicorn", "app.main:app", "--reload"]

# 3. Restart app service
docker-compose restart app
```

#### Problem: Python import errors

**Symptoms**:
```
ModuleNotFoundError: No module named 'xxx'
```

**Solution**:
```bash
# Check if package is in requirements.txt
cat requirements.txt | grep xxx

# Add if missing
echo "xxx==1.0.0" >> requirements.txt

# Rebuild container
docker-compose build app
docker-compose up -d app
```

---

### 10. Data Issues

#### Problem: Lost data after restart

**Solution**:
- Docker volumes are persistent by default
- Check if volumes exist:
  ```bash
  docker volume ls
  ```
- Don't use `docker-compose down -v` (removes volumes)
- Use `docker-compose down` instead

#### Problem: Need to reset database

**Solution**:
```bash
# WARNING: This deletes all data!

# Stop services
docker-compose down

# Remove volumes
docker volume rm chatflow_mongodb_data

# Restart
docker-compose up -d

# Database will be recreated with seed data
```

---

## Debugging Checklist

When something goes wrong, follow this checklist:

1. **Check service status**
   ```bash
   docker-compose ps
   ```

2. **Check logs**
   ```bash
   docker-compose logs --tail=100 <service-name>
   ```

3. **Check environment variables**
   ```bash
   cat .env
   ```

4. **Check network connectivity**
   ```bash
   docker network inspect chatflow_chatflow-network
   ```

5. **Check resource usage**
   ```bash
   docker stats
   ```

6. **Check health endpoints**
   ```bash
   curl http://localhost/health
   ```

7. **Restart services**
   ```bash
   docker-compose restart
   ```

8. **Clean restart**
   ```bash
   docker-compose down
   docker-compose up --build
   ```

---

## Getting Help

### Enable Debug Mode

Edit `.env`:
```env
DEBUG=True
LOG_LEVEL=DEBUG
```

Restart:
```bash
docker-compose restart app
```

View detailed logs:
```bash
docker-compose logs -f app
```

### Collect Debug Information

```bash
# System info
docker version
docker-compose version
uname -a

# Service status
docker-compose ps

# Resource usage
docker stats --no-stream

# Recent logs
docker-compose logs --tail=100 > debug.log

# Environment
cat .env > env.log

# Send debug.log and env.log (remove secrets first!)
```

---

## Advanced Debugging

### Access Container Shell

```bash
# FastAPI app
docker exec -it chatflow-app bash

# MongoDB
docker exec -it chatflow-mongodb mongosh

# Redis
docker exec -it chatflow-redis redis-cli

# RabbitMQ
docker exec -it chatflow-rabbitmq bash
```

### Monitor Database Queries

```bash
# MongoDB profiling
docker exec -it chatflow-mongodb mongosh
use chatflow
db.setProfilingLevel(2)  # Log all queries
db.system.profile.find().pretty()
```

### Monitor Redis Commands

```bash
docker exec -it chatflow-redis redis-cli MONITOR
```

### Monitor RabbitMQ

Access management UI: http://localhost:15672

- Check queue lengths
- Check message rates
- Check consumer status
- View connection details

---

## Prevention Tips

1. **Regular Monitoring**
   - Check logs daily
   - Monitor resource usage
   - Set up alerts

2. **Regular Backups**
   ```bash
   # Backup MongoDB
   docker exec chatflow-mongodb mongodump --out /tmp/backup
   docker cp chatflow-mongodb:/tmp/backup ./backup
   ```

3. **Keep Dependencies Updated**
   ```bash
   # Update Python packages
   pip list --outdated
   
   # Update Docker images
   docker-compose pull
   docker-compose up --build
   ```

4. **Use Health Checks**
   - Monitor `/health` endpoint
   - Set up uptime monitoring (UptimeRobot, Pingdom)

5. **Test Changes**
   - Test locally before deploying
   - Use staging environment
   - Run integration tests

---

## Still Having Issues?

1. Check inline code comments (extensive documentation)
2. Review architecture documentation in `docs/`
3. Search for similar issues in logs
4. Try clean restart: `docker-compose down -v && docker-compose up --build`
5. Check if issue is environment-specific (works in Docker but not locally?)

---

## Emergency Recovery

If everything breaks:

```bash
# Nuclear option - complete reset
docker-compose down -v
docker system prune -a
rm -rf data/uploads/*
cp .env.example .env
# Edit .env with your settings
docker-compose up --build

# System should be back to initial state
```

**Note**: This deletes ALL data!
