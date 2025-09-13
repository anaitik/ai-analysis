# API Design

This document outlines the API design principles and patterns used in the AI CEO platform.

## API Standards

### 1. RESTful Design

- Resource-based URLs
- Standard HTTP methods
- Proper status codes
- Consistent response format

### 2. URL Structure

```
/api/v1/{resource}/{id}/{sub-resource}
```

Examples:
```
GET    /api/v1/customers
POST   /api/v1/customers
GET    /api/v1/customers/{id}
PUT    /api/v1/customers/{id}
DELETE /api/v1/customers/{id}
GET    /api/v1/customers/{id}/orders
```

### 3. HTTP Methods

| Method | Usage                                    |
|--------|------------------------------------------|
| GET    | Retrieve resource(s)                     |
| POST   | Create new resource                      |
| PUT    | Update entire resource                   |
| PATCH  | Partial resource update                  |
| DELETE | Remove resource                          |

## Authentication

### 1. Bearer Token

```http
Authorization: Bearer <jwt_token>
```

### 2. Token Generation

```http
POST /api/v1/auth/login
Content-Type: application/json

{
    "username": "user@example.com",
    "password": "password"
}
```

### 3. Token Refresh

```http
POST /api/v1/auth/refresh
Authorization: Bearer <refresh_token>
```

## Request Format

### 1. Headers

```http
Content-Type: application/json
Authorization: Bearer <token>
Accept: application/json
X-Request-ID: <unique_request_id>
```

### 2. Query Parameters

```
?limit=10&skip=0&sort=created_at&order=desc
```

### 3. Request Body

```json
{
    "field1": "value1",
    "field2": "value2",
    "nested": {
        "field3": "value3"
    }
}
```

## Response Format

### 1. Success Response

```json
{
    "data": {
        "id": 1,
        "field1": "value1"
    },
    "meta": {
        "timestamp": "2024-02-21T10:00:00Z"
    }
}
```

### 2. List Response

```json
{
    "data": [
        {
            "id": 1,
            "field1": "value1"
        }
    ],
    "meta": {
        "total": 100,
        "page": 1,
        "per_page": 10
    }
}
```

### 3. Error Response

```json
{
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "Invalid input",
        "details": [
            {
                "field": "email",
                "message": "Invalid email format"
            }
        ]
    }
}
```

## Status Codes

| Code | Description           | Usage                                  |
|------|-----------------------|----------------------------------------|
| 200  | OK                   | Successful GET, PUT, PATCH             |
| 201  | Created              | Successful POST                        |
| 204  | No Content           | Successful DELETE                      |
| 400  | Bad Request          | Invalid input                          |
| 401  | Unauthorized         | Missing/invalid authentication         |
| 403  | Forbidden            | Insufficient permissions               |
| 404  | Not Found            | Resource not found                     |
| 409  | Conflict             | Resource conflict                      |
| 422  | Unprocessable Entity | Validation error                       |
| 500  | Server Error         | Internal server error                  |

## Versioning

### 1. URL Versioning

```
/api/v1/resource
/api/v2/resource
```

### 2. Header Versioning

```http
Accept: application/json; version=1.0
```

## Rate Limiting

### 1. Headers

```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 99
X-RateLimit-Reset: 1614556800
```

### 2. Response (429 Too Many Requests)

```json
{
    "error": {
        "code": "RATE_LIMIT_EXCEEDED",
        "message": "Too many requests",
        "retry_after": 3600
    }
}
```

## Pagination

### 1. Request

```
GET /api/v1/resources?limit=10&skip=20
```

### 2. Response

```json
{
    "data": [...],
    "meta": {
        "total": 100,
        "limit": 10,
        "skip": 20,
        "next": "/api/v1/resources?limit=10&skip=30",
        "previous": "/api/v1/resources?limit=10&skip=10"
    }
}
```

## Filtering

### 1. Simple Filters

```
GET /api/v1/orders?status=pending&payment_status=paid
```

### 2. Advanced Filters

```
GET /api/v1/orders?created_at[gte]=2024-01-01&total_amount[lte]=1000
```

## Sorting

### 1. Single Field

```
GET /api/v1/customers?sort=created_at
```

### 2. Multiple Fields

```
GET /api/v1/customers?sort=total_spent,-created_at
```

## Field Selection

```
GET /api/v1/customers?fields=id,name,email
```

## Relationships

### 1. Include Related Resources

```
GET /api/v1/customers?include=orders,preferences
```

### 2. Nested Resources

```
GET /api/v1/customers/123/orders
POST /api/v1/customers/123/orders
```

## Webhooks

### 1. Registration

```http
POST /api/v1/webhooks
Content-Type: application/json

{
    "url": "https://example.com/webhook",
    "events": ["order.created", "payment.succeeded"]
}
```

### 2. Payload Format

```json
{
    "id": "evt_123",
    "type": "order.created",
    "created_at": "2024-02-21T10:00:00Z",
    "data": {
        "order_id": 123,
        "status": "pending"
    }
}
```

## API Documentation

### 1. OpenAPI/Swagger

- Available at `/docs`
- Interactive documentation
- Request/response examples
- Schema definitions

### 2. Redoc

- Available at `/redoc`
- Alternative documentation format
- Better for complex APIs

## Security

### 1. Input Validation

- Type checking
- Format validation
- Size limits
- Sanitization

### 2. Output Sanitization

- Remove sensitive data
- Format consistency
- Error handling

### 3. CORS

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
``` 