# Development Guide

This guide provides comprehensive information for developers working on the AI CEO platform.

## Table of Contents

1. [Development Setup](#development-setup)
2. [Project Structure](#project-structure)
3. [Coding Standards](#coding-standards)
4. [Testing](#testing)
5. [API Development](#api-development)
6. [Database Management](#database-management)
7. [AI Integration](#ai-integration)
8. [Contributing](#contributing)

## Development Setup

### Prerequisites

```bash
# Required software
python >= 3.9
postgresql >= 14
redis >= 6.2
docker >= 20.10
docker-compose >= 1.29

# Python virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows
```

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/aiceo.git
cd aiceo

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Set up pre-commit hooks
pre-commit install

# Configure environment
cp .env.example .env
# Edit .env with your configuration
```

### Local Development

```bash
# Start development services
docker-compose -f docker-compose.dev.yml up -d

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload

# Start Celery worker
celery -A app.worker worker --loglevel=info
```

## Project Structure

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
│   ├── utils/          # Utility functions
│   ├── worker.py       # Celery tasks
│   └── main.py         # Application entry
├── docs/              # Documentation
├── scripts/           # Utility scripts
├── alembic/           # Database migrations
├── requirements.txt   # Production dependencies
└── requirements-dev.txt # Development dependencies
```

## Coding Standards

### Python Style Guide

```python
# Example of code style
from typing import Optional, List
from pydantic import BaseModel

class CustomerCreate(BaseModel):
    """
    Schema for customer creation.
    
    Attributes:
        name: Customer's full name
        email: Customer's email address
        phone: Customer's phone number
        preferences: Optional customer preferences
    """
    name: str
    email: str
    phone: str
    preferences: Optional[dict] = None

    class Config:
        schema_extra = {
            "example": {
                "name": "John Doe",
                "email": "john@example.com",
                "phone": "+1234567890"
            }
        }
```

### Code Formatting

```bash
# Format code
black app/
isort app/

# Lint code
flake8 app/
mypy app/
```

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes and commit
git add .
git commit -m "feat: add new feature"

# Push changes
git push origin feature/new-feature

# Create pull request
# Follow PR template guidelines
```

## Testing

### Unit Tests

```python
# app/tests/test_services/test_customer.py
import pytest
from app.services.customer import CustomerService
from app.schemas.customer import CustomerCreate

@pytest.mark.asyncio
async def test_create_customer():
    customer_data = CustomerCreate(
        name="Test User",
        email="test@example.com",
        phone="+1234567890"
    )
    
    customer = await CustomerService.create_customer(customer_data)
    assert customer.name == "Test User"
    assert customer.email == "test@example.com"
```

### Integration Tests

```python
# app/tests/test_api/test_customer.py
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_customer_api():
    response = client.post(
        "/api/v1/customers/",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "phone": "+1234567890"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test User"
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest app/tests/test_services/test_customer.py

# Generate coverage report
coverage html
```

## API Development

### FastAPI Route Example

```python
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.customer import CustomerCreate, Customer
from app.services.customer import CustomerService

router = APIRouter()

@router.post("/", response_model=Customer)
async def create_customer(
    customer: CustomerCreate,
    service: CustomerService = Depends()
):
    """
    Create a new customer.
    
    Args:
        customer: Customer creation data
        service: Customer service instance
        
    Returns:
        Created customer
        
    Raises:
        HTTPException: If customer creation fails
    """
    try:
        return await service.create_customer(customer)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

### Middleware Example

```python
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Log request
        logger.info(f"Request: {request.method} {request.url}")
        
        # Process request
        response = await call_next(request)
        
        # Log response
        logger.info(f"Response: {response.status_code}")
        return response
```

## Database Management

### SQLAlchemy Model

```python
from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base_class import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    phone = Column(String, nullable=False)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    
    # Relationships
    business = relationship("Business", back_populates="customers")
    orders = relationship("Order", back_populates="customer")
```

### Migration Example

```python
"""add customer preferences

Revision ID: abc123def456
Revises: 98765432ghi
Create Date: 2024-02-21 10:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.add_column('customers', 
        sa.Column('preferences', sa.JSON(), nullable=True)
    )

def downgrade():
    op.drop_column('customers', 'preferences')
```

## AI Integration

### OpenAI Service

```python
from app.core.config import settings
from openai import AsyncOpenAI

class AIService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def generate_response(self, prompt: str) -> str:
        """
        Generate AI response using GPT-4.
        
        Args:
            prompt: Input prompt
            
        Returns:
            Generated response
        """
        response = await self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an AI CEO assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=150
        )
        return response.choices[0].message.content
```

### Celery Task

```python
from app.worker import celery_app
from app.services.ai import AIService

@celery_app.task
async def analyze_customer_data(customer_id: int):
    """
    Analyze customer data using AI.
    
    Args:
        customer_id: ID of customer to analyze
    """
    ai_service = AIService()
    customer_data = await get_customer_data(customer_id)
    
    analysis = await ai_service.generate_response(
        f"Analyze customer behavior: {customer_data}"
    )
    
    await store_analysis_results(customer_id, analysis)
```

## Contributing

### Pull Request Process

1. **Fork the Repository**
   ```bash
   # Fork on GitHub
   git clone https://github.com/yourusername/aiceo.git
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature
   ```

3. **Make Changes**
   - Write code
   - Add tests
   - Update documentation

4. **Commit Changes**
   ```bash
   git commit -m "feat: add new feature"
   ```

5. **Push Changes**
   ```bash
   git push origin feature/your-feature
   ```

6. **Create Pull Request**
   - Use PR template
   - Link related issues
   - Add description

### Code Review Guidelines

1. **Code Quality**
   - Follows style guide
   - Properly documented
   - Includes tests

2. **Testing**
   - All tests pass
   - Coverage maintained
   - Edge cases covered

3. **Documentation**
   - API docs updated
   - README updated if needed
   - Comments clear and helpful

### Development Best Practices

1. **Code Organization**
   - Keep functions small
   - Use meaningful names
   - Follow SOLID principles

2. **Error Handling**
   - Use custom exceptions
   - Proper error messages
   - Graceful degradation

3. **Performance**
   - Optimize database queries
   - Use caching where appropriate
   - Monitor resource usage

4. **Security**
   - Input validation
   - Proper authentication
   - Secure data handling 