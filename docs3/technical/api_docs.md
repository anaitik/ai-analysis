# API Documentation

## Overview

The AI CEO API provides a comprehensive set of endpoints for managing business operations, customer interactions, and system integrations. This RESTful API follows OpenAPI 3.0 specifications and uses JWT for authentication.

## Base URL

```
Production: https://api.aiceo.com/v1
Staging: https://api-staging.aiceo.com/v1
Development: http://localhost:8000/v1
```

## Authentication

### JWT Authentication
```http
Authorization: Bearer <token>
```

### API Key Authentication
```http
X-API-Key: <api_key>
```

## Endpoints

### Customer Management

#### Create Customer
```http
POST /customers
Content-Type: application/json

{
  "phone": "string",
  "name": "string",
  "email": "string",
  "business_name": "string",
  "preferences": {
    "language": "string",
    "notification_channels": ["string"],
    "business_hours": {
      "timezone": "string",
      "schedule": [{
        "day": "string",
        "start": "string",
        "end": "string"
      }]
    }
  }
}
```

Response:
```json
{
  "customer_id": "string",
  "created_at": "datetime",
  "status": "active"
}
```

#### Get Customer
```http
GET /customers/{customer_id}
```

Response:
```json
{
  "customer_id": "string",
  "phone": "string",
  "name": "string",
  "email": "string",
  "business_name": "string",
  "preferences": {},
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Communication

#### Send Message
```http
POST /messages
Content-Type: application/json

{
  "customer_id": "string",
  "channel": "whatsapp|sms",
  "content": {
    "type": "text|media",
    "text": "string",
    "media_url": "string"
  },
  "template_id": "string"
}
```

Response:
```json
{
  "message_id": "string",
  "status": "sent|delivered|failed",
  "timestamp": "datetime"
}
```

#### Get Conversation
```http
GET /conversations/{conversation_id}
```

Response:
```json
{
  "conversation_id": "string",
  "customer_id": "string",
  "messages": [{
    "message_id": "string",
    "direction": "inbound|outbound",
    "content": {},
    "timestamp": "datetime"
  }],
  "status": "active|closed",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Orders

#### Create Order
```http
POST /orders
Content-Type: application/json

{
  "customer_id": "string",
  "items": [{
    "name": "string",
    "quantity": "number",
    "price": "number"
  }],
  "payment_method": "string"
}
```

Response:
```json
{
  "order_id": "string",
  "total_amount": "number",
  "status": "created",
  "payment_status": "pending"
}
```

#### Get Order
```http
GET /orders/{order_id}
```

Response:
```json
{
  "order_id": "string",
  "customer_id": "string",
  "items": [],
  "total_amount": "number",
  "status": "string",
  "payment_status": "string",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Payments

#### Create Payment
```http
POST /payments
Content-Type: application/json

{
  "order_id": "string",
  "amount": "number",
  "payment_method": "upi|card|netbanking",
  "payment_details": {}
}
```

Response:
```json
{
  "payment_id": "string",
  "status": "initiated",
  "gateway_url": "string"
}
```

#### Get Payment Status
```http
GET /payments/{payment_id}
```

Response:
```json
{
  "payment_id": "string",
  "order_id": "string",
  "amount": "number",
  "status": "string",
  "transaction_id": "string",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Analytics

#### Get Business Insights
```http
GET /analytics/insights
Query Parameters:
- start_date: datetime
- end_date: datetime
- metrics: string[]
```

Response:
```json
{
  "period": {
    "start": "datetime",
    "end": "datetime"
  },
  "metrics": {
    "revenue": "number",
    "orders": "number",
    "customers": "number",
    "satisfaction": "number"
  },
  "trends": [{
    "date": "datetime",
    "values": {}
  }]
}
```

#### Get Customer Analytics
```http
GET /analytics/customers/{customer_id}
```

Response:
```json
{
  "customer_id": "string",
  "metrics": {
    "lifetime_value": "number",
    "order_count": "number",
    "average_order_value": "number",
    "satisfaction_score": "number"
  },
  "interactions": {
    "last_interaction": "datetime",
    "channel_preference": "string",
    "response_rate": "number"
  }
}
```

## Webhooks

### Message Status Webhook
```http
POST /webhooks/messages
Content-Type: application/json

{
  "message_id": "string",
  "status": "delivered|read|failed",
  "timestamp": "datetime",
  "metadata": {}
}
```

### Payment Webhook
```http
POST /webhooks/payments
Content-Type: application/json

{
  "payment_id": "string",
  "status": "success|failed",
  "transaction_id": "string",
  "timestamp": "datetime",
  "metadata": {}
}
```

## Error Responses

### Standard Error Format
```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": {}
  },
  "request_id": "string",
  "timestamp": "datetime"
}
```

### Common Error Codes
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `429`: Too Many Requests
- `500`: Internal Server Error

## Rate Limiting

- Default: 1000 requests per minute
- Webhook callbacks: 100 requests per minute
- Analytics endpoints: 100 requests per minute

Headers:
```http
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1640995200
```

## Pagination

Query Parameters:
```
page: integer (default: 1)
per_page: integer (default: 20, max: 100)
```

Response Headers:
```http
X-Total-Count: 100
X-Page-Count: 5
Link: <https://api.aiceo.com/v1/resources?page=2>; rel="next"
```

## Versioning

The API is versioned through the URL path. The current version is `v1`. When breaking changes are introduced, a new version will be released, and the old version will be maintained for a deprecation period.

Example:
```
/v1/customers  # Current version
/v2/customers  # Future version
``` 