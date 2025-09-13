# Troubleshooting Guide

This guide helps you diagnose and resolve common issues in the AI CEO platform.

## Table of Contents

1. [Common Issues](#common-issues)
2. [API Issues](#api-issues)
3. [Database Issues](#database-issues)
4. [AI Service Issues](#ai-service-issues)
5. [Authentication Issues](#authentication-issues)
6. [Performance Issues](#performance-issues)
7. [Integration Issues](#integration-issues)
8. [Deployment Issues](#deployment-issues)

## Common Issues

### Application Won't Start

1. **Check Environment Variables**
   ```bash
   # Verify .env file exists
   ls -la .env
   
   # Check required variables
   cat .env | grep -E "DATABASE_URL|REDIS_URL|SECRET_KEY"
   ```

2. **Check Dependencies**
   ```bash
   # Verify Python version
   python --version  # Should be 3.9+
   
   # Check installed packages
   pip list | grep -E "fastapi|sqlalchemy|celery"
   
   # Reinstall dependencies
   pip install -r requirements.txt
   ```

3. **Check Ports**
   ```bash
   # Check if ports are in use
   netstat -tulpn | grep -E "8000|5432|6379"
   
   # Kill process using port
   kill $(lsof -t -i:8000)
   ```

### Database Connection Issues

1. **Check Database Status**
   ```bash
   # PostgreSQL status
   systemctl status postgresql
   
   # Check connection
   psql -U aiceo_user -d aiceo -h localhost
   ```

2. **Verify Connection String**
   ```python
   # Test connection
   from sqlalchemy import create_engine
   from app.core.config import settings
   
   engine = create_engine(settings.DATABASE_URL)
   try:
       with engine.connect() as conn:
           result = conn.execute("SELECT 1")
           print("Connection successful")
   except Exception as e:
       print(f"Connection failed: {e}")
   ```

### Redis Connection Issues

1. **Check Redis Status**
   ```bash
   # Redis status
   systemctl status redis
   
   # Test connection
   redis-cli ping
   ```

2. **Verify Redis Configuration**
   ```python
   # Test Redis connection
   from redis import Redis
   from app.core.config import settings
   
   redis = Redis.from_url(settings.REDIS_URL)
   try:
       redis.ping()
       print("Redis connection successful")
   except Exception as e:
       print(f"Redis connection failed: {e}")
   ```

## API Issues

### Request Failures

1. **Check Request Format**
   ```python
   import requests
   
   # Test API endpoint
   def test_api_endpoint():
       url = "http://localhost:8000/api/v1/customers"
       headers = {
           "Authorization": f"Bearer {token}",
           "Content-Type": "application/json"
       }
       data = {
           "name": "Test Customer",
           "email": "test@example.com",
           "phone": "+1234567890"
       }
       
       try:
           response = requests.post(url, json=data, headers=headers)
           print(f"Status: {response.status_code}")
           print(f"Response: {response.json()}")
       except Exception as e:
           print(f"Request failed: {e}")
   ```

2. **Enable Debug Logging**
   ```python
   # app/core/logging.py
   import logging
   
   def setup_debug_logging():
       logging.basicConfig(level=logging.DEBUG)
       logging.getLogger("httpx").setLevel(logging.DEBUG)
       logging.getLogger("sqlalchemy").setLevel(logging.DEBUG)
   ```

### Rate Limiting Issues

```python
from app.services.rate_limit import RateLimitService

async def check_rate_limit(client_ip: str):
    """
    Debug rate limiting.
    """
    rate_limit = RateLimitService()
    
    # Check current usage
    current = await rate_limit.get_current_usage(client_ip)
    limit = await rate_limit.get_limit(client_ip)
    
    print(f"Current usage: {current}/{limit}")
    print(f"Reset time: {await rate_limit.get_reset_time(client_ip)}")
```

## Database Issues

### Migration Failures

1. **Check Migration Status**
   ```bash
   # Show current revision
   alembic current
   
   # Show migration history
   alembic history
   
   # Show migration SQL
   alembic upgrade head --sql
   ```

2. **Reset Migrations**
   ```bash
   # Reset database
   alembic downgrade base
   
   # Remove migration files
   rm -rf alembic/versions/*
   
   # Create fresh migration
   alembic revision --autogenerate -m "fresh_start"
   
   # Apply migration
   alembic upgrade head
   ```

### Query Performance Issues

```python
from app.db.session import SessionLocal
from sqlalchemy import text

async def diagnose_query_performance():
    """
    Diagnose slow queries.
    """
    async with SessionLocal() as session:
        # Enable query timing
        await session.execute(text("SET log_min_duration_statement = 0"))
        
        # Check query plan
        query = """
        EXPLAIN ANALYZE
        SELECT * FROM customers
        WHERE business_id = :business_id
        AND created_at > :start_date
        """
        result = await session.execute(
            text(query),
            {"business_id": 1, "start_date": "2024-01-01"}
        )
        print(result.fetchall())
```

## AI Service Issues

### OpenAI API Issues

```python
from app.services.ai import AIService
from openai import OpenAIError

async def diagnose_ai_service():
    """
    Diagnose AI service issues.
    """
    ai_service = AIService()
    
    try:
        # Test API key
        await ai_service.test_connection()
        
        # Test basic completion
        response = await ai_service.generate_response(
            "Test message"
        )
        print(f"AI response: {response}")
        
    except OpenAIError as e:
        if "authentication" in str(e).lower():
            print("API key issue")
        elif "rate limit" in str(e).lower():
            print("Rate limit exceeded")
        else:
            print(f"OpenAI error: {e}")
```

### Model Performance Issues

```python
from app.services.monitoring import AIMonitoring

async def monitor_ai_performance():
    """
    Monitor AI model performance.
    """
    monitoring = AIMonitoring()
    
    # Check response times
    response_times = await monitoring.get_response_times()
    print(f"Avg response time: {response_times['average']}ms")
    print(f"95th percentile: {response_times['p95']}ms")
    
    # Check error rates
    error_rates = await monitoring.get_error_rates()
    print(f"Error rate: {error_rates['rate']}%")
    print(f"Common errors: {error_rates['common_errors']}")
```

## Authentication Issues

### Token Issues

```python
from app.services.security import SecurityService
from jose import jwt

def diagnose_token_issues(token: str):
    """
    Diagnose JWT token issues.
    """
    security = SecurityService()
    
    try:
        # Decode token without verification
        unverified = jwt.decode(
            token,
            options={"verify_signature": False}
        )
        print(f"Token payload: {unverified}")
        
        # Check expiration
        if "exp" in unverified:
            exp = datetime.fromtimestamp(unverified["exp"])
            if exp < datetime.utcnow():
                print("Token expired")
            else:
                print(f"Token expires: {exp}")
        
        # Verify token
        verified = security.verify_token(token)
        print("Token verification successful")
        
    except Exception as e:
        print(f"Token error: {e}")
```

### Login Issues

```python
from app.services.auth import AuthService
from app.models.user import User

async def diagnose_login_issues(
    email: str,
    password: str
):
    """
    Diagnose login issues.
    """
    auth = AuthService()
    
    # Check user exists
    user = await User.get_by_email(email)
    if not user:
        print("User not found")
        return
    
    # Check account status
    if not user.is_active:
        print("Account inactive")
        return
    
    # Check password
    if not auth.verify_password(password, user.hashed_password):
        print("Invalid password")
        return
    
    print("Login credentials valid")
```

## Performance Issues

### Memory Usage

```python
import psutil
import os

def check_memory_usage():
    """
    Check application memory usage.
    """
    process = psutil.Process(os.getpid())
    
    # Memory info
    memory = process.memory_info()
    print(f"RSS: {memory.rss / 1024 / 1024:.2f} MB")
    print(f"VMS: {memory.vms / 1024 / 1024:.2f} MB")
    
    # Memory percent
    print(f"Memory %: {process.memory_percent():.2f}%")
    
    # System memory
    system = psutil.virtual_memory()
    print(f"System available: {system.available / 1024 / 1024:.2f} MB")
```

### CPU Usage

```python
def check_cpu_usage():
    """
    Check CPU usage.
    """
    process = psutil.Process(os.getpid())
    
    # CPU times
    cpu_times = process.cpu_times()
    print(f"User CPU time: {cpu_times.user:.2f}s")
    print(f"System CPU time: {cpu_times.system:.2f}s")
    
    # CPU percent
    print(f"CPU %: {process.cpu_percent(interval=1.0):.2f}%")
    
    # Number of threads
    print(f"Threads: {process.num_threads()}")
```

## Integration Issues

### WhatsApp Integration

```python
from app.services.whatsapp import WhatsAppService
from twilio.base.exceptions import TwilioRestException

async def diagnose_whatsapp():
    """
    Diagnose WhatsApp integration issues.
    """
    whatsapp = WhatsAppService()
    
    try:
        # Check Twilio credentials
        await whatsapp.verify_credentials()
        
        # Test message
        result = await whatsapp.send_message(
            to="+1234567890",
            message="Test message"
        )
        print(f"Message sent: {result.sid}")
        
    except TwilioRestException as e:
        if e.code == 20003:
            print("Authentication failed")
        elif e.code == 21211:
            print("Invalid phone number")
        else:
            print(f"Twilio error: {e}")
```

### Payment Integration

```python
from app.services.payment import PaymentService
from stripe.error import StripeError

async def diagnose_payment():
    """
    Diagnose payment integration issues.
    """
    payment = PaymentService()
    
    try:
        # Verify API key
        await payment.verify_credentials()
        
        # Test charge
        result = await payment.create_test_charge()
        print(f"Test charge: {result.id}")
        
    except StripeError as e:
        if isinstance(e, stripe.error.AuthenticationError):
            print("Invalid API key")
        elif isinstance(e, stripe.error.CardError):
            print(f"Card error: {e.error.message}")
        else:
            print(f"Stripe error: {e}")
```

## Deployment Issues

### Kubernetes Deployment

```bash
# Check pod status
kubectl get pods -n aiceo

# Check pod logs
kubectl logs -f deployment/aiceo-api -n aiceo

# Check events
kubectl get events -n aiceo

# Check config
kubectl describe configmap aiceo-config -n aiceo

# Check secrets
kubectl describe secret aiceo-secrets -n aiceo
```

### Docker Issues

```bash
# Check container status
docker ps -a | grep aiceo

# Check container logs
docker logs -f aiceo-api

# Check container resources
docker stats aiceo-api

# Check network
docker network inspect aiceo-network

# Rebuild container
docker-compose build --no-cache
```

### SSL Issues

```bash
# Check SSL certificate
openssl x509 -in /etc/nginx/ssl/aiceo.crt -text

# Test SSL connection
openssl s_client -connect api.aiceo.com:443

# Check SSL configuration
nginx -t

# Test HTTPS
curl -vI https://api.aiceo.com
``` 