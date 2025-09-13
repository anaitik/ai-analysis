# Quick Start Guide

This guide will help you get started with the AI CEO platform quickly.

## 1. Create a Business Account

### API Request

```http
POST /api/v1/auth/signup
Content-Type: application/json

{
    "email": "your.business@example.com",
    "password": "secure-password",
    "business_name": "Your Business Name",
    "business_type": "retail",
    "phone_number": "+919876543210"
}
```

### Response

```json
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer"
}
```

## 2. Add Your First Customer

### API Request

```http
POST /api/v1/customers
Authorization: Bearer your-access-token
Content-Type: application/json

{
    "name": "John Doe",
    "phone_number": "+919876543210",
    "email": "john@example.com",
    "address": "123 Main St",
    "preferences": "Prefers evening delivery"
}
```

### Response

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

## 3. Create Your First Order

### API Request

```http
POST /api/v1/orders
Authorization: Bearer your-access-token
Content-Type: application/json

{
    "customer_id": 1,
    "items": [
        {
            "id": 1,
            "name": "Product Name",
            "quantity": 2,
            "price": 99.99,
            "subtotal": 199.98
        }
    ],
    "total_amount": 199.98,
    "payment_method": "razorpay"
}
```

### Response

```json
{
    "id": 1,
    "order_number": "ORD-12345678",
    "customer_id": 1,
    "items": [...],
    "total_amount": 199.98,
    "status": "pending",
    "payment_status": "pending",
    "payment_method": "razorpay",
    "created_at": "2024-02-21T10:30:00Z"
}
```

## 4. Try the AI Assistant

### API Request

```http
POST /api/v1/assistant/chat
Authorization: Bearer your-access-token
Content-Type: application/json

{
    "content": "Generate a marketing message for a weekend sale",
    "role": "user"
}
```

### Response

```json
{
    "content": "🌟 Weekend Special Alert! 🌟\n\nEnjoy amazing discounts up to 50% off on our entire collection. Visit us this weekend to grab the best deals.\n\nDon't miss out! Sale ends Sunday.\n\n#WeekendSale #SpecialOffer",
    "role": "assistant"
}
```

## 5. Analyze Your Business

### API Request

```http
POST /api/v1/assistant/analyze-business
Authorization: Bearer your-access-token
```

### Response

```json
{
    "metrics": {
        "total_revenue": 199.98,
        "order_count": 1,
        "avg_order_value": 199.98
    },
    "insights": "Your business is just getting started. Focus on customer acquisition and building a loyal customer base..."
}
```

## Next Steps

1. **Customize Your Settings**
   - Update business hours
   - Configure WhatsApp templates
   - Set up payment gateways

2. **Explore Features**
   - Customer management
   - Order tracking
   - Marketing automation
   - Price optimization

3. **Integration**
   - Connect WhatsApp
   - Set up payment gateways
   - Configure webhooks

4. **Best Practices**
   - Regular backups
   - Monitor analytics
   - Update customer information

## Common Operations

### 1. Update Order Status

```http
PUT /api/v1/orders/1
Authorization: Bearer your-access-token
Content-Type: application/json

{
    "status": "completed"
}
```

### 2. Send Customer Message

```http
POST /api/v1/assistant/chat
Authorization: Bearer your-access-token
Content-Type: application/json

{
    "content": "Send order confirmation to customer 1",
    "role": "user"
}
```

### 3. Generate Marketing Campaign

```http
POST /api/v1/assistant/generate-marketing
Authorization: Bearer your-access-token
Content-Type: application/json

{
    "campaign_type": "welcome_offer"
}
```

## Troubleshooting

1. **Authentication Issues**
   - Verify your access token
   - Check token expiration
   - Ensure correct API endpoint

2. **Order Creation Issues**
   - Verify customer exists
   - Check payment gateway configuration
   - Validate order items

3. **AI Assistant Issues**
   - Check OpenAI API key
   - Verify internet connection
   - Check request format

## Support

Need help? Contact us:
- Email: support@aiceo.com
- Documentation: [Full Documentation](../README.md)
- API Reference: [API Docs](../api-reference/README.md) 