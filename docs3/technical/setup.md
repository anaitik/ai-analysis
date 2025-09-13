# Development Environment Setup Guide

## Prerequisites

1. **Python Environment**
   ```bash
   # Install Python 3.9+
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **MongoDB**
   ```bash
   # Install MongoDB Community Edition
   # Start MongoDB service
   mongod --dbpath /data/db
   ```

3. **Redis**
   ```bash
   # Install Redis
   # Start Redis server
   redis-server
   ```

## Project Setup

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd ai-ceo
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Variables**
   Create `.env` file:
   ```env
   # Django Settings
   DJANGO_SECRET_KEY=your-secret-key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1

   # MongoDB
   MONGODB_URI=mongodb://localhost:27017/
   DB_NAME=ai_ceo

   # Redis
   REDIS_HOST=localhost
   REDIS_PORT=6379

   # WhatsApp API
   WHATSAPP_API_KEY=your-api-key
   WHATSAPP_PHONE_NUMBER=your-phone-number

   # AI Services
   OPENAI_API_KEY=your-openai-key
   ```

4. **Initialize Database**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

## Development Tools

1. **Install Development Tools**
   ```bash
   pip install black flake8 pytest pytest-django
   ```

2. **Pre-commit Hooks**
   ```bash
   pip install pre-commit
   pre-commit install
   ```

## Running the Application

1. **Start Development Server**
   ```bash
   python manage.py runserver
   ```

2. **Start Celery Workers**
   ```bash
   celery -A ai_ceo worker -l info
   ```

3. **Start Celery Beat**
   ```bash
   celery -A ai_ceo beat -l info
   ```

## Testing

1. **Run Tests**
   ```bash
   pytest
   ```

2. **Run with Coverage**
   ```bash
   pytest --cov=ai_ceo
   ```

## API Documentation

1. **Generate API Docs**
   ```bash
   python manage.py generate_swagger
   ```

2. **View API Docs**
   - Visit: http://localhost:8000/api/docs/

## Docker Setup

1. **Build Images**
   ```bash
   docker-compose build
   ```

2. **Run Services**
   ```bash
   docker-compose up -d
   ```

3. **View Logs**
   ```bash
   docker-compose logs -f
   ```

## Common Issues & Solutions

1. **MongoDB Connection**
   ```bash
   # Check MongoDB status
   mongosh
   # Verify database connection
   python manage.py shell
   >>> from django.db import connections
   >>> connections['default'].get_connection()
   ```

2. **Redis Connection**
   ```bash
   # Test Redis connection
   redis-cli ping
   ```

3. **Celery Workers**
   ```bash
   # Check worker status
   celery -A ai_ceo status
   ```

## Development Guidelines

1. **Code Style**
   - Follow PEP 8
   - Use Black for formatting
   - Maximum line length: 88 characters

2. **Git Workflow**
   - Branch naming: feature/*, bugfix/*, hotfix/*
   - Commit message format: [type]: description
   - Pull request template available in .github/

3. **Testing Requirements**
   - Minimum test coverage: 80%
   - Unit tests required for all new features
   - Integration tests for API endpoints

4. **Documentation**
   - Update API documentation
   - Add docstrings to new functions
   - Update README.md when needed

## Deployment

1. **Production Checklist**
   - Set DEBUG=False
   - Update ALLOWED_HOSTS
   - Configure HTTPS
   - Set up monitoring
   - Configure backup strategy

2. **Environment Variables**
   - Use production API keys
   - Set secure database credentials
   - Configure email settings

3. **Security Measures**
   - Enable CSRF protection
   - Set secure cookie settings
   - Configure rate limiting
   - Enable SSL/TLS

## Support

- GitHub Issues: [Repository Issues]
- Documentation: [Project Wiki]
- Team Channel: [Slack/Discord] 