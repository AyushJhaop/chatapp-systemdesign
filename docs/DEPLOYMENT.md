# Deployment Guide

## Local Development Deployment

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum
- 10GB disk space

### Steps

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd ChatFlow
   ```

2. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env and change SECRET_KEY
   ```

3. **Build and Start**
   ```bash
   docker-compose up --build
   ```

4. **Verify Services**
   ```bash
   # Check all containers are running
   docker-compose ps
   
   # Check logs
   docker-compose logs -f app
   ```

5. **Access Application**
   - API: http://localhost
   - Swagger: http://localhost/docs
   - RabbitMQ: http://localhost:15672

### Stopping Services

```bash
# Stop services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

---

## Production Deployment

### Option 1: Docker Swarm

#### Prerequisites
- Docker Swarm cluster
- Shared storage for uploads
- External MongoDB/Redis/RabbitMQ (recommended)

#### Steps

1. **Initialize Swarm** (if not already)
   ```bash
   docker swarm init
   ```

2. **Create Secrets**
   ```bash
   echo "your-secret-key" | docker secret create secret_key -
   ```

3. **Deploy Stack**
   ```bash
   docker stack deploy -c docker-compose.yml chatflow
   ```

4. **Scale Services**
   ```bash
   docker service scale chatflow_app=3
   ```

5. **Monitor**
   ```bash
   docker service ls
   docker service logs chatflow_app
   ```

---

### Option 2: Kubernetes

#### Prerequisites
- Kubernetes cluster (EKS, GKE, AKS, or local Minikube)
- kubectl configured
- Helm (optional)

#### Kubernetes Manifests

**deployment.yaml**:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chatflow-api
  labels:
    app: chatflow
spec:
  replicas: 3
  selector:
    matchLabels:
      app: chatflow
  template:
    metadata:
      labels:
        app: chatflow
    spec:
      containers:
      - name: chatflow
        image: chatflow:latest
        ports:
        - containerPort: 8000
        env:
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: chatflow-secrets
              key: secret-key
        - name: MONGODB_URL
          value: "mongodb://mongodb-service:27017"
        - name: REDIS_HOST
          value: "redis-service"
        - name: RABBITMQ_HOST
          value: "rabbitmq-service"
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
```

**service.yaml**:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: chatflow-service
spec:
  selector:
    app: chatflow
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

**ingress.yaml**:
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: chatflow-ingress
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - chat.yourdomain.com
    secretName: chatflow-tls
  rules:
  - host: chat.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: chatflow-service
            port:
              number: 80
```

**hpa.yaml** (Horizontal Pod Autoscaler):
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: chatflow-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: chatflow-api
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

#### Deploy to Kubernetes

```bash
# Create namespace
kubectl create namespace chatflow

# Create secrets
kubectl create secret generic chatflow-secrets \
  --from-literal=secret-key=your-secret-key \
  -n chatflow

# Apply manifests
kubectl apply -f deployment.yaml -n chatflow
kubectl apply -f service.yaml -n chatflow
kubectl apply -f ingress.yaml -n chatflow
kubectl apply -f hpa.yaml -n chatflow

# Check status
kubectl get pods -n chatflow
kubectl get services -n chatflow
kubectl get hpa -n chatflow

# View logs
kubectl logs -f deployment/chatflow-api -n chatflow
```

---

### Option 3: AWS Deployment

#### Architecture

```
Internet
    ↓
Route 53 (DNS)
    ↓
CloudFront (CDN) [optional]
    ↓
Application Load Balancer
    ↓
ECS/EKS Cluster (Auto Scaling)
    ↓
├── FastAPI Containers
├── DocumentDB (MongoDB)
├── ElastiCache (Redis)
└── Amazon MQ (RabbitMQ)
    ↓
