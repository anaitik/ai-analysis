# Coding Standards and Guidelines

## Overview

This document outlines the coding standards and best practices for the AI CEO project. Following these guidelines ensures code consistency, maintainability, and quality across the project.

## Python Code Style

### 1. PEP 8 Compliance
- Follow PEP 8 style guide
- Use 4 spaces for indentation
- Maximum line length of 88 characters (Black formatter)
- Use meaningful variable and function names

```python
# Good
def calculate_total_revenue(orders: List[Order]) -> Decimal:
    return sum(order.amount for order in orders)

# Bad
def calc(o):
    return sum([x.amt for x in o])
```

### 2. Type Hints
```python
from typing import List, Optional, Dict, Any

def process_customer_data(
    customer_id: str,
    orders: List[Dict[str, Any]],
    metadata: Optional[Dict[str, Any]] = None
) -> Customer:
    customer = Customer.objects.get(id=customer_id)
    for order in orders:
        customer.add_order(order)
    if metadata:
        customer.update_metadata(metadata)
    return customer
```

### 3. Docstrings
```python
def validate_payment(payment: Payment) -> bool:
    """
    Validate payment details and process the transaction.

    Args:
        payment (Payment): Payment object containing transaction details

    Returns:
        bool: True if payment is valid and processed successfully

    Raises:
        ValidationError: If payment details are invalid
        PaymentError: If payment processing fails
    """
    if not payment.amount > 0:
        raise ValidationError("Payment amount must be positive")
    return process_payment(payment)
```

## Project Structure

### 1. Directory Layout
```
ai_ceo/
├── api/
│   ├── __init__.py
│   ├── routes/
│   ├── controllers/
│   └── middleware/
├── core/
│   ├── __init__.py
│   ├── models/
│   ├── services/
│   └── utils/
├── tests/
│   ├── __init__.py
│   ├── unit/
│   └── integration/
└── config/
    ├── __init__.py
    ├── settings.py
    └── urls.py
```

### 2. Module Organization
```python
# models/customer.py
from typing import List
from django.db import models
from .base import BaseModel
from .order import Order

class Customer(BaseModel):
    """Customer model for storing business customer information."""
    
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    
    class Meta:
        ordering = ['-created_at']
        
    def __str__(self) -> str:
        return f"{self.name} ({self.email})"
```

## Code Organization

### 1. Class Structure
```python
class PaymentProcessor:
    """Handle payment processing and validation."""
    
    def __init__(self, gateway: PaymentGateway):
        self.gateway = gateway
        self.logger = logging.getLogger(__name__)
    
    def process_payment(self, payment: Payment) -> bool:
        """Process a payment transaction."""
        try:
            return self.gateway.charge(payment)
        except GatewayError as e:
            self.logger.error(f"Payment failed: {str(e)}")
            raise PaymentError(str(e))
```

### 2. Function Organization
```python
def create_order(
    customer_id: str,
    items: List[Dict[str, Any]],
    shipping_address: Dict[str, str]
) -> Order:
    """Create a new order for a customer."""
    # Validation
    validate_customer(customer_id)
    validate_items(items)
    validate_address(shipping_address)
    
    # Processing
    customer = get_customer(customer_id)
    order = Order.create(customer=customer)
    
    # Add items
    for item in items:
        order.add_item(**item)
    
    # Set shipping
    order.set_shipping_address(**shipping_address)
    
    # Save and return
    order.save()
    return order
```

## Naming Conventions

### 1. Variables and Functions
```python
# Variables
user_name = "John"  # Snake case for variables
MAX_RETRIES = 3     # Upper case for constants
_internal_cache = {}  # Leading underscore for private variables

# Functions
def calculate_total():  # Snake case for functions
    pass

def _validate_input():  # Leading underscore for private functions
    pass
```

### 2. Classes
```python
class CustomerOrder:  # Pascal case for classes
    pass

class APIClient:  # Upper case for acronyms
    pass

class _InternalHelper:  # Leading underscore for private classes
    pass
```

## Comments and Documentation

### 1. Code Comments
```python
def process_transaction(transaction: Transaction) -> bool:
    # Validate transaction details
    if not transaction.is_valid():
        return False
    
    # Check for sufficient funds
    if transaction.amount > transaction.account.balance:
        return False
    
    # Process the transaction
    try:
        transaction.process()
    except TransactionError:
        # Log error and rollback if transaction fails
        logger.error("Transaction failed")
        transaction.rollback()
        return False
    
    return True
```

