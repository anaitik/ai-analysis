# Monitoring Guide

This guide details how to monitor and maintain the AI CEO platform's health and performance.

## Table of Contents

1. [Overview](#overview)
2. [System Metrics](#system-metrics)
3. [Application Metrics](#application-metrics)
4. [Business Metrics](#business-metrics)
5. [Logging](#logging)
6. [Alerting](#alerting)
7. [Dashboards](#dashboards)
8. [Best Practices](#best-practices)

## Overview

The AI CEO platform uses the following monitoring stack:

- Prometheus for metrics collection
- Grafana for visualization
- ELK Stack for log aggregation
- AlertManager for alerting
- Custom business metrics collection

## System Metrics

### Prometheus Configuration

```yaml
# prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'aiceo-api'
    static_configs:
      - targets: ['aiceo-api:8000']
    metrics_path: '/metrics'
    scheme: 'http'

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']

  - job_name: 'postgres-exporter'
    static_configs:
      - targets: ['postgres-exporter:9187']

  - job_name: 'redis-exporter'
    static_configs:
      - targets: ['redis-exporter:9121']
```

### System Metrics Collection

```python
from prometheus_client import Counter, Histogram, Gauge
from app.core.monitoring import metrics

# Request metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

# Response time
REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

# Resource usage
MEMORY_USAGE = Gauge(
    'memory_usage_bytes',
    'Memory usage in bytes'
)

CPU_USAGE = Gauge(
    'cpu_usage_percent',
    'CPU usage percentage'
)
```

### Resource Monitoring

```python
import psutil
from app.core.monitoring import metrics

async def collect_system_metrics():
    """
    Collect system resource metrics.
    """
    # Memory metrics
    memory = psutil.virtual_memory()
    metrics.MEMORY_USAGE.set(memory.used)
    
    # CPU metrics
    cpu_percent = psutil.cpu_percent(interval=1)
    metrics.CPU_USAGE.set(cpu_percent)
    
    # Disk metrics
    disk = psutil.disk_usage('/')
    metrics.DISK_USAGE.set(disk.percent)
```

## Application Metrics

### FastAPI Middleware

```python
from fastapi import FastAPI, Request
from time import time
from app.core.monitoring import metrics

app = FastAPI()

@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    """
    Monitor HTTP requests.
    """
    start_time = time()
    
    # Process request
    response = await call_next(request)
    
    # Record metrics
    duration = time() - start_time
    metrics.REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    metrics.REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response
```

### Database Monitoring

```python
from sqlalchemy import event
from app.db.session import engine
from app.core.monitoring import metrics

@event.listens_for(engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """
    Monitor database queries.
    """
    conn.info.setdefault('query_start_time', []).append(time())

@event.listens_for(engine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """
    Record query execution time.
    """
    total = time() - conn.info['query_start_time'].pop()
    metrics.DB_QUERY_DURATION.observe(total)
```

### Cache Monitoring

```python
from functools import wraps
from app.core.monitoring import metrics

def monitor_cache(func):
    """
    Monitor cache operations.
    """
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time()
        try:
            result = await func(*args, **kwargs)
            metrics.CACHE_HITS.inc()
            return result
        except KeyError:
            metrics.CACHE_MISSES.inc()
            return None
        finally:
            duration = time() - start_time
            metrics.CACHE_OPERATION_DURATION.observe(duration)
    return wrapper
```

## Business Metrics

### Order Metrics

```python
from app.models.order import Order
from app.core.monitoring import metrics

async def collect_order_metrics():
    """
    Collect order-related metrics.
    """
    # Total orders
    total_orders = await Order.count()
    metrics.TOTAL_ORDERS.set(total_orders)
    
    # Orders by status
    for status in ['pending', 'processing', 'completed']:
        count = await Order.filter(status=status).count()
        metrics.ORDERS_BY_STATUS.labels(status=status).set(count)
    
    # Average order value
    avg_value = await Order.get_average_value()
    metrics.AVERAGE_ORDER_VALUE.set(avg_value)
```

### Customer Metrics

```python
from app.models.customer import Customer
from app.core.monitoring import metrics

async def collect_customer_metrics():
    """
    Collect customer-related metrics.
    """
    # Total customers
    total_customers = await Customer.count()
    metrics.TOTAL_CUSTOMERS.set(total_customers)
    
    # Active customers (last 30 days)
    active_customers = await Customer.get_active_count()
    metrics.ACTIVE_CUSTOMERS.set(active_customers)
    
    # Customer satisfaction
    satisfaction = await Customer.get_average_satisfaction()
    metrics.CUSTOMER_SATISFACTION.set(satisfaction)
```

## Logging

### Logging Configuration

```python
# app/core/logging.py
import logging
from elasticsearch import AsyncElasticsearch
from app.core.config import settings

class ElasticHandler(logging.Handler):
    """
    Custom logging handler for Elasticsearch.
    """
    def __init__(self):
        super().__init__()
        self.es = AsyncElasticsearch([settings.ELASTICSEARCH_URL])
    
    async def emit(self, record):
        """
        Send log to Elasticsearch.
        """
        try:
            doc = {
                'timestamp': record.created,
                'level': record.levelname,
                'message': record.getMessage(),
                'module': record.module,
                'function': record.funcName,
                'line': record.lineno,
                'extra': record.__dict__.get('extra', {})
            }
            
            await self.es.index(
                index=f"logs-{datetime.now():%Y.%m.%d}",
                document=doc
            )
        except Exception as e:
            print(f"Failed to send log to Elasticsearch: {e}")
```

### Structured Logging

```python
import structlog
from app.core.logging import processors

logger = structlog.get_logger()

def setup_structured_logging():
    """
    Configure structured logging.
    """
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        wrapper_class=structlog.BoundLogger,
        cache_logger_on_first_use=True,
    )
```

## Alerting

### Alert Rules

```yaml
# alertmanager/rules.yml
groups:
  - name: aiceo_alerts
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
        expr: http_request_duration_seconds{quantile="0.9"} > 2
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: High latency detected
          description: 90th percentile latency is above 2 seconds

      - alert: LowDiskSpace
        expr: disk_free_percent < 10
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: Low disk space
          description: Less than 10% disk space remaining
```

### Alert Handlers

```python
from app.services.notification import NotificationService
from app.core.monitoring import alerts

async def handle_alert(alert: dict):
    """
    Handle monitoring alerts.
    """
    notification = NotificationService()
    
    # Determine severity and channel
    severity = alert.get('labels', {}).get('severity', 'info')
    if severity == 'critical':
        await notification.send_sms(alert)
        await notification.send_email(alert)
    elif severity == 'warning':
        await notification.send_email(alert)
    
    # Log alert
    logger.warning('Alert received', 
        alert_name=alert.get('alertname'),
        severity=severity,
        description=alert.get('annotations', {}).get('description')
    )
```

## Dashboards

### Grafana Dashboard Configuration

```json
{
  "dashboard": {
    "id": null,
    "title": "AI CEO Overview",
    "panels": [
      {
        "title": "Request Rate",
        "type": "graph",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "{{method}} {{endpoint}}"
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
            "legendFormat": "{{endpoint}}"
          }
        ]
      },
      {
        "title": "Response Time",
        "type": "graph",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m])",
            "legendFormat": "{{endpoint}}"
          }
        ]
      }
    ]
  }
}
```

### Custom Metrics Dashboard

```python
from app.services.dashboard import DashboardService
from app.core.monitoring import metrics

async def create_business_dashboard(business_id: int):
    """
    Create business metrics dashboard.
    """
    dashboard = DashboardService()
    
    # Collect metrics
    revenue_data = await metrics.get_revenue_metrics(business_id)
    customer_data = await metrics.get_customer_metrics(business_id)
    order_data = await metrics.get_order_metrics(business_id)
    
    # Create visualizations
    revenue_chart = dashboard.create_line_chart(
        title="Revenue Over Time",
        data=revenue_data,
        x_axis="date",
        y_axis="revenue"
    )
    
    customer_chart = dashboard.create_bar_chart(
        title="Customer Growth",
        data=customer_data,
        x_axis="month",
        y_axis="new_customers"
    )
    
    order_chart = dashboard.create_pie_chart(
        title="Order Status Distribution",
        data=order_data,
        dimension="status",
        metric="count"
    )
    
    # Create dashboard
    await dashboard.create(
        title="Business Overview",
        charts=[revenue_chart, customer_chart, order_chart]
    )
```

## Best Practices

### 1. Metric Naming

```python
# Good metric names
http_requests_total
http_request_duration_seconds
memory_usage_bytes

# Bad metric names
requests  # Too vague
http_stuff  # Unclear
latency_ms  # Units in name
```

### 2. Label Usage

```python
# Good label usage
REQUEST_COUNT.labels(
    method="GET",
    endpoint="/api/v1/customers",
    status=200
).inc()

# Bad label usage
REQUEST_COUNT.labels(
    method="GET",
    endpoint="/api/v1/customers",
    status=200,
    user="john",  # Too high cardinality
    timestamp="2024-02-21"  # Unnecessary
).inc()
```

### 3. Performance Impact

```python
from functools import wraps
from app.core.monitoring import metrics

def monitor_performance(func):
    """
    Monitor function performance with minimal overhead.
    """
    @wraps(func)
    async def wrapper(*args, **kwargs):
        # Use monotonic time for accurate measurements
        start = time.monotonic()
        try:
            return await func(*args, **kwargs)
        finally:
            duration = time.monotonic() - start
            # Use labels sparingly
            metrics.FUNCTION_DURATION.labels(
                function=func.__name__
            ).observe(duration)
    return wrapper
```

### 4. Resource Management

```python
async def cleanup_old_metrics():
    """
    Clean up old metrics to manage storage.
    """
    # Delete metrics older than 30 days
    cutoff = datetime.now() - timedelta(days=30)
    
    # Clean up Prometheus data
    await prometheus.delete_series(
        match=['http_requests_total'],
        start=cutoff
    )
    
    # Clean up logs
    await elasticsearch.delete_by_query(
        index='logs-*',
        body={
            'query': {
                'range': {
                    'timestamp': {
                        'lt': cutoff.isoformat()
                    }
                }
            }
        }
    )
``` 