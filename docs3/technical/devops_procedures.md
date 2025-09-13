# DevOps Procedures

## Overview

This document outlines the DevOps procedures and practices for the AI CEO project, covering infrastructure, deployment, monitoring, and maintenance processes.

## Infrastructure as Code

### 1. Kubernetes Configuration
```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-ceo-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-ceo-api
  template:
    metadata:
      labels:
        app: ai-ceo-api
    spec:
      containers:
      - name: api
        image: ai-ceo/api:latest
        resources:
          requests:
            cpu: "500m"
            memory: "512Mi"
          limits:
            cpu: "1000m"
            memory: "1Gi"
        env:
        - name: MONGODB_URI
          valueFrom:
            secretKeyRef:
              name: mongodb-credentials
              key: uri
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 10
```

### 2. Terraform Configuration
```hcl
# main.tf
provider "aws" {
  region = "us-west-2"
}

module "vpc" {
  source = "terraform-aws-modules/vpc/aws"
  
  name = "ai-ceo-vpc"
  cidr = "10.0.0.0/16"
  
  azs             = ["us-west-2a", "us-west-2b"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]
  
  enable_nat_gateway = true
  single_nat_gateway = true
}

module "eks" {
  source = "terraform-aws-modules/eks/aws"
  
  cluster_name    = "ai-ceo-cluster"
  cluster_version = "1.24"
  
  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets
  
  eks_managed_node_groups = {
    main = {
      min_size     = 1
      max_size     = 5
      desired_size = 3
      
      instance_types = ["t3.medium"]
    }
  }
}
```

## CI/CD Pipeline

### 1. GitHub Actions Workflow
```yaml
# .github/workflows/main.yml
name: CI/CD Pipeline

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        pytest --cov
        
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Build Docker image
      run: docker build -t ai-ceo/api:${{ github.sha }} .
    
    - name: Push to registry
      run: |
        docker login -u ${{ secrets.DOCKER_USER }} -p ${{ secrets.DOCKER_PASSWORD }}
        docker push ai-ceo/api:${{ github.sha }}
        
  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
    - name: Deploy to EKS
      run: |
        aws eks update-kubeconfig --name ai-ceo-cluster
        kubectl set image deployment/ai-ceo-api api=ai-ceo/api:${{ github.sha }}
```

### 2. Deployment Strategy
```yaml
# deployment-strategy.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-ceo-api
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  minReadySeconds: 5
  revisionHistoryLimit: 10
```

## Monitoring and Alerting

### 1. Prometheus Configuration
```yaml
# prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "alert_rules.yml"

scrape_configs:
  - job_name: 'ai-ceo-api'
    static_configs:
      - targets: ['ai-ceo-api:8000']
    metrics_path: '/metrics'
    scheme: 'http'

  - job_name: 'mongodb'
    static_configs:
      - targets: ['mongodb-exporter:9216']

alerting:
  alertmanagers:
  - static_configs:
    - targets:
      - 'alertmanager:9093'
```

### 2. Alert Rules
```yaml
# alert_rules.yml
groups:
- name: ai-ceo-alerts
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
    for: 5m
    labels:
      severity: critical
    annotations:
      summary: High error rate detected
      description: Error rate is above 10% for 5 minutes

  - alert: HighLatency
    expr: http_request_duration_seconds{quantile="0.9"} > 1
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: High latency detected
      description: 90th percentile latency is above 1s
```

## Backup and Recovery

### 1. Database Backup
```python
# backup.py
import subprocess
from datetime import datetime

def backup_mongodb():
    """Create MongoDB backup and upload to S3."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f"backup_{timestamp}.gz"
    
    # Create backup
    subprocess.run([
        'mongodump',
        '--uri', os.environ['MONGODB_URI'],
        '--gzip',
        '--archive=' + backup_file
    ])
    
    # Upload to S3
    subprocess.run([
        'aws', 's3', 'cp',
        backup_file,
        f's3://ai-ceo-backups/{backup_file}'
    ])
```

### 2. Recovery Procedure
```bash
#!/bin/bash
# restore.sh

# Get latest backup
LATEST_BACKUP=$(aws s3 ls s3://ai-ceo-backups/ | sort | tail -n 1 | awk '{print $4}')

# Download backup
aws s3 cp s3://ai-ceo-backups/$LATEST_BACKUP .

# Restore database
mongorestore --uri $MONGODB_URI --gzip --archive=$LATEST_BACKUP

# Verify restoration
python manage.py verify_data
```

## Scaling Procedures

### 1. Horizontal Pod Autoscaling
```yaml
# hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: ai-ceo-api
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: ai-ceo-api
  minReplicas: 2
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

### 2. Database Scaling
```javascript
// mongodb-scaling.js
db.adminCommand({
  setFeatureCompatibilityVersion: "4.4"
});

