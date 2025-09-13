# Configuration Guide

This guide explains how to configure the AI CEO platform for your specific needs.

## Environment Variables

### Core Settings

```env
# App settings
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=11520  # 8 days

# Database
POSTGRES_SERVER=db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-secure-password
POSTGRES_DB=aiceo

# Redis
REDIS_URL=redis://redis:6379/0
```

### API Keys

```env
# OpenAI
OPENAI_API_KEY=your-openai-api-key

# Twilio (WhatsApp)
TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token

# Razorpay
RAZORPAY_KEY_ID=your-razorpay-key-id
RAZORPAY_KEY_SECRET=your-razorpay-key-secret

# Stripe
STRIPE_API_KEY=your-stripe-api-key
```

## Configuration Files

### 1. Database Configuration

File: `app/core/config.py`

```python
POSTGRES_SERVER: str = "db"
POSTGRES_USER: str = "postgres"
POSTGRES_PASSWORD: str = "postgres"
POSTGRES_DB: str = "aiceo"
```

### 2. CORS Configuration

File: `app/main.py`

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 3. JWT Configuration

```python
SECRET_KEY: str = "your-secret-key"
ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
```

## Feature Configuration

### 1. AI Assistant

- Model: GPT-4
- Temperature: 0.7
- Max Tokens: 500
- System Prompt: Customizable in `app/core/ai.py`

### 2. WhatsApp Integration

- Default Number: +14155238886
- Message Templates: Configurable in `app/integrations/whatsapp.py`
- Webhook URL: `/api/v1/webhooks/whatsapp`

### 3. Payment Integration

- Supported Gateways: Razorpay, Stripe
- Currencies: INR, USD
- Webhook URLs:
  - Razorpay: `/api/v1/webhooks/razorpay`
  - Stripe: `/api/v1/webhooks/stripe`

## Security Configuration

### 1. Password Hashing

```python
# Using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
```

### 2. JWT Token

```python
# JWT configuration
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 8  # 8 days
```

### 3. Rate Limiting

```python
# Rate limiting configuration
RATE_LIMIT_PER_MINUTE = 60
```

## Logging Configuration

### 1. Application Logs

```python
# Logging configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

### 2. Access Logs

```python
# Access log configuration
ACCESS_LOG_FORMAT = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'
```

## Development vs Production

### Development

```env
DEBUG=True
ENVIRONMENT=development
RELOAD=True
LOG_LEVEL=DEBUG
```

### Production

```env
DEBUG=False
ENVIRONMENT=production
RELOAD=False
LOG_LEVEL=INFO
```

## Docker Configuration

### 1. Resource Limits

```yaml
services:
  web:
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M
```

### 2. Scaling Configuration

```yaml
services:
  web:
    deploy:
      replicas: 3
```

## Customization

### 1. Business Types

```python
BUSINESS_TYPES = [
    "retail",
    "restaurant",
    "salon",
    "service",
    "other"
]
```

### 2. Order Statuses

```python
ORDER_STATUSES = [
    "pending",
    "confirmed",
    "completed",
    "cancelled"
]
```

### 3. Payment Statuses

```python
PAYMENT_STATUSES = [
    "pending",
    "paid",
    "failed",
    "refunded"
]
```

## Monitoring Configuration

### 1. Health Checks

```yaml
services:
  web:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### 2. Metrics

```python
# Prometheus metrics configuration
ENABLE_METRICS = True
METRICS_PORT = 9090
```

## Backup Configuration

### 1. Database Backups

```python
# Backup configuration
BACKUP_RETENTION_DAYS = 30
BACKUP_TIME = "00:00"  # UTC
```

### 2. File Backups

```python
# File backup configuration
FILE_BACKUP_PATH = "/backups"
FILE_BACKUP_RETENTION = 7  # days
``` 