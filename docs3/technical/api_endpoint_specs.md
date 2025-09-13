# API Endpoint Specifications

## RESTful API Design Principles

### 1. Resource Naming Conventions
- Use nouns for resources
- Use plural forms for collections
- Use hierarchical relationships
- Keep URLs simple and readable

Example:
```
/customers                  # List customers
/customers/{id}            # Single customer
/customers/{id}/orders     # Customer's orders
/orders/{id}/items         # Order items
```

### 2. HTTP Methods Usage

#### GET
- Retrieve resources
- Never modify state
- Cacheable
- Idempotent

```python
@api_view(['GET'])
def get_customer(request, customer_id):
    try:
        customer = Customer.objects.get(id=customer_id)
        serializer = CustomerSerializer(customer)
        return Response(serializer.data)
    except Customer.DoesNotExist:
        raise NotFound("Customer not found")
```

#### POST
- Create new resources
- Non-idempotent
- Request body contains new data

```python
@api_view(['POST'])
def create_order(request):
    serializer = OrderSerializer(data=request.data)
    if serializer.is_valid():
        order = serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)
```

#### PUT
- Update entire resources
- Idempotent
- Requires complete resource representation

```python
@api_view(['PUT'])
def update_customer(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)
    serializer = CustomerSerializer(customer, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)
```

#### PATCH
- Partial resource updates
- Non-idempotent
- Contains only changed fields

```python
@api_view(['PATCH'])
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    serializer = OrderSerializer(order, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)
```

#### DELETE
- Remove resources
- Idempotent
- Returns 204 No Content

```python
@api_view(['DELETE'])
def delete_customer(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)
    customer.delete()
    return Response(status=204)
```

## Detailed Endpoint Specifications

### 1. Customer Management API

#### Create Customer
```python
@api_view(['POST'])
@schema(CustomerCreateSchema)
def create_customer(request):
    """
    Create a new customer.
    
    Request Body:
    {
        "name": string,
        "phone": string,
        "email": string,
        "business_name": string,
        "preferences": {
            "language": string,
            "notification_channels": array
        }
    }
    
    Returns:
    201 - Customer created
    400 - Invalid data
    409 - Customer already exists
    """
    pass
```

#### Get Customer Details
```python
@api_view(['GET'])
@cache_response(timeout=300)
def get_customer_details(request, customer_id):
    """
    Get detailed customer information.
    
    Parameters:
    - customer_id: UUID
    
    Returns:
    200 - Customer details
    404 - Customer not found
    """
    pass
```

### 2. Order Management API

#### Create Order
```python
@api_view(['POST'])
@transaction.atomic
def create_order(request):
    """
    Create a new order.
    
    Request Body:
    {
        "customer_id": UUID,
        "items": [{
            "product_id": UUID,
            "quantity": integer,
            "price": decimal
        }],
        "shipping_address": {
            "line1": string,
            "city": string,
            "postal_code": string
        }
    }
    
    Returns:
    201 - Order created
    400 - Invalid data
    404 - Customer not found
    422 - Insufficient inventory
    """
    pass
```

### 3. Payment API

#### Process Payment
```python
@api_view(['POST'])
@transaction.atomic
def process_payment(request):
    """
    Process payment for an order.
    
    Request Body:
    {
        "order_id": UUID,
        "payment_method": string,
        "amount": decimal,
        "currency": string,
        "payment_details": {
            "upi_id": string,
            "transaction_ref": string
        }
    }
    
    Returns:
    200 - Payment processed
    400 - Invalid data
    404 - Order not found
    422 - Payment failed
    """
    pass
```

## Response Formats

### 1. Success Response
```json
{
    "status": "success",
    "data": {
        // Resource data
    },
    "meta": {
        "timestamp": "ISO-8601 datetime",
        "request_id": "UUID"
    }
}
```

### 2. Error Response
```json
{
    "status": "error",
    "error": {
        "code": "ERROR_CODE",
        "message": "Human readable message",
        "details": {
            // Additional error details
        }
    },
    "meta": {
        "timestamp": "ISO-8601 datetime",
        "request_id": "UUID"
    }
}
```

## API Versioning

### 1. URL Versioning
```python
urlpatterns = [
    path('v1/customers/', include('customers.urls.v1')),
    path('v2/customers/', include('customers.urls.v2')),
]
```

### 2. Header Versioning
```python
class VersionedViewSet(viewsets.ModelViewSet):
    def get_serializer_class(self):
        if self.request.version == 'v2':
            return CustomerSerializerV2
        return CustomerSerializerV1
```

## Rate Limiting

### 1. Default Limits
```python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day',
        'burst': '60/minute'
    }
}
```

### 2. Custom Rate Limits
```python
class CustomThrottle(UserRateThrottle):
    def get_cache_key(self, request, view):
        if request.user.is_premium:
            return None  # No throttling for premium users
        return super().get_cache_key(request, view)
```

## Authentication

### 1. JWT Authentication
```python
@api_view(['POST'])
def login(request):
    """
    Authenticate user and return JWT token.
    
    Request Body:
    {
        "username": string,
        "password": string
    }
    
    Returns:
    200 - {
        "access": "JWT token",
        "refresh": "Refresh token"
    }
    401 - Invalid credentials
    """
    pass
```

### 2. Token Refresh
```python
@api_view(['POST'])
def refresh_token(request):
    """
    Refresh JWT token.
    
    Request Body:
    {
        "refresh": "Refresh token"
    }
    
    Returns:
    200 - {
        "access": "New JWT token"
    }
    401 - Invalid refresh token
    """
    pass
```

## Caching Strategy

### 1. Response Caching
```python
@method_decorator(cache_page(60 * 15))
def list(self, request, *args, **kwargs):
    return super().list(request, *args, **kwargs)
```

### 2. Cache Invalidation
```python
def update_customer(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)
    serializer = CustomerSerializer(customer, data=request.data)
    if serializer.is_valid():
        serializer.save()
        cache.delete(f'customer_{customer_id}')
        return Response(serializer.data)
    return Response(serializer.errors, status=400)
```

## API Documentation

### 1. OpenAPI Specification
```python
schema_view = get_schema_view(
    openapi.Info(
        title="AI CEO API",
        default_version='v1',
        description="API documentation for AI CEO platform",
        terms_of_service="https://www.aiceo.com/terms/",
        contact=openapi.Contact(email="contact@aiceo.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
)
```

### 2. API Documentation Routes
```python
urlpatterns = [
    path('docs/', schema_view.with_ui('swagger', cache_timeout=0)),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0)),
]
``` 