S3 (File Storage)
```

#### AWS Services

1. **ECS Fargate** (or EKS for Kubernetes)
   - Container orchestration
   - Auto-scaling
   - Load balancing

2. **DocumentDB**
   - MongoDB-compatible
   - Fully managed
   - Automatic backups

3. **ElastiCache for Redis**
   - Fully managed Redis
   - Automatic failover
   - Cluster mode

4. **Amazon MQ**
   - Managed RabbitMQ
   - High availability
   - Automatic patching

5. **S3**
   - Object storage for files
   - CloudFront CDN integration
   - Versioning and lifecycle policies

6. **Application Load Balancer**
   - SSL termination
   - WebSocket support
   - Health checks

7. **CloudWatch**
   - Logging
   - Metrics
   - Alarms

#### ECS Task Definition

```json
{
  "family": "chatflow",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "chatflow-api",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/chatflow:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "MONGODB_URL",
          "value": "mongodb://docdb-cluster:27017"
        },
        {
          "name": "REDIS_HOST",
          "value": "elasticache-cluster.cache.amazonaws.com"
        }
      ],
      "secrets": [
        {
          "name": "SECRET_KEY",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:chatflow/secret-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/chatflow",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

#### Deployment Steps

1. **Push Image to ECR**
   ```bash
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
   docker build -t chatflow .
   docker tag chatflow:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/chatflow:latest
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/chatflow:latest
   ```

2. **Create ECS Cluster**
   ```bash
   aws ecs create-cluster --cluster-name chatflow-cluster
   ```

3. **Register Task Definition**
   ```bash
   aws ecs register-task-definition --cli-input-json file://task-definition.json
   ```

4. **Create Service**
   ```bash
   aws ecs create-service \
     --cluster chatflow-cluster \
     --service-name chatflow-service \
     --task-definition chatflow \
     --desired-count 3 \
     --launch-type FARGATE \
     --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
     --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=chatflow-api,containerPort=8000"
   ```

---

### Option 4: Google Cloud Platform

#### Services

1. **Cloud Run** (Serverless containers)
2. **Cloud SQL** (MongoDB Atlas integration)
3. **Memorystore** (Redis)
4. **Cloud Pub/Sub** (Alternative to RabbitMQ)
5. **Cloud Storage** (Files)

#### Deployment

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/chatflow

# Deploy to Cloud Run
gcloud run deploy chatflow \
  --image gcr.io/PROJECT_ID/chatflow \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars "MONGODB_URL=..." \
  --max-instances 10 \
  --min-instances 1
```

---

### Option 5: Azure

#### Services

1. **Azure Container Instances** or **AKS**
2. **Azure Cosmos DB** (MongoDB API)
3. **Azure Cache for Redis**
4. **Azure Service Bus** (Alternative to RabbitMQ)
5. **Azure Blob Storage**

---

## Environment Variables

### Required

```env
SECRET_KEY=<strong-random-key>
MONGODB_URL=<mongodb-connection-string>
REDIS_HOST=<redis-host>
RABBITMQ_HOST=<rabbitmq-host>
```

### Optional

```env
DEBUG=False
LOG_LEVEL=INFO
CORS_ORIGINS=https://yourdomain.com
MAX_FILE_SIZE=5242880
UPLOAD_DIR=/app/data/uploads
```

---

## SSL/TLS Configuration

### Let's Encrypt with Nginx

1. **Install Certbot**
   ```bash
   apt-get install certbot python3-certbot-nginx
   ```

2. **Obtain Certificate**
   ```bash
   certbot --nginx -d yourdomain.com
   ```

3. **Auto-renewal**
   ```bash
   certbot renew --dry-run
   ```

### AWS Certificate Manager

1. Request certificate in ACM
2. Add to ALB listener
3. Automatic renewal

---

## Monitoring Setup

### Prometheus + Grafana

**prometheus.yml**:
```yaml
scrape_configs:
  - job_name: 'chatflow'
    static_configs:
      - targets: ['chatflow-service:8000']
    metrics_path: '/metrics'
    scrape_interval: 30s
```

**Deploy**:
```bash
docker-compose -f docker-compose.monitoring.yml up -d
```

Access Grafana: http://localhost:3000

### CloudWatch (AWS)

- Enable ECS container insights
- Create custom metrics from `/metrics` endpoint
- Set up alarms for:
  - CPU > 80%
  - Memory > 80%
  - Error rate > 1%

---

## Backup Strategy

### MongoDB

```bash
# Backup
mongodump --uri="mongodb://..." --out=/backup

# Restore
mongorestore --uri="mongodb://..." /backup
```

### Automated Backups

- MongoDB Atlas: Automatic backups
- AWS DocumentDB: Automated snapshots
- Kubernetes: CronJob for backups

---

## Scaling Guidelines

### When to Scale

- CPU > 70% for 5+ minutes
- Memory > 80%
- Response time > 1 second
- WebSocket connections > 1000 per instance

### How to Scale

**Horizontal Scaling**:
```bash
# Docker Swarm
docker service scale chatflow_app=5

# Kubernetes
kubectl scale deployment chatflow-api --replicas=5

# ECS
aws ecs update-service --service chatflow-service --desired-count 5
```

**Vertical Scaling**:
- Increase container resources (CPU, memory)
- Upgrade instance types

---

## Rollback Strategy

### Docker Swarm

```bash
docker service rollback chatflow_app
```

### Kubernetes

```bash
kubectl rollout undo deployment/chatflow-api
```

### ECS

```bash
aws ecs update-service --service chatflow-service --task-definition chatflow:previous
```

---

## Health Checks

All deployment platforms should monitor:

- **Endpoint**: `/health`
- **Interval**: 30 seconds
- **Timeout**: 5 seconds
- **Healthy threshold**: 2 consecutive successes
- **Unhealthy threshold**: 3 consecutive failures

---

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker logs <container-id>
kubectl logs <pod-name>

# Common issues:
# - Missing environment variables
# - Database connection failure
# - Port already in use
```

### Database Connection Issues

```bash
# Test connection
docker exec -it chatflow-mongodb mongosh

# Check network
docker network ls
docker network inspect chatflow_chatflow-network
```

### High Memory Usage

- Check for memory leaks
- Increase container memory limit
- Enable garbage collection monitoring
- Review large data queries

### Slow Response Times

- Check database indexes
- Review slow query logs
- Increase cache TTL
- Scale horizontally

---

## Security Checklist

- [ ] Change default SECRET_KEY
- [ ] Use strong database passwords
- [ ] Enable SSL/TLS
- [ ] Configure firewall rules
- [ ] Enable authentication on MongoDB
- [ ] Use secrets manager for sensitive data
- [ ] Enable rate limiting
- [ ] Regularly update dependencies
- [ ] Enable audit logging
- [ ] Implement CORS restrictions

---

## Cost Optimization

### AWS

- Use Fargate Spot for non-critical workloads
- Reserved instances for predictable load
- S3 lifecycle policies for old files
- ElastiCache reserved nodes

### GCP

- Committed use discounts
- Preemptible instances for dev/test
- Cloud Storage lifecycle rules

### Azure

- Reserved VM instances
- Azure Hybrid Benefit
- Cool storage for archives

---

## Support & Maintenance

- Monitor logs daily
- Review metrics weekly
- Update dependencies monthly
- Backup testing quarterly
- Disaster recovery drill yearly
