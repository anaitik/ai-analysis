# Data Model

## Overview

This document defines the database schema and data models for the AI CEO platform. The system uses MongoDB as its primary database, leveraging its document-oriented structure for flexibility and scalability.

## Database Design Principles

1. **Document-Oriented Approach**
   - Optimize for application access patterns
   - Embed related data when appropriate
   - Reference separate collections for complex relationships

2. **Performance Considerations**
   - Strategic indexing for common queries
   - Denormalization for read-heavy operations
   - Pagination and limit controls

3. **Scalability Design**
   - Horizontal sharding capability
   - Efficient shard key selection
   - Controlled document growth

## Core Collections

### 1. Customers

Stores information about businesses using the AI CEO platform.

```json
{
  "_id": "ObjectId",
  "phone": "String",  // E.164 format, shard key
  "name": "String",
  "email": "String",
  "business_name": "String",
  "business_type": "String",  // enum: retail, manufacturing, service, etc.
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "preferences": {
    "language": "String",
    "notification_channels": ["String"],  // sms, whatsapp, email
    "business_hours": {
      "timezone": "String",
      "schedule": [{
        "day": "Number",  // 0-6, 0 is Sunday
        "open": "String",  // HH:MM format
        "close": "String"  // HH:MM format
      }]
    }
  },
  "subscription": {
    "plan": "String",  // basic, professional, enterprise
    "status": "String",  // active, trial, expired
    "trial_end": "DateTime",
    "next_billing_date": "DateTime"
  },
  "verified": "Boolean",
  "tags": ["String"],
  "integrations": [{
    "type": "String",  // accounting, pos, ecommerce
    "provider": "String",  // tally, quickbooks, shopify
    "auth_data": "Object",  // encrypted
    "status": "String",  // connected, disconnected, error
    "last_sync": "DateTime"
  }],
  "metadata": "Object"  // Additional customer data
}
```

### 2. Users

Stores information about individual users who access the system.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",  // Reference to Customers collection
  "email": "String",
  "phone": "String",  // E.164 format
  "name": "String",
  "role": "String",  // owner, admin, staff
  "permissions": ["String"],
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "last_login": "DateTime",
  "auth": {
    "password_hash": "String",  // Hashed password
    "mfa_enabled": "Boolean",
    "mfa_method": "String"  // app, sms
  },
  "preferences": {
    "language": "String",
    "theme": "String",
    "notifications": {
      "email": "Boolean",
      "sms": "Boolean",
      "push": "Boolean",
      "whatsapp": "Boolean"
    }
  },
  "status": "String"  // active, suspended, invited
}
```

### 3. Conversations

Tracks all communication threads between users and the AI system.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",  // Reference to Customers collection
  "channel": "String",  // whatsapp, sms, webapp
  "status": "String",  // active, closed, archived
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "closed_at": "DateTime",
  "metadata": {
    "source": "String",  // user, system, integration
    "context": "String",  // inquiry, support, order
    "tags": ["String"]
  },
  "participants": [{
    "type": "String",  // user, ai, integration
    "id": "String",  // user_id or integration name
    "role": "String"  // customer, agent, system
  }],
  "summary": "String",  // AI-generated conversation summary
  "ai_context": {
    "intent": "String",
    "entities": [{"name": "String", "value": "String"}],
    "sentiment": "String",
    "topics": ["String"]
  }
}
```

### 4. Messages

Stores individual messages within conversations.

```json
{
  "_id": "ObjectId",
  "conversation_id": "ObjectId",  // Reference to Conversations collection, shard key
  "customer_id": "ObjectId",  // Reference to Customers collection
  "sender": {
    "type": "String",  // user, ai, integration
    "id": "String",  // user_id or integration name
    "name": "String"
  },
  "timestamp": "DateTime",
  "content": {
    "type": "String",  // text, image, document, audio, location, template
    "text": "String",
    "media_url": "String",
    "media_type": "String",
    "latitude": "Number",
    "longitude": "Number"
  },
  "status": "String",  // sent, delivered, read, failed
  "metadata": {
    "ai_processed": "Boolean",
    "intent": "String",
    "entities": [{"name": "String", "value": "String"}],
    "sentiment": "Number",  // -1 to 1
    "language": "String"
  },
  "template_data": "Object"  // For template messages
}
```

### 5. Tasks

