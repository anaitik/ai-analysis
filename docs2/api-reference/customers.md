# Customer API Reference

The Customer API allows you to manage customer data for your business. All endpoints require authentication.

## Endpoints

### List Customers

```http
GET /api/v1/customers
```

Retrieve a list of customers for the current business.

#### Query Parameters

| Parameter | Type    | Description                     |
|-----------|---------|--------------------------------|
| skip      | integer | Number of records to skip       |
| limit     | integer | Maximum number of records       |

#### Response

```json
[
  {
    "id": 1,
    "name": "John Doe",
    "phone_number": "+919876543210",
    "email": "john@example.com",
    "address": "123 Main St",
    "preferences": "Prefers evening delivery",
    "business_id": 1,
    "total_orders": 5,
    "total_spent": 2500.00,
    "created_at": "2024-02-21T10:00:00Z",
    "updated_at": "2024-02-21T15:30:00Z",
    "last_interaction": "2024-02-21T15:30:00Z"
  }
]
```

### Create Customer

```http
POST /api/v1/customers
```

Create a new customer for the current business.

#### Request Body

```json
{
  "name": "John Doe",
  "phone_number": "+919876543210",
  "email": "john@example.com",
  "address": "123 Main St",
  "preferences": "Prefers evening delivery"
}
```

#### Response

```json
{
  "id": 1,
  "name": "John Doe",
  "phone_number": "+919876543210",
  "email": "john@example.com",
  "address": "123 Main St",
  "preferences": "Prefers evening delivery",
  "business_id": 1,
  "total_orders": 0,
  "total_spent": 0.00,
  "created_at": "2024-02-21T10:00:00Z",
  "updated_at": null,
  "last_interaction": null
}
```

### Get Customer

```http
GET /api/v1/customers/{customer_id}
```

Retrieve a specific customer by ID.

#### Path Parameters

| Parameter   | Type    | Description     |
|------------|---------|-----------------|
| customer_id | integer | ID of customer |

#### Response

```json
{
  "id": 1,
  "name": "John Doe",
  "phone_number": "+919876543210",
  "email": "john@example.com",
  "address": "123 Main St",
  "preferences": "Prefers evening delivery",
  "business_id": 1,
  "total_orders": 5,
  "total_spent": 2500.00,
  "created_at": "2024-02-21T10:00:00Z",
  "updated_at": "2024-02-21T15:30:00Z",
  "last_interaction": "2024-02-21T15:30:00Z"
}
```

### Update Customer

```http
PUT /api/v1/customers/{customer_id}
```

Update an existing customer.

#### Path Parameters

| Parameter   | Type    | Description     |
|------------|---------|-----------------|
| customer_id | integer | ID of customer |

#### Request Body

```json
{
  "name": "John Doe",
  "phone_number": "+919876543210",
  "email": "john@example.com",
  "address": "456 New St",
  "preferences": "Updated preferences"
}
```

#### Response

```json
{
  "id": 1,
  "name": "John Doe",
  "phone_number": "+919876543210",
  "email": "john@example.com",
  "address": "456 New St",
  "preferences": "Updated preferences",
  "business_id": 1,
  "total_orders": 5,
  "total_spent": 2500.00,
  "created_at": "2024-02-21T10:00:00Z",
  "updated_at": "2024-02-21T16:00:00Z",
  "last_interaction": "2024-02-21T15:30:00Z"
}
```

### Delete Customer

```http
DELETE /api/v1/customers/{customer_id}
```

Delete a customer.

#### Path Parameters

| Parameter   | Type    | Description     |
|------------|---------|-----------------|
| customer_id | integer | ID of customer |

#### Response

```json
{
  "id": 1,
  "name": "John Doe",
  "phone_number": "+919876543210",
  "email": "john@example.com",
  "address": "456 New St",
  "preferences": "Updated preferences",
  "business_id": 1,
  "total_orders": 5,
  "total_spent": 2500.00,
  "created_at": "2024-02-21T10:00:00Z",
  "updated_at": "2024-02-21T16:00:00Z",
  "last_interaction": "2024-02-21T15:30:00Z"
}
```

## Error Responses

### 401 Unauthorized

```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden

```json
{
  "detail": "Not enough permissions"
}
```

### 404 Not Found

```json
{
  "detail": "Customer not found"
}
```

## Notes

- All timestamps are in UTC
- Phone numbers should be in E.164 format
- Email addresses are optional but must be valid if provided
- Customer preferences is a free-form text field
- Total orders and total spent are automatically updated when orders are created
- Last interaction is updated automatically when orders are created or updated 