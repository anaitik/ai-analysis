# Error Handling Guidelines

## Overview

This document outlines the error handling standards and best practices for the AI CEO project. Proper error handling is crucial for maintaining system stability, security, and user experience.

## Error Categories

### 1. Validation Errors
```python
class ValidationError(Exception):
    def __init__(self, message, field=None):
        self.message = message
        self.field = field
        super().__init__(self.message)

# Usage
def validate_phone(phone):
    if not re.match(r'^\+?1?\d{9,15}$', phone):
        raise ValidationError("Invalid phone number", field="phone")
```

### 2. Business Logic Errors
```python
class BusinessError(Exception):
    def __init__(self, code, message, details=None):
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

# Usage
def process_order(order):
    if not check_inventory(order.items):
        raise BusinessError(
            code="INSUFFICIENT_INVENTORY",
            message="Not enough items in stock",
            details={"items": get_out_of_stock_items(order.items)}
        )
```

### 3. System Errors
```python
class SystemError(Exception):
    def __init__(self, message, original_error=None):
        self.message = message
        self.original_error = original_error
        super().__init__(self.message)

# Usage
def connect_to_payment_gateway():
    try:
        # Connection logic
        pass
    except Exception as e:
        raise SystemError("Payment gateway connection failed", original_error=e)
```

## Error Handling Patterns

### 1. Global Exception Handler
```python
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    if isinstance(exc, ValidationError):
        return JSONResponse(
            status_code=400,
            content={
                "status": "error",
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": exc.message,
                    "field": exc.field
                }
            }
        )
    
    if isinstance(exc, BusinessError):
        return JSONResponse(
            status_code=422,
            content={
                "status": "error",
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details
                }
            }
        )
    
    # Log unexpected errors
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred"
            }
        }
    )
```

### 2. Function Level Error Handling
```python
def process_customer_order(order_data):
    try:
        # Validate order
        validate_order(order_data)
        
        # Check inventory
        check_inventory(order_data['items'])
        
        # Process payment
        process_payment(order_data['payment'])
        
        # Create order
        create_order(order_data)
        
    except ValidationError as e:
        logger.warning(f"Order validation failed: {e.message}")
        raise
        
    except BusinessError as e:
        logger.error(f"Business error in order processing: {e.code}")
        raise
        
    except Exception as e:
        logger.critical("Unexpected error in order processing", exc_info=True)
        raise SystemError("Order processing failed", original_error=e)
```

### 3. Database Error Handling
```python
class DatabaseError(SystemError):
    def __init__(self, operation, original_error=None):
        super().__init__(
            message=f"Database {operation} failed",
            original_error=original_error
        )
        self.operation = operation

async def safe_db_operation(operation_name, coroutine):
    try:
        return await coroutine
    except Exception as e:
        raise DatabaseError(operation_name, original_error=e)

# Usage
async def get_customer(customer_id):
    return await safe_db_operation(
        "read",
        database.customers.find_one({"_id": customer_id})
    )
```

## Error Logging

### 1. Log Levels
```python
# logging_config.py
LOGGING = {
    'version': 1,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'detailed'
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'errors.log',
            'maxBytes': 1024 * 1024 * 5,  # 5 MB
            'backupCount': 5
        }
    },
    'formatters': {
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        }
    },
    'loggers': {
        'app': {
            'handlers': ['console', 'file'],
            'level': 'INFO'
        }
    }
}
```

### 2. Structured Logging
```python
def log_error(logger, error, context=None):
    error_data = {
        'error_type': error.__class__.__name__,
        'message': str(error),
        'timestamp': datetime.utcnow().isoformat(),
        'context': context or {}
    }
    
    if hasattr(error, 'code'):
        error_data['error_code'] = error.code
        
    if hasattr(error, 'details'):
        error_data['details'] = error.details
        
    logger.error('Error occurred', extra={'error_data': error_data})
```

## Error Monitoring

### 1. Error Metrics
```python
class ErrorMetrics:
    def __init__(self):
        self.error_counter = Counter('app_errors_total', 'Total errors', ['type'])
        self.error_duration = Histogram('error_handling_seconds', 'Error handling time')
    
    def track_error(self, error):
        error_type = error.__class__.__name__
        self.error_counter.labels(type=error_type).inc()
        
        with self.error_duration.time():
            handle_error(error)
```