Manages tasks and actions assigned by or to users or AI.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",  // Reference to Customers collection
  "title": "String",
  "description": "String",
  "status": "String",  // pending, in_progress, completed, cancelled
  "priority": "String",  // low, medium, high, urgent
  "due_date": "DateTime",
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "completed_at": "DateTime",
  "creator": {
    "type": "String",  // user, ai, integration
    "id": "String"
  },
  "assignee": {
    "type": "String",  // user, ai, integration
    "id": "String"
  },
  "related_to": {
    "type": "String",  // conversation, order, customer, etc.
    "id": "String"
  },
  "recurring": {
    "is_recurring": "Boolean",
    "frequency": "String",  // daily, weekly, monthly
    "interval": "Number",
    "end_date": "DateTime"
  },
  "reminders": [{
    "time": "DateTime",
    "sent": "Boolean"
  }],
  "tags": ["String"]
}
```

### 6. Orders

Tracks business transactions and orders.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",  // Reference to Customers collection, shard key
  "order_number": "String",
  "status": "String",  // new, processing, shipped, delivered, cancelled
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "completed_at": "DateTime",
  "customer_contact": {
    "name": "String",
    "phone": "String",
    "email": "String",
    "address": {
      "line1": "String",
      "line2": "String",
      "city": "String",
      "state": "String",
      "postal_code": "String",
      "country": "String"
    }
  },
  "items": [{
    "product_id": "String",
    "name": "String",
    "sku": "String",
    "quantity": "Number",
    "unit_price": "Number",
    "subtotal": "Number",
    "taxes": "Number",
    "discounts": "Number",
    "options": ["Object"]
  }],
  "pricing": {
    "subtotal": "Number",
    "taxes": "Number",
    "shipping": "Number",
    "discounts": "Number",
    "total": "Number",
    "currency": "String"
  },
  "payment": {
    "status": "String",  // pending, paid, partial, refunded
    "method": "String",  // credit_card, upi, bank_transfer
    "transactions": [{
      "id": "String",
      "provider": "String",
      "amount": "Number",
      "status": "String",
      "timestamp": "DateTime"
    }]
  },
  "fulfillment": {
    "shipping_method": "String",
    "tracking_number": "String",
    "tracking_url": "String",
    "shipped_date": "DateTime",
    "expected_delivery": "DateTime"
  },
  "notes": "String",
  "tags": ["String"],
  "source": "String",  // pos, online, whatsapp, phone
  "metadata": "Object"
}
```

### 7. Payments

Tracks payment transactions.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",  // Reference to Customers collection
  "order_id": "ObjectId",  // Reference to Orders collection
  "transaction_id": "String",
  "amount": "Number",
  "currency": "String",
  "status": "String",  // initiated, completed, failed, refunded
  "payment_method": {
    "type": "String",  // upi, credit_card, bank_transfer
    "provider": "String",  // razorpay, stripe, etc.
    "details": "Object"  // Provider-specific details
  },
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "completed_at": "DateTime",
  "metadata": {
    "gateway_response": "Object",
    "ip_address": "String",
    "user_agent": "String"
  },
  "refunds": [{
    "amount": "Number",
    "reason": "String",
    "status": "String",
    "transaction_id": "String",
    "created_at": "DateTime"
  }]
}
```

### 8. AIContext

Stores AI context and learning data for improved responses.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",  // Reference to Customers collection
  "type": "String",  // session, learning, feedback
  "created_at": "DateTime",
  "expires_at": "DateTime",
  "context_data": {
    "conversation_history": [{
      "role": "String",  // user, assistant
      "content": "String",
      "timestamp": "DateTime"
    }],
    "inferred_entities": [{
      "name": "String",
      "value": "String",
      "confidence": "Number"
    }],
    "customer_context": {
      "recent_orders": ["ObjectId"],
      "preferences": "Object",
      "recent_topics": ["String"]
    }
  },
  "feedback": {
    "rating": "Number",  // 1-5
    "comments": "String",
    "categories": ["String"]  // accuracy, helpfulness, etc.
  },
  "metadata": {
    "source": "String",
    "session_id": "String",
    "device_info": "Object"
  }
}
```

### 9. Analytics

