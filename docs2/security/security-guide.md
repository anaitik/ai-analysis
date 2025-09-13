# Security Guide

This document outlines the security measures and best practices implemented in the AI CEO platform.

## Table of Contents

1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Authorization](#authorization)
4. [Data Protection](#data-protection)
5. [API Security](#api-security)
6. [Infrastructure Security](#infrastructure-security)
7. [Monitoring and Auditing](#monitoring-and-auditing)
8. [Compliance](#compliance)
9. [Security Best Practices](#security-best-practices)

## Overview

The AI CEO platform implements multiple layers of security:

- Authentication and authorization
- Data encryption
- API security
- Infrastructure protection
- Audit logging
- Compliance measures

## Authentication

### JWT Implementation

```python
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

class SecurityService:
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
    
    def create_access_token(self, data: dict) -> str:
        """
        Create JWT access token.
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(
            minutes=self.access_token_expire_minutes
        )
        to_encode.update({"exp": expire})
        
        return jwt.encode(
            to_encode,
            self.secret_key,
            algorithm=self.algorithm
        )
    
    def verify_token(self, token: str) -> dict:
        """
        Verify JWT token.
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            return payload
        except JWTError:
            raise InvalidTokenError()
    
    def hash_password(self, password: str) -> str:
        """
        Hash password using bcrypt.
        """
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify password against hash.
        """
        return self.pwd_context.verify(plain_password, hashed_password)
```

### Authentication Middleware

```python
from fastapi import Request, HTTPException
from fastapi.security import HTTPBearer
from app.services.security import SecurityService

security = HTTPBearer()
security_service = SecurityService()

async def authenticate_request(request: Request):
    """
    Authenticate incoming requests.
    """
    try:
        auth = await security(request)
        payload = security_service.verify_token(auth.credentials)
        request.state.user = payload
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials"
        )
```

## Authorization

### Role-Based Access Control

```python
from enum import Enum
from functools import wraps
from fastapi import HTTPException

class Role(str, Enum):
    ADMIN = "admin"
    BUSINESS = "business"
    STAFF = "staff"

def require_roles(roles: list[Role]):
    """
    Role-based access control decorator.
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            request = kwargs.get("request")
            user_role = request.state.user.get("role")
            
            if user_role not in roles:
                raise HTTPException(
                    status_code=403,
                    detail="Insufficient permissions"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
```

### Permission System

```python
from typing import List
from pydantic import BaseModel

class Permission(BaseModel):
    """
    Permission model.
    """
    name: str
    description: str
    roles: List[Role]

class PermissionService:
    """
    Permission management service.
    """
    def __init__(self):
        self.permissions = {
            "manage_customers": Permission(
                name="manage_customers",
                description="Manage customer data",
                roles=[Role.ADMIN, Role.BUSINESS]
            ),
            "view_analytics": Permission(
                name="view_analytics",
                description="View business analytics",
                roles=[Role.ADMIN, Role.BUSINESS, Role.STAFF]
            )
        }
    
    def check_permission(self, user_role: Role, permission: str) -> bool:
        """
        Check if role has permission.
        """
        if permission not in self.permissions:
            return False
        
        return user_role in self.permissions[permission].roles
```

## Data Protection

### Encryption Service

```python
from cryptography.fernet import Fernet
from app.core.config import settings

class EncryptionService:
    """
    Data encryption service.
    """
    def __init__(self):
        self.key = settings.ENCRYPTION_KEY
        self.cipher_suite = Fernet(self.key)
    
    def encrypt_data(self, data: str) -> str:
        """
        Encrypt sensitive data.
        """
        return self.cipher_suite.encrypt(data.encode()).decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """
        Decrypt encrypted data.
        """
        return self.cipher_suite.decrypt(
            encrypted_data.encode()
        ).decode()
```

### Data Masking

```python
class DataMasking:
    """
    Data masking utilities.
    """
    @staticmethod
    def mask_credit_card(number: str) -> str:
        """
        Mask credit card number.
        """
        return f"****-****-****-{number[-4:]}"
    
    @staticmethod
    def mask_email(email: str) -> str:
        """
        Mask email address.
        """
        username, domain = email.split("@")
        masked_username = f"{username[0]}{'*' * (len(username)-2)}{username[-1]}"
        return f"{masked_username}@{domain}"
```

## API Security

### Rate Limiting

```python
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.config import settings

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    API rate limiting middleware.
    """
    def __init__(self, app):
        super().__init__(app)
        self.rate_limit = settings.RATE_LIMIT
        self.window_size = settings.RATE_LIMIT_WINDOW
    
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        
        # Check rate limit
        current_requests = await self.get_request_count(client_ip)
        if current_requests >= self.rate_limit:
            raise HTTPException(
                status_code=429,
                detail="Too many requests"
            )
        
        # Increment request count
        await self.increment_request_count(client_ip)
        
        return await call_next(request)
```

### Input Validation

```python
from pydantic import BaseModel, EmailStr, constr

class CustomerInput(BaseModel):
    """
    Validated customer input.
    """
    name: constr(min_length=2, max_length=100)
    email: EmailStr
    phone: constr(regex=r"^\+?1?\d{9,15}$")
    
    class Config:
        """
        Additional validation rules.
        """
        @validator("name")
        def validate_name(cls, v):
            if not v.strip():
                raise ValueError("Name cannot be empty")
            return v.strip()
```

## Infrastructure Security

### Network Security

```yaml
# network-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: api-network-policy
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
          app: frontend
    ports:
    - protocol: TCP
      port: 8000
  egress:
  - to:
    - podSelector:
        matchLabels:
          app: database
    ports:
    - protocol: TCP
      port: 5432
```

### SSL Configuration

```nginx
# nginx.conf
server {
    listen 443 ssl http2;
    server_name api.aiceo.com;

    ssl_certificate /etc/nginx/ssl/aiceo.crt;
    ssl_certificate_key /etc/nginx/ssl/aiceo.key;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    add_header Strict-Transport-Security "max-age=31536000";
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
}
```

## Monitoring and Auditing

### Audit Logging

```python
from datetime import datetime
from typing import Any
from app.models.audit import AuditLog

class AuditLogger:
    """
    Security audit logging.
    """
    async def log_event(
        self,
        event_type: str,
        user_id: int,
        resource: str,
        action: str,
        details: dict
    ):
        """
        Log security event.
        """
        audit_log = AuditLog(
            event_type=event_type,
            user_id=user_id,
            resource=resource,
            action=action,
            details=details,
            timestamp=datetime.utcnow(),
            ip_address=request.client.host
        )
        
        await audit_log.save()
```

### Security Monitoring

```python
from app.services.monitoring import MonitoringService

class SecurityMonitoring:
    """
    Security monitoring service.
    """
    def __init__(self):
        self.monitoring = MonitoringService()
    
    async def monitor_failed_logins(self):
        """
        Monitor failed login attempts.
        """
        threshold = settings.FAILED_LOGIN_THRESHOLD
        window = settings.MONITORING_WINDOW
        
        failed_attempts = await self.get_failed_logins(window)
        if failed_attempts > threshold:
            await self.alert_security_team(
                "High number of failed login attempts detected"
            )
    
    async def monitor_suspicious_activity(self):
        """
        Monitor for suspicious activities.
        """
        patterns = [
            "multiple_password_resets",
            "unusual_access_patterns",
            "high_rate_api_calls"
        ]
        
        for pattern in patterns:
            if await self.detect_pattern(pattern):
                await self.alert_security_team(
                    f"Suspicious activity detected: {pattern}"
                )
```

## Compliance

### Data Privacy

```python
from app.models.consent import UserConsent
from app.services.notification import NotificationService

class PrivacyService:
    """
    Data privacy management.
    """
    def __init__(self):
        self.notification = NotificationService()
    
    async def record_consent(
        self,
        user_id: int,
        purpose: str,
        consented: bool
    ):
        """
        Record user consent.
        """
        consent = UserConsent(
            user_id=user_id,
            purpose=purpose,
            consented=consented,
            timestamp=datetime.utcnow()
        )
        await consent.save()
    
    async def handle_data_request(self, user_id: int, request_type: str):
        """
        Handle data privacy requests.
        """
        if request_type == "export":
            data = await self.export_user_data(user_id)
            await self.notification.send_data_export(user_id, data)
        elif request_type == "delete":
            await self.delete_user_data(user_id)
            await self.notification.confirm_deletion(user_id)
```

### Compliance Monitoring

```python
class ComplianceMonitoring:
    """
    Compliance monitoring service.
    """
    async def check_compliance(self):
        """
        Check compliance requirements.
        """
        checks = [
            self.check_data_retention(),
            self.check_encryption_status(),
            self.check_access_logs(),
            self.check_consent_records()
        ]
        
        results = await asyncio.gather(*checks)
        return {
            "compliant": all(results),
            "details": results
        }
```

## Security Best Practices

### 1. Password Security

```python
from passlib.context import CryptContext

class PasswordPolicy:
    """
    Password security policies.
    """
    def __init__(self):
        self.pwd_context = CryptContext(
            schemes=["bcrypt"],
            deprecated="auto",
            bcrypt__rounds=12
        )
    
    def validate_password(self, password: str) -> bool:
        """
        Validate password strength.
        """
        if len(password) < 12:
            return False
        
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(not c.isalnum() for c in password)
        
        return all([has_upper, has_lower, has_digit, has_special])
```

### 2. Session Management

```python
from app.models.session import Session

class SessionManager:
    """
    Secure session management.
    """
    async def create_session(self, user_id: int) -> Session:
        """
        Create new session.
        """
        session = Session(
            user_id=user_id,
            token=self.generate_session_token(),
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )
        await session.save()
        return session
    
    async def validate_session(self, session_id: str) -> bool:
        """
        Validate session.
        """
        session = await Session.get(session_id)
        if not session or session.is_expired():
            return False
        
        if self.detect_suspicious_activity(session):
            await self.invalidate_session(session_id)
            return False
        
        return True
```

### 3. Error Handling

```python
class SecureErrorHandler:
    """
    Secure error handling.
    """
    def handle_error(self, error: Exception) -> dict:
        """
        Handle errors securely.
        """
        # Log full error details securely
        await self.log_error(error)
        
        # Return safe error message to client
        if isinstance(error, AuthenticationError):
            return {
                "error": "Authentication failed",
                "code": "AUTH_001"
            }
        elif isinstance(error, ValidationError):
            return {
                "error": "Invalid input",
                "code": "VAL_001"
            }
        else:
            return {
                "error": "An error occurred",
                "code": "SYS_001"
            }
```

### 4. Security Headers

```python
from fastapi import FastAPI
from starlette.middleware.base import BaseHTTPMiddleware

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Security headers middleware.
    """
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            "style-src 'self' 'unsafe-inline';"
        )
        
        return response
``` 