### 2. Error Alerts
```python
class ErrorAlert:
    def __init__(self, threshold=10):
        self.threshold = threshold
        self.error_count = defaultdict(int)
        
    def check_and_alert(self, error):
        error_type = error.__class__.__name__
        self.error_count[error_type] += 1
        
        if self.error_count[error_type] >= self.threshold:
            send_alert(f"High error rate for {error_type}")
            self.error_count[error_type] = 0
```

## Error Recovery

### 1. Retry Mechanism
```python
def retry_with_backoff(retries=3, backoff_in_seconds=1):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt == retries - 1:
                        raise
                    wait_time = (backoff_in_seconds * 2 ** attempt)
                    logger.warning(f"Retry {attempt + 1}/{retries} in {wait_time}s")
                    await asyncio.sleep(wait_time)
            raise last_exception
        return wrapper
    return decorator

# Usage
@retry_with_backoff(retries=3)
async def process_payment(payment_data):
    # Payment processing logic
    pass
```

### 2. Circuit Breaker
```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, reset_timeout=60):
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.failures = 0
        self.last_failure_time = None
        self.state = "closed"
    
    async def call(self, func, *args, **kwargs):
        if self.state == "open":
            if time.time() - self.last_failure_time > self.reset_timeout:
                self.state = "half-open"
            else:
                raise SystemError("Circuit breaker is open")
        
        try:
            result = await func(*args, **kwargs)
            if self.state == "half-open":
                self.state = "closed"
                self.failures = 0
            return result
        except Exception as e:
            self.failures += 1
            self.last_failure_time = time.time()
            if self.failures >= self.failure_threshold:
                self.state = "open"
            raise e
```

## Error Prevention

### 1. Input Validation
```python
class InputValidator:
    @staticmethod
    def validate_phone(phone):
        if not re.match(r'^\+?1?\d{9,15}$', phone):
            raise ValidationError("Invalid phone number")
    
    @staticmethod
    def validate_email(email):
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            raise ValidationError("Invalid email address")
    
    @staticmethod
    def validate_amount(amount):
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValidationError("Invalid amount")

# Usage
def create_customer(data):
    InputValidator.validate_phone(data['phone'])
    InputValidator.validate_email(data['email'])
    # Process customer creation
```

### 2. Type Checking
```python
from typing import TypeVar, Generic, Optional

T = TypeVar('T')

class Result(Generic[T]):
    def __init__(self, value: Optional[T] = None, error: Optional[Exception] = None):
        self.value = value
        self.error = error
    
    @property
    def is_success(self) -> bool:
        return self.error is None
    
    @classmethod
    def success(cls, value: T) -> 'Result[T]':
        return cls(value=value)
    
    @classmethod
    def failure(cls, error: Exception) -> 'Result[T]':
        return cls(error=error)

# Usage
def divide(a: float, b: float) -> Result[float]:
    try:
        if b == 0:
            return Result.failure(ValueError("Division by zero"))
        return Result.success(a / b)
    except Exception as e:
        return Result.failure(e)
```

## Testing Error Handling

### 1. Unit Tests
```python
class TestErrorHandling(unittest.TestCase):
    def test_validation_error(self):
        with self.assertRaises(ValidationError) as context:
            validate_phone("invalid")
        self.assertEqual(context.exception.field, "phone")
    
    def test_business_error(self):
        with self.assertRaises(BusinessError) as context:
            process_order(create_test_order(items=[]))
        self.assertEqual(context.exception.code, "INVALID_ORDER")
    
    @patch('services.payment.gateway')
    def test_system_error(self, mock_gateway):
        mock_gateway.process.side_effect = Exception("Connection failed")
        with self.assertRaises(SystemError):
            process_payment(create_test_payment())
```

### 2. Integration Tests
```python
@pytest.mark.asyncio
async def test_error_handling_integration():
    async with TestClient(app) as client:
        response = await client.post(
            "/api/orders",
            json={"items": []}
        )
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"
``` 