### 2. Module Documentation
```python
"""
Payment Processing Module

This module handles all payment-related operations including:
- Payment validation
- Transaction processing
- Refund handling
- Payment status tracking

Dependencies:
- payment_gateway: External payment gateway integration
- database: Database connection for transaction storage
"""

from typing import Dict, Any
from .gateway import PaymentGateway
from .models import Payment, Transaction
```

## Testing Standards

### 1. Test Organization
```python
class TestCustomerService(TestCase):
    def setUp(self):
        """Set up test data."""
        self.customer = CustomerFactory()
        self.service = CustomerService()
    
    def test_create_customer(self):
        """Test customer creation with valid data."""
        data = {
            "name": "Test Customer",
            "email": "test@example.com"
        }
        customer = self.service.create_customer(data)
        self.assertIsNotNone(customer)
        self.assertEqual(customer.name, data["name"])
    
    def test_invalid_customer_data(self):
        """Test customer creation with invalid data."""
        with self.assertRaises(ValidationError):
            self.service.create_customer({})
```

### 2. Test Naming
```python
def test_should_create_customer_when_valid_data():
    pass

def test_should_raise_error_when_invalid_email():
    pass

def test_should_update_status_after_payment():
    pass
```

## Error Handling

### 1. Custom Exceptions
```python
class BusinessError(Exception):
    """Base class for business logic errors."""
    pass

class ValidationError(BusinessError):
    """Raised when data validation fails."""
    pass

class PaymentError(BusinessError):
    """Raised when payment processing fails."""
    pass
```

### 2. Error Handling Patterns
```python
def process_order(order_data: Dict[str, Any]) -> Order:
    """Process a new order with proper error handling."""
    try:
        # Validate order data
        validate_order_data(order_data)
        
        # Create order
        order = create_order(order_data)
        
        # Process payment
        process_payment(order)
        
        return order
    
    except ValidationError as e:
        logger.warning(f"Order validation failed: {e}")
        raise
    
    except PaymentError as e:
        logger.error(f"Payment failed for order: {e}")
        order.mark_payment_failed()
        raise
    
    except Exception as e:
        logger.critical(f"Unexpected error: {e}")
        raise BusinessError(f"Order processing failed: {e}")
```

## Performance Considerations

### 1. Database Operations
```python
# Good - Single query with select_related
def get_customer_orders(customer_id: str) -> QuerySet:
    return Order.objects.select_related('customer').filter(
        customer_id=customer_id
    )

# Bad - N+1 queries
def get_customer_orders_bad(customer_id: str) -> List[Order]:
    orders = Order.objects.filter(customer_id=customer_id)
    return [order.customer for order in orders]  # Generates N queries
```

### 2. Caching
```python
from django.core.cache import cache

def get_customer_data(customer_id: str) -> Dict[str, Any]:
    """Get customer data with caching."""
    cache_key = f"customer_{customer_id}"
    
    # Try to get from cache
    data = cache.get(cache_key)
    if data:
        return data
    
    # Get from database and cache
    customer = Customer.objects.get(id=customer_id)
    data = CustomerSerializer(customer).data
    cache.set(cache_key, data, timeout=3600)
    
    return data
```

## Security Practices

### 1. Input Validation
```python
def process_user_input(data: Dict[str, Any]) -> None:
    """Process user input with proper validation."""
    # Validate required fields
    if not all(key in data for key in ['name', 'email']):
        raise ValidationError("Missing required fields")
    
    # Validate email format
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', data['email']):
        raise ValidationError("Invalid email format")
    
    # Sanitize input
    data['name'] = bleach.clean(data['name'])
```

### 2. Authentication
```python
from functools import wraps

def require_auth(f):
    """Decorator to require authentication."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_token = request.headers.get('Authorization')
        if not auth_token:
            raise AuthenticationError("No authentication token provided")
        
        try:
            user = verify_token(auth_token)
            return f(user, *args, **kwargs)
        except TokenError:
            raise AuthenticationError("Invalid authentication token")
    
    return decorated
```

## Version Control

### 1. Commit Messages
```
feat: Add customer payment history endpoint
fix: Correct payment calculation error
docs: Update API documentation
test: Add integration tests for payment processing
refactor: Simplify order processing logic
```

### 2. Branch Naming
```
feature/add-payment-history
bugfix/payment-calculation
hotfix/security-vulnerability
release/v1.2.0
```

## Code Review Guidelines

### 1. Review Checklist
- Code follows style guide
- Tests are included and pass
- Documentation is updated
- Error handling is appropriate
- Security considerations are addressed
- Performance impact is considered

### 2. Review Comments
```python
# Good comment
# Consider using select_related here to avoid N+1 queries
orders = Order.objects.filter(customer_id=customer_id)

# Bad comment
# This is wrong
orders = Order.objects.all()
``` 