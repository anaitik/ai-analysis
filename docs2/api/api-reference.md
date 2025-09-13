# API Reference

This document provides detailed information about the AI CEO platform's API endpoints.

## Table of Contents

1. [Authentication](#authentication)
2. [Business Management](#business-management)
3. [Customer Management](#customer-management)
4. [Order Management](#order-management)
5. [AI Features](#ai-features)
6. [Analytics](#analytics)
7. [Webhooks](#webhooks)

## Authentication

### Login

```http
POST /api/v1/auth/login
Content-Type: application/json

{
    "email": "business@example.com",
    "password": "secure_password"
}
```

**Response**
```json
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "token_type": "bearer",
    "expires_in": 3600
}
```

### Refresh Token

```http
POST /api/v1/auth/refresh
Authorization: Bearer <refresh_token>
```

**Response**
```json
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "token_type": "bearer",
    "expires_in": 3600
}
```

## Business Management

### Create Business Account

```http
POST /api/v1/businesses
Content-Type: application/json

{
    "name": "My Business",
    "email": "business@example.com",
    "phone_number": "+1234567890",
    "password": "secure_password",
    "business_type": "retail"
}
```

**Response**
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "My Business",
    "email": "business@example.com",
    "phone_number": "+1234567890",
    "business_type": "retail",
    "created_at": "2024-02-21T10:00:00Z"
}
```

### Update Business Profile

```http
PUT /api/v1/businesses/{business_id}
Authorization: Bearer <token>
Content-Type: application/json

{
    "name": "Updated Business Name",
    "phone_number": "+1234567890",
    "settings": {
        "timezone": "UTC",
        "notification_preferences": {
            "email": true,
            "sms": false
        }
    }
}
```

**Response**
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Updated Business Name",
    "phone_number": "+1234567890",
    "settings": {
        "timezone": "UTC",
        "notification_preferences": {
            "email": true,
            "sms": false
        }
    },
    "updated_at": "2024-02-21T11:00:00Z"
}
```

## Customer Management

### Create Customer

```http
POST /api/v1/customers
Authorization: Bearer <token>
Content-Type: application/json

{
    "name": "John Doe",
    "email": "john@example.com",
    "phone_number": "+1234567890",
    "preferences": {
        "contact_method": "whatsapp",
        "preferred_language": "en"
    }
}
```

**Response**
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "name": "John Doe",
    "email": "john@example.com",
    "phone_number": "+1234567890",
    "preferences": {
        "contact_method": "whatsapp",
        "preferred_language": "en"
    },
    "created_at": "2024-02-21T10:00:00Z"
}
```

### List Customers

```http
GET /api/v1/customers
Authorization: Bearer <token>
```

**Parameters**
- `page` (optional): Page number (default: 1)
- `limit` (optional): Items per page (default: 10)
- `sort` (optional): Sort field (default: created_at)
- `order` (optional): Sort order (asc/desc, default: desc)

**Response**
```json
{
    "data": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440001",
            "name": "John Doe",
            "email": "john@example.com",
            "phone_number": "+1234567890",
            "created_at": "2024-02-21T10:00:00Z"
        }
    ],
    "meta": {
        "page": 1,
        "limit": 10,
        "total": 1
    }
}
```

### Get Customer Details

```http
GET /api/v1/customers/{customer_id}
Authorization: Bearer <token>
```

**Response**
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "name": "John Doe",
    "email": "john@example.com",
    "phone_number": "+1234567890",
    "preferences": {
        "contact_method": "whatsapp",
        "preferred_language": "en"
    },
    "stats": {
        "total_orders": 5,
        "total_spent": 500.00,
        "last_order_date": "2024-02-20T15:00:00Z"
    },
    "created_at": "2024-02-21T10:00:00Z",
    "updated_at": "2024-02-21T11:00:00Z"
}
```

## Order Management

### Create Order

```http
POST /api/v1/orders
Authorization: Bearer <token>
Content-Type: application/json

{
    "customer_id": "550e8400-e29b-41d4-a716-446655440001",
    "items": [
        {
            "name": "Product 1",
            "quantity": 2,
            "price": 99.99
        }
    ],
    "payment_method": "card",
    "notes": "Delivery instructions"
}
```

**Response**
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440002",
    "customer_id": "550e8400-e29b-41d4-a716-446655440001",
    "items": [
        {
            "name": "Product 1",
            "quantity": 2,
            "price": 99.99,
            "subtotal": 199.98
        }
    ],
    "total_amount": 199.98,
    "status": "pending",
    "payment_status": "pending",
    "created_at": "2024-02-21T10:00:00Z"
}
```

### List Orders

```http
GET /api/v1/orders
Authorization: Bearer <token>
```

**Parameters**
- `page` (optional): Page number
- `limit` (optional): Items per page
- `status` (optional): Filter by status
- `start_date` (optional): Filter by start date
- `end_date` (optional): Filter by end date

**Response**
```json
{
    "data": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440002",
            "customer_id": "550e8400-e29b-41d4-a716-446655440001",
            "total_amount": 199.98,
            "status": "pending",
            "payment_status": "pending",
            "created_at": "2024-02-21T10:00:00Z"
        }
    ],
    "meta": {
        "page": 1,
        "limit": 10,
        "total": 1
    }
}
```

### Update Order Status

```http
PATCH /api/v1/orders/{order_id}
Authorization: Bearer <token>
Content-Type: application/json