// Enable sharding for database
sh.enableSharding("ai_ceo");

// Shard collection based on customer_id
sh.shardCollection(
  "ai_ceo.customers",
  { customer_id: "hashed" }
);
```

## Security Procedures

### 1. Secret Management
```yaml
# sealed-secrets.yaml
apiVersion: bitnami.com/v1alpha1
kind: SealedSecret
metadata:
  name: mongodb-credentials
spec:
  encryptedData:
    uri: AgBy8hCqjrDZF5...
```

### 2. Security Scanning
```yaml
# security-scan.yml
name: Security Scan

on:
  schedule:
    - cron: '0 0 * * *'

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Run Trivy vulnerability scanner
      uses: aquasecurity/trivy-action@master
      with:
        image-ref: 'ai-ceo/api:latest'
        format: 'table'
        exit-code: '1'
        severity: 'CRITICAL,HIGH'
```

## Incident Response

### 1. Incident Classification
```python
class IncidentSeverity:
    CRITICAL = {
        "response_time": "15 minutes",
        "resolution_time": "2 hours",
        "notification": ["slack", "pagerduty", "email"]
    }
    HIGH = {
        "response_time": "30 minutes",
        "resolution_time": "4 hours",
        "notification": ["slack", "email"]
    }
    MEDIUM = {
        "response_time": "2 hours",
        "resolution_time": "8 hours",
        "notification": ["slack"]
    }
    LOW = {
        "response_time": "24 hours",
        "resolution_time": "48 hours",
        "notification": ["email"]
    }
```

### 2. Incident Response Procedure
```python
class IncidentResponse:
    def __init__(self, incident):
        self.incident = incident
        self.logger = logging.getLogger(__name__)
    
    def handle_incident(self):
        """Handle an incident according to severity."""
        severity = self.classify_severity()
        
        # Log incident
        self.log_incident()
        
        # Notify team
        self.notify_team(severity)
        
        # Initial response
        self.initial_response()
        
        # Investigation
        root_cause = self.investigate()
        
        # Resolution
        self.resolve(root_cause)
        
        # Post-mortem
        self.create_postmortem()
    
    def create_postmortem(self):
        """Create incident postmortem document."""
        postmortem = {
            "incident_id": self.incident.id,
            "severity": self.incident.severity,
            "start_time": self.incident.start_time,
            "end_time": self.incident.end_time,
            "root_cause": self.incident.root_cause,
            "resolution": self.incident.resolution,
            "lessons_learned": self.incident.lessons,
            "action_items": self.incident.actions
        }
        return postmortem
```

## Performance Monitoring

### 1. Metrics Collection
```yaml
# prometheus-metrics.yaml
- job_name: 'ai-ceo-metrics'
  metrics_path: '/metrics'
  static_configs:
    - targets: ['ai-ceo-api:8000']
  metric_relabel_configs:
    - source_labels: [__name__]
      regex: 'http_requests_total'
      action: keep
```

### 2. Dashboard Configuration
```json
{
  "dashboard": {
    "id": "ai-ceo-dashboard",
    "title": "AI CEO Dashboard",
    "panels": [
      {
        "title": "Request Rate",
        "type": "graph",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "{{method}} {{path}}"
          }
        ]
      },
      {
        "title": "Error Rate",
        "type": "graph",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "rate(http_requests_total{status=~\"5..\"}[5m])",
            "legendFormat": "{{method}} {{path}}"
          }
        ]
      }
    ]
  }
}
```

## Maintenance Procedures

### 1. Database Maintenance
```python
# maintenance.py
class DatabaseMaintenance:
    def __init__(self):
        self.client = MongoClient(os.environ['MONGODB_URI'])
        self.db = self.client.ai_ceo
    
    def perform_maintenance(self):
        """Perform routine database maintenance."""
        # Compact collections
        for collection in self.db.list_collections():
            self.db.command("compact", collection["name"])
        
        # Update indexes
        self.update_indexes()
        
        # Archive old data
        self.archive_old_data()
    
    def update_indexes(self):
        """Update database indexes."""
        self.db.customers.create_index([("email", 1)], unique=True)
        self.db.orders.create_index([("customer_id", 1), ("created_at", -1)])
        self.db.payments.create_index([("order_id", 1)])
```

### 2. System Updates
```bash
#!/bin/bash
# system-update.sh

# Update system packages
apt-get update
apt-get upgrade -y

# Update Python packages
pip install --upgrade -r requirements.txt

# Update Node.js packages
npm update

# Restart services
systemctl restart nginx
systemctl restart gunicorn
``` 