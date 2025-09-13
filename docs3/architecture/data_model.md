# Database Schema Design

## MongoDB Collections

### 1. Customers
```json
{
  "_id": "ObjectId",
  "phone": "String",
  "name": "String",
  "email": "String",
  "business_name": "String",
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "preferences": {
    "language": "String",
    "notification_channels": ["String"],
    "business_hours": {
      "timezone": "String",
      "schedule": [{
        "day": "String",
        "start": "String",
        "end": "String"
      }]
    }
  },
  "tags": ["String"],
  "metadata": {
    "source": "String",
    "last_interaction": "DateTime"
  }
}
```

### 2. Conversations
```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",
  "channel": "String",
  "status": "String",
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "context": {
    "intent": "String",
    "entities": [{
      "type": "String",
      "value": "String"
    }],
    "sentiment": "String"
  },
  "metadata": {
    "source": "String",
    "platform_data": "Object"
  }
}
```

### 3. Messages
```json
{
  "_id": "ObjectId",
  "conversation_id": "ObjectId",
  "direction": "String",
  "content": {
    "type": "String",
    "text": "String",
    "media_url": "String"
  },
  "status": "String",
  "created_at": "DateTime",
  "delivered_at": "DateTime",
  "metadata": {
    "intent": "String",
    "confidence": "Number"
  }
}
```

### 4. Orders
```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",
  "status": "String",
  "total_amount": "Number",
  "items": [{
    "name": "String",
    "quantity": "Number",
    "price": "Number"
  }],
  "payment_status": "String",
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "metadata": {
    "source": "String",
    "conversation_id": "ObjectId"
  }
}
```

### 5. Payments
```json
{
  "_id": "ObjectId",
  "order_id": "ObjectId",
  "amount": "Number",
  "status": "String",
  "payment_method": "String",
  "transaction_id": "String",
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "metadata": {
    "gateway_response": "Object",
    "upi_id": "String"
  }
}
```

### 6. Inventory
```json
{
  "_id": "ObjectId",
  "name": "String",
  "sku": "String",
  "quantity": "Number",
  "price": "Number",
  "category": "String",
  "supplier_id": "ObjectId",
  "reorder_level": "Number",
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "metadata": {
    "location": "String",
    "tags": ["String"]
  }
}
```

### 7. AIContext
```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",
  "conversation_id": "ObjectId",
  "context_data": {
    "last_intents": ["String"],
    "entities": ["Object"],
    "preferences": "Object"
  },
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "expires_at": "DateTime"
}
```

## Indexes

### Customers
```javascript
{
  "phone": 1,
  "email": 1
}
```

### Conversations
```javascript
{
  "customer_id": 1,
  "created_at": -1
}
```

### Messages
```javascript
{
  "conversation_id": 1,
  "created_at": -1
}
```

### Orders
```javascript
{
  "customer_id": 1,
  "status": 1,
  "created_at": -1
}
```

### Payments
```javascript
{
  "order_id": 1,
  "status": 1
}
```

## Relationships

1. **Customer → Conversations**
   - One-to-Many
   - Referenced by customer_id

2. **Conversation → Messages**
   - One-to-Many
   - Referenced by conversation_id

3. **Customer → Orders**
   - One-to-Many
   - Referenced by customer_id

4. **Order → Payments**
   - One-to-Many
   - Referenced by order_id

## Data Retention Policies

1. **Messages**
   - Raw messages: 30 days
   - Processed messages: 90 days
   - Message metadata: 1 year

2. **Conversations**
   - Active conversations: Indefinite
   - Closed conversations: 1 year

3. **AIContext**
   - Session context: 24 hours
   - Learning context: 90 days

## Sharding Strategy

1. **Primary Shard Key**
   - Customers: phone
   - Messages: conversation_id
   - Orders: customer_id

2. **Compound Shard Keys**
   - Conversations: {customer_id, created_at}
   - Payments: {order_id, created_at} 