{
    "status": "processing"
}
```

**Response**
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440002",
    "status": "processing",
    "updated_at": "2024-02-21T11:00:00Z"
}
```

## AI Features

### Generate Marketing Message

```http
POST /api/v1/ai/marketing
Authorization: Bearer <token>
Content-Type: application/json

{
    "customer_id": "550e8400-e29b-41d4-a716-446655440001",
    "type": "promotion",
    "context": {
        "product_category": "electronics",
        "discount_percentage": 20
    }
}
```

**Response**
```json
{
    "message": "Hi John! 🌟 Don't miss out on our exclusive 20% off electronics sale...",
    "suggested_channels": ["whatsapp", "email"],
    "best_send_time": "2024-02-22T18:00:00Z"
}
```

### Analyze Customer Behavior

```http
POST /api/v1/ai/analyze
Authorization: Bearer <token>
Content-Type: application/json

{
    "customer_id": "550e8400-e29b-41d4-a716-446655440001",
    "analysis_type": "behavior"
}
```

**Response**
```json
{
    "analysis": {
        "purchase_patterns": {
            "frequency": "bi-weekly",
            "preferred_days": ["Saturday", "Sunday"],
            "average_order_value": 150.00
        },
        "preferences": {
            "categories": ["electronics", "accessories"],
            "price_sensitivity": "medium"
        },
        "recommendations": [
            "Send promotions on Fridays",
            "Focus on premium electronics"
        ]
    }
}
```

## Analytics

### Business Metrics

```http
GET /api/v1/analytics/business
Authorization: Bearer <token>
```

**Parameters**
- `start_date` (optional): Start date for analysis
- `end_date` (optional): End date for analysis
- `metrics` (optional): Specific metrics to include

**Response**
```json
{
    "revenue": {
        "total": 5000.00,
        "growth": 15.5,
        "by_period": [
            {
                "date": "2024-02",
                "amount": 2500.00
            }
        ]
    },
    "customers": {
        "total": 100,
        "active": 80,
        "new": 20
    },
    "orders": {
        "total": 150,
        "average_value": 200.00,
        "completion_rate": 95.5
    }
}
```

### Customer Analytics

```http
GET /api/v1/analytics/customers
Authorization: Bearer <token>
```

**Response**
```json
{
    "segments": [
        {
            "name": "high_value",
            "count": 20,
            "average_order_value": 500.00
        }
    ],
    "retention": {
        "rate": 85.5,
        "by_segment": {
            "high_value": 95.0,
            "medium_value": 85.0
        }
    },
    "satisfaction": {
        "overall_score": 4.5,
        "response_rate": 80.0
    }
}
```

## Webhooks

### Register Webhook

```http
POST /api/v1/webhooks
Authorization: Bearer <token>
Content-Type: application/json

{
    "url": "https://example.com/webhook",
    "events": [
        "order.created",
        "order.updated",
        "payment.succeeded"
    ],
    "secret": "webhook_secret"
}
```

**Response**
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440003",
    "url": "https://example.com/webhook",
    "events": [
        "order.created",
        "order.updated",
        "payment.succeeded"
    ],
    "status": "active",
    "created_at": "2024-02-21T10:00:00Z"
}
```

### List Webhooks

```http
GET /api/v1/webhooks
Authorization: Bearer <token>
```

**Response**
```json
{
    "data": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440003",
            "url": "https://example.com/webhook",
            "events": [
                "order.created",
                "order.updated",
                "payment.succeeded"
            ],
            "status": "active",
            "created_at": "2024-02-21T10:00:00Z"
        }
    ]
}
```

### Webhook Payload Example

```json
{
    "id": "evt_123",
    "type": "order.created",
    "created_at": "2024-02-21T10:00:00Z",
    "data": {
        "order_id": "550e8400-e29b-41d4-a716-446655440002",
        "customer_id": "550e8400-e29b-41d4-a716-446655440001",
        "total_amount": 199.98,
        "status": "pending"
    }
}
```

### Error Responses

All API endpoints use standard HTTP status codes and return error responses in the following format:

```json
{
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "Invalid input data",
        "details": [
            {
                "field": "email",
                "message": "Invalid email format"
            }
        ]
    }
}
```

Common status codes:
- `200 OK`: Successful request
- `201 Created`: Resource created
- `400 Bad Request`: Invalid input
- `401 Unauthorized`: Invalid or missing authentication
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

### Rate Limiting

The API implements rate limiting with the following headers:

```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 99
X-RateLimit-Reset: 1614556800
```

When rate limit is exceeded:

```json
{
    "error": {
        "code": "RATE_LIMIT_EXCEEDED",
        "message": "Too many requests",
        "retry_after": 3600
    }
}
``` 