Stores aggregated analytics data for reporting.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",  // Reference to Customers collection
  "type": "String",  // financial, conversation, orders, inventory
  "period": "String",  // daily, weekly, monthly
  "date": "DateTime",
  "metrics": {
    "conversations": {
      "total": "Number",
      "resolved": "Number",
      "avg_resolution_time": "Number",
      "satisfaction_score": "Number"
    },
    "sales": {
      "total_revenue": "Number",
      "order_count": "Number",
      "avg_order_value": "Number",
      "product_mix": "Object"
    },
    "inventory": {
      "stock_value": "Number",
      "stockout_events": "Number",
      "turnover_rate": "Number"
    },
    "customer": {
      "new_customers": "Number",
      "repeat_customers": "Number",
      "churn_rate": "Number"
    }
  },
  "segments": [{
    "name": "String",
    "metrics": "Object"
  }],
  "trends": {
    "direction": "String",  // up, down, stable
    "percentage": "Number",
    "comparison_period": "String"
  }
}
```

### 10. Integrations

Manages third-party service connections.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",  // Reference to Customers collection
  "provider": "String",  // quickbooks, tally, shopify, etc.
  "type": "String",  // accounting, pos, ecommerce, payment
  "status": "String",  // active, disconnected, error
  "auth_data": {
    "access_token": "String",  // encrypted
    "refresh_token": "String",  // encrypted
    "expires_at": "DateTime",
    "scope": "String"
  },
  "settings": {
    "sync_frequency": "String",  // hourly, daily, realtime
    "sync_entities": ["String"],  // customers, orders, products
    "mappings": "Object"  // Field mappings
  },
  "metadata": {
    "last_sync": "DateTime",
    "error_count": "Number",
    "last_error": "String"
  },
  "created_at": "DateTime",
  "updated_at": "DateTime"
}
```

## Indexes and Performance

### Primary Indexes

| Collection | Index | Purpose | Type |
|------------|-------|---------|------|
| Customers | `{ phone: 1 }` | Lookup and sharding | Unique |
| Customers | `{ email: 1 }` | Lookup | Unique |
| Users | `{ email: 1 }` | Authentication | Unique |
| Users | `{ customer_id: 1, role: 1 }` | User management | Compound |
| Conversations | `{ customer_id: 1, created_at: -1 }` | Conversation listing | Compound |
| Messages | `{ conversation_id: 1, timestamp: 1 }` | Message retrieval | Compound |
| Orders | `{ customer_id: 1, created_at: -1 }` | Order listing | Compound |
| Payments | `{ order_id: 1 }` | Payment retrieval | Standard |
| Tasks | `{ customer_id: 1, status: 1, due_date: 1 }` | Task management | Compound |
| AIContext | `{ customer_id: 1, expires_at: 1 }` | Context retrieval | Compound |

### Secondary Indexes

| Collection | Index | Purpose |
|------------|-------|---------|
| Customers | `{ business_type: 1 }` | Segmentation |
| Conversations | `{ status: 1, updated_at: -1 }` | Active conversations |
| Messages | `{ "metadata.intent": 1 }` | Intent analysis |
| Orders | `{ status: 1, created_at: -1 }` | Order status tracking |
| Payments | `{ status: 1, created_at: -1 }` | Payment reconciliation |
| Analytics | `{ customer_id: 1, type: 1, date: -1 }` | Reporting |

## Data Validation Rules

1. **Phone Numbers**: E.164 format validation (+[country code][number])
2. **Email Addresses**: RFC 5322 compliant validation
3. **Monetary Values**: Decimal precision to 2 places
4. **Dates**: ISO 8601 format (UTC storage with timezone display)
5. **Status Fields**: Enum validation against allowable values

## Data Retention Policies

1. **Customers**: Retained indefinitely, with option for account deletion
2. **Messages**: 
   - Active customers: 1 year rolling retention
   - Inactive customers: 90 days after account closure
3. **Orders & Payments**: 7 years for financial compliance
4. **Analytics Data**: 
   - Detailed data: 2 years
   - Aggregated data: Indefinite
5. **AIContext**:
   - Session context: 24 hours
   - Learning context: 90 days

## Sharding Strategy

1. **Shard Keys**:
   - Customers: `phone`
   - Conversations: `{ customer_id: 1, created_at: -1 }`
   - Messages: `conversation_id`
   - Orders: `customer_id`

2. **Scaling Approach**:
   - Initial deployment: Single replica set
   - Growth stage: Sharded cluster with 3+ shards
   - Scale threshold: 5TB data or 10K operations/second

## Data Migration and Evolution Strategy

1. **Schema Versioning**:
   - Schema version tracking in documents
   - Migration scripts for version transitions
   - Support for multiple schema versions during transition

2. **Migration Approach**:
   - Background migrations for non-disruptive updates
   - Database triggers for incremental migrations
   - Dual-write pattern for critical collection changes

3. **Backward Compatibility**:
   - API layer translation for schema changes
   - Field deprecation before removal
   - Documentation of schema evolution 