# Deployment Guide

This guide provides comprehensive instructions for deploying the AI CEO platform in production environments.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Architecture Overview](#architecture-overview)
3. [Deployment Options](#deployment-options)
4. [Infrastructure Setup](#infrastructure-setup)
5. [Application Deployment](#application-deployment)
6. [Monitoring and Logging](#monitoring-and-logging)
7. [Scaling](#scaling)
8. [Backup and Recovery](#backup-and-recovery)
9. [Security Considerations](#security-considerations)
10. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- Docker 20.10+
- Kubernetes 1.24+
- PostgreSQL 14+
- Redis 6.2+
- Python 3.9+

### Required Tools

```bash
# Infrastructure management
terraform >= 1.0.0
kubectl >= 1.24.0
helm >= 3.8.0

# Monitoring
prometheus-operator
grafana >= 8.0.0

# Logging
fluentd >= 1.14.0
elasticsearch >= 7.17.0
kibana >= 7.17.0
```

### Access Requirements

- Cloud provider credentials
- Domain name and SSL certificates
- API keys for external services
  - OpenAI
  - Twilio
  - Payment gateways

## Architecture Overview

```mermaid
graph TD
    A[Load Balancer] --> B[API Gateway]
    B --> C[FastAPI Service]
    B --> D[WebSocket Service]
    C --> E[Redis Cache]
    C --> F[PostgreSQL]
    C --> G[Celery Workers]
    G --> H[Message Queue]
    C --> I[Object Storage]
    C --> J[External APIs]
```

## Deployment Options

### 1. Kubernetes (Recommended)

```yaml
# kubernetes/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: aiceo-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: aiceo-api
  template:
    metadata:
      labels:
        app: aiceo-api
    spec:
      containers:
      - name: aiceo-api
        image: aiceo/api:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: aiceo-secrets
              key: database-url
```

### 2. Docker Compose

```yaml
# docker-compose.yml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/aiceo
    depends_on:
      - db
      - redis
      - celery

  db:
    image: postgres:14
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6.2
    volumes:
      - redis_data:/data

  celery:
    build: .
    command: celery -A app.worker worker --loglevel=info
    depends_on:
      - redis
```

## Infrastructure Setup

### 1. Terraform Configuration

```hcl
# main.tf
provider "aws" {
  region = "us-west-2"
}

module "vpc" {
  source = "terraform-aws-modules/vpc/aws"
  name = "aiceo-vpc"
  cidr = "10.0.0.0/16"
  
  azs             = ["us-west-2a", "us-west-2b"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]
}

module "eks" {
  source = "terraform-aws-modules/eks/aws"
  cluster_name = "aiceo-cluster"
  vpc_id = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets
}
```

### 2. Database Setup

```sql
-- Initialize database
CREATE DATABASE aiceo;
CREATE USER aiceo_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE aiceo TO aiceo_user;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
```

### 3. Redis Configuration

```conf
# redis.conf
maxmemory 2gb
maxmemory-policy allkeys-lru
appendonly yes
appendfsync everysec
```

## Application Deployment

### 1. Environment Configuration

```bash
# .env.production
DATABASE_URL=postgresql://user:pass@db:5432/aiceo
REDIS_URL=redis://redis:6379/0
SECRET_KEY=your-secret-key
OPENAI_API_KEY=your-openai-key
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
```

### 2. Kubernetes Deployment

```bash
# Deploy infrastructure
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/secrets.yaml
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/storage.yaml

# Deploy application
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl apply -f kubernetes/ingress.yaml
```

### 3. Database Migrations

```bash
# Run migrations
alembic upgrade head

# Verify database status
alembic current
```

## Monitoring and Logging

### 1. Prometheus Configuration

```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'aiceo-api'
    static_configs:
      - targets: ['aiceo-api:8000']
```

### 2. Grafana Dashboards

```json
{
  "dashboard": {
    "id": null,
    "title": "AI CEO Metrics",
    "panels": [
      {
        "title": "API Request Rate",
        "type": "graph",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])"
          }
        ]
      }
    ]
  }
}
```

### 3. Logging Configuration

```yaml
# fluentd.conf
<source>
  @type forward
  port 24224
</source>

<match **>
  @type elasticsearch
  host elasticsearch
  port 9200
  logstash_format true
</match>
```

## Scaling

### 1. Horizontal Pod Autoscaling

```yaml
# hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: aiceo-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: aiceo-api
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

### 2. Database Scaling

```sql
-- Enable connection pooling
ALTER SYSTEM SET max_connections = '200';
ALTER SYSTEM SET shared_buffers = '4GB';
ALTER SYSTEM SET effective_cache_size = '12GB';
```

### 3. Redis Cluster Setup

```bash
# Initialize Redis cluster
redis-cli --cluster create \
  127.0.0.1:7000 127.0.0.1:7001 \
  127.0.0.1:7002 127.0.0.1:7003 \
  127.0.0.1:7004 127.0.0.1:7005 \
  --cluster-replicas 1
```

## Backup and Recovery

### 1. Database Backup

```bash
# Automated backup script
#!/bin/bash
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/postgres"

pg_dump -Fc -U aiceo_user aiceo > "$BACKUP_DIR/aiceo_$TIMESTAMP.dump"
```

### 2. Redis Backup

```bash
# Redis backup configuration
dir /var/lib/redis
dbfilename dump.rdb
save 900 1
save 300 10
save 60 10000
```

### 3. Application State

```yaml
# PVC for application state
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: aiceo-state
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
```

## Security Considerations

### 1. Network Security

```yaml
# network-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: aiceo-network-policy
spec:
  podSelector:
    matchLabels:
      app: aiceo-api
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: ingress-nginx
    ports:
    - protocol: TCP
      port: 8000
```

### 2. Secret Management

```yaml
# sealed-secrets.yaml
apiVersion: bitnami.com/v1alpha1
kind: SealedSecret
metadata:
  name: aiceo-secrets
spec:
  encryptedData:
    DATABASE_URL: AgBy8i...
    OPENAI_API_KEY: AgBy8i...
```

### 3. SSL Configuration

```nginx
# nginx.conf
server {
    listen 443 ssl;
    server_name api.aiceo.com;

    ssl_certificate /etc/nginx/ssl/aiceo.crt;
    ssl_certificate_key /etc/nginx/ssl/aiceo.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
}
```

## Troubleshooting

### 1. Health Checks

```yaml
# deployment.yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /ready
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5
```

### 2. Common Issues

1. **Database Connection Issues**
   ```bash
   # Check database connectivity
   kubectl exec -it ${POD_NAME} -- pg_isready -h ${DB_HOST}
   ```

2. **Redis Connection Issues**
   ```bash
   # Verify Redis connection
   kubectl exec -it ${POD_NAME} -- redis-cli -h ${REDIS_HOST} ping
   ```

3. **Application Logs**
   ```bash
   # View application logs
   kubectl logs -f deployment/aiceo-api
   ```

### 3. Debugging Tools

```bash
# Install debugging tools in container
apt-get update && apt-get install -y \
  curl \
  netcat \
  postgresql-client \
  redis-tools
``` 