# Installation Guide

This guide will help you set up the AI CEO platform on your system.

## Prerequisites

- Python 3.11 or higher
- Docker and Docker Compose
- PostgreSQL 15
- Redis 7
- Git

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/aiceo.git
cd aiceo
```

### 2. Set Up Environment Variables

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your configuration:
```env
# App settings
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=11520

# Database
POSTGRES_SERVER=db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-secure-password
POSTGRES_DB=aiceo

# Redis
REDIS_URL=redis://redis:6379/0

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

### 3. Docker Installation

1. Build and start the containers:
```bash
docker-compose up --build
```

2. The services will be available at:
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - PostgreSQL: localhost:5432
   - Redis: localhost:6379

### 4. Local Development Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run database migrations:
```bash
alembic upgrade head
```

4. Start the development server:
```bash
uvicorn app.main:app --reload
```

## Verifying Installation

1. Open http://localhost:8000 in your browser
2. You should see the welcome message:
```json
{
    "message": "Welcome to AI CEO API",
    "version": "1.0.0",
    "docs_url": "/docs"
}
```

3. Open http://localhost:8000/docs to access the Swagger documentation

## Next Steps

- Read the [Configuration Guide](./configuration.md) to customize your installation
- Follow the [Quick Start Guide](./quick-start.md) to create your first business account
- Check the [Development Guide](../development/README.md) for local development setup

## Troubleshooting

If you encounter any issues during installation:

1. Check the [Common Issues](../troubleshooting/common-issues.md) guide
2. Verify all environment variables are set correctly
3. Check Docker logs: `docker-compose logs`
4. Ensure all required ports are available
5. Check the [FAQ](../troubleshooting/faq.md) 