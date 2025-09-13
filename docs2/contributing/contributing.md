# Contributing Guide

This guide explains how to contribute to the AI CEO platform.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Process](#development-process)
4. [Pull Request Process](#pull-request-process)
5. [Coding Standards](#coding-standards)
6. [Testing Guidelines](#testing-guidelines)
7. [Documentation](#documentation)
8. [Community](#community)

## Code of Conduct

### Our Pledge

We are committed to making participation in our project a harassment-free experience for everyone, regardless of:
- Age
- Body size
- Disability
- Ethnicity
- Gender identity and expression
- Level of experience
- Nationality
- Personal appearance
- Race
- Religion
- Sexual identity and orientation

### Our Standards

Examples of behavior that contributes to creating a positive environment include:
- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

### Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be reported by contacting the project team. All complaints will be reviewed and investigated promptly and fairly.

## Getting Started

### Development Environment Setup

1. **Fork and Clone**
   ```bash
   # Fork the repository on GitHub
   # Clone your fork
   git clone https://github.com/yourusername/aiceo.git
   cd aiceo
   ```

2. **Install Dependencies**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   .\venv\Scripts\activate   # Windows
   
   # Install dependencies
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. **Configure Environment**
   ```bash
   # Copy example environment file
   cp .env.example .env
   
   # Edit .env with your settings
   # Required variables:
   # - DATABASE_URL
   # - REDIS_URL
   # - SECRET_KEY
   # - OPENAI_API_KEY
   ```

4. **Setup Pre-commit Hooks**
   ```bash
   # Install pre-commit hooks
   pre-commit install
   ```

### Project Structure

```
aiceo/
├── app/
│   ├── api/            # API endpoints
│   ├── core/           # Core functionality
│   ├── crud/           # Database operations
│   ├── db/             # Database models
│   ├── schemas/        # Pydantic models
│   ├── services/       # Business logic
│   ├── tests/          # Test suite
│   └── utils/          # Utility functions
├── docs/              # Documentation
├── scripts/           # Utility scripts
└── alembic/           # Database migrations
```

## Development Process

### Feature Development

1. **Create Issue**
   - Check existing issues
   - Create new issue describing feature
   - Get feedback from maintainers

2. **Create Branch**
   ```bash
   # Create feature branch
   git checkout -b feature/your-feature
   ```

3. **Development**
   - Write code
   - Add tests
   - Update documentation
   - Follow coding standards

4. **Local Testing**
   ```bash
   # Run tests
   pytest
   
   # Check code style
   black app/
   isort app/
   flake8 app/
   mypy app/
   ```

### Bug Fixes

1. **Issue Creation**
   - Check if bug is already reported
   - Create detailed bug report
   - Include reproduction steps

2. **Fix Development**
   ```bash
   # Create bug fix branch
   git checkout -b fix/bug-description
   ```

3. **Testing**
   - Add regression test
   - Verify fix
   - Update documentation

## Pull Request Process

### 1. Preparation

```bash
# Update branch with main
git fetch origin
git rebase origin/main

# Run all checks
pytest
black app/
isort app/
flake8 app/
mypy app/
```

### 2. Pull Request Creation

- Use PR template
- Link related issues
- Describe changes
- Add screenshots if applicable

### 3. Review Process

- Address review comments
- Update tests if needed
- Maintain clean commit history

### 4. Merge Requirements

- All tests pass
- Code review approved
- Documentation updated
- Changelog updated

## Coding Standards

### Python Style Guide

```python
from typing import Optional, List
from pydantic import BaseModel

class CustomerCreate(BaseModel):
    """
    Schema for customer creation.
    
    Attributes:
        name: Customer's full name
        email: Customer's email address
        phone: Customer's phone number
    """
    name: str
    email: str
    phone: str
    
    class Config:
        schema_extra = {
            "example": {
                "name": "John Doe",
                "email": "john@example.com",
                "phone": "+1234567890"
            }
        }

def process_customer(
    customer: CustomerCreate,
    *,
    update: bool = False
) -> dict:
    """
    Process customer data.
    
    Args:
        customer: Customer data
        update: Whether to update existing customer
        
    Returns:
        Processed customer data
        
    Raises:
        ValueError: If customer data is invalid
    """
    if not customer.email:
        raise ValueError("Email is required")
    
    return customer.dict()
```

### Code Organization

1. **Imports**
   ```python
   # Standard library
   import json
   from datetime import datetime
   
   # Third party
   import requests
   from fastapi import FastAPI
   
   # Local
   from app.core import config
   from app.services import auth
   ```

2. **Class Organization**
   ```python
   class CustomerService:
       """
       Customer management service.
       """
       def __init__(self):
           self.db = Database()
       
       @classmethod
       def from_config(cls, config: dict):
           """Class method."""
           pass
       
       @property
       def active_customers(self):
           """Property method."""
           pass
       
       def create_customer(self):
           """Instance method."""
           pass
   ```

3. **Function Organization**
   ```python
   def main_function(arg1: str, *, kwonly_arg: int) -> bool:
       """
       Main function description.
       
       Args:
           arg1: First argument
           kwonly_arg: Keyword only argument
           
       Returns:
           Operation result
       """
       # Function body
       pass
   ```

## Testing Guidelines

### Unit Tests

```python
import pytest
from app.services.customer import CustomerService

def test_customer_creation():
    """Test customer creation."""
    service = CustomerService()
    customer_data = {
        "name": "Test User",
        "email": "test@example.com"
    }
    
    result = service.create_customer(customer_data)
    assert result["name"] == "Test User"
    assert result["email"] == "test@example.com"

@pytest.mark.asyncio
async def test_async_operation():
    """Test async operation."""
    result = await async_function()
    assert result is True

@pytest.mark.parametrize("input,expected", [
    ("test@example.com", True),
    ("invalid-email", False)
])
def test_email_validation(input, expected):
    """Test email validation."""
    assert validate_email(input) is expected
```

### Integration Tests

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_api_endpoint():
    """Test API endpoint."""
    response = client.post(
        "/api/v1/customers",
        json={
            "name": "Test User",
            "email": "test@example.com"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test User"
```

### Performance Tests

```python
import time
import pytest

@pytest.mark.performance
def test_operation_performance():
    """Test operation performance."""
    start_time = time.time()
    
    # Perform operation
    result = perform_operation()
    
    duration = time.time() - start_time
    assert duration < 1.0  # Should complete within 1 second
```

## Documentation

### Code Documentation

```python
def complex_function(
    arg1: str,
    arg2: int,
    *,
    optional: bool = False
) -> dict:
    """
    Perform complex operation.
    
    This function takes multiple arguments and performs
    a complex operation based on the inputs.
    
    Args:
        arg1: First argument description
        arg2: Second argument description
        optional: Optional flag
        
    Returns:
        Dictionary containing operation results
        
    Raises:
        ValueError: If arguments are invalid
        RuntimeError: If operation fails
        
    Example:
        >>> result = complex_function("test", 42)
        >>> print(result)
        {"status": "success"}
    """
    pass
```

### API Documentation

```python
from fastapi import APIRouter, Path, Query

router = APIRouter()

@router.get("/items/{item_id}")
async def get_item(
    item_id: int = Path(..., description="Item ID"),
    q: str = Query(None, max_length=50)
):
    """
    Get item by ID.
    
    This endpoint retrieves an item by its ID and
    optionally filters by a query string.
    
    Args:
        item_id: The ID of the item
        q: Optional query string
        
    Returns:
        Item details
        
    Raises:
        404: Item not found
    """
    pass
```

## Community

### Communication Channels

- GitHub Issues
- Discord Server
- Community Forums
- Mailing List

### Contributing Resources

- Documentation
- Bug Reports
- Feature Requests
- Code Reviews
- Testing
- Translation

### Recognition

Contributors are recognized through:
- CONTRIBUTORS.md file
- Release notes
- Community spotlights
- Special badges

### Support

- Technical support via issues
- Community support in forums
- Premium support for sponsors
- Regular office hours 