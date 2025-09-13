# Database Schema

This document outlines the database schema design for the AI CEO platform.

## Overview

The database is implemented using PostgreSQL and uses SQLAlchemy as the ORM. The schema is designed to support:
- Business and customer management
- Order processing and tracking
- Payment handling
- AI-powered analytics
- Communication logs

## Entity Relationship Diagram

```mermaid
erDiagram
    Business ||--o{ Customer : has
    Business ||--o{ Order : manages
    Customer ||--o{ Order : places
    Order ||--o{ OrderItem : contains
    Order ||--o{ Payment : has
    Business ||--o{ Communication : sends
    Customer ||--o{ Communication : receives
    Business ||--o{ Analytics : generates

    Business {
        uuid id PK
        string name
        string email
        string hashed_password
        string phone_number
        jsonb settings
        timestamp created_at
        timestamp updated_at
        boolean is_active
    }

    Customer {
        uuid id PK
        uuid business_id FK
        string name
        string email
        string phone_number
        jsonb preferences
        timestamp created_at
        timestamp last_order_date
        boolean is_active
    }

    Order {
        uuid id PK
        uuid business_id FK
        uuid customer_id FK
        decimal total_amount
        string status
        string payment_status
        timestamp order_date
        jsonb metadata
        timestamp created_at
        timestamp updated_at
    }

    OrderItem {
        uuid id PK
        uuid order_id FK
        string name
        decimal price
        integer quantity
        jsonb attributes
        timestamp created_at
    }

    Payment {
        uuid id PK
        uuid order_id FK
        decimal amount
        string status
        string provider
        string transaction_id
        timestamp payment_date
        jsonb payment_details
    }

    Communication {
        uuid id PK
        uuid business_id FK
        uuid customer_id FK
        string type
        string content
        string status
        timestamp sent_at
        jsonb metadata
    }

    Analytics {
        uuid id PK
        uuid business_id FK
        string metric_type
        float value
        timestamp period_start
        timestamp period_end
        jsonb dimensions
        timestamp created_at
    }
```

## Table Descriptions

### Business

The central entity representing a business using the platform.

| Column          | Type         | Description                           | Constraints |
|-----------------|--------------|---------------------------------------|-------------|
| id             | UUID         | Primary key                           | PK, NOT NULL |
| name           | VARCHAR(255) | Business name                         | NOT NULL |
| email          | VARCHAR(255) | Business email                        | UNIQUE, NOT NULL |
| hashed_password| VARCHAR(255) | Encrypted password                    | NOT NULL |
| phone_number   | VARCHAR(20)  | Contact phone number                  | UNIQUE |
| settings       | JSONB        | Business configuration                | |
| created_at     | TIMESTAMP    | Record creation timestamp             | NOT NULL |
| updated_at     | TIMESTAMP    | Last update timestamp                 | NOT NULL |
| is_active      | BOOLEAN      | Account status                        | DEFAULT TRUE |

### Customer

Represents customers associated with a business.

| Column          | Type         | Description                           | Constraints |
|-----------------|--------------|---------------------------------------|-------------|
| id             | UUID         | Primary key                           | PK, NOT NULL |
| business_id    | UUID         | Reference to business                 | FK, NOT NULL |
| name           | VARCHAR(255) | Customer name                         | NOT NULL |
| email          | VARCHAR(255) | Customer email                        | |
| phone_number   | VARCHAR(20)  | Contact phone number                  | NOT NULL |
| preferences    | JSONB        | Customer preferences                  | |
| created_at     | TIMESTAMP    | Record creation timestamp             | NOT NULL |
| last_order_date| TIMESTAMP    | Date of last order                    | |
| is_active      | BOOLEAN      | Customer status                       | DEFAULT TRUE |

### Order

Tracks orders placed by customers.

| Column          | Type         | Description                           | Constraints |
|-----------------|--------------|---------------------------------------|-------------|
| id             | UUID         | Primary key                           | PK, NOT NULL |
| business_id    | UUID         | Reference to business                 | FK, NOT NULL |
| customer_id    | UUID         | Reference to customer                 | FK, NOT NULL |
| total_amount   | DECIMAL(10,2)| Total order amount                    | NOT NULL |
| status         | VARCHAR(50)  | Order status                          | NOT NULL |
| payment_status | VARCHAR(50)  | Payment status                        | NOT NULL |
| order_date     | TIMESTAMP    | Date order was placed                 | NOT NULL |
| metadata       | JSONB        | Additional order data                 | |
| created_at     | TIMESTAMP    | Record creation timestamp             | NOT NULL |
| updated_at     | TIMESTAMP    | Last update timestamp                 | NOT NULL |

### OrderItem

Individual items within an order.

| Column          | Type         | Description                           | Constraints |
|-----------------|--------------|---------------------------------------|-------------|
| id             | UUID         | Primary key                           | PK, NOT NULL |
| order_id       | UUID         | Reference to order                    | FK, NOT NULL |
| name           | VARCHAR(255) | Item name                             | NOT NULL |
| price          | DECIMAL(10,2)| Item price                           | NOT NULL |
| quantity       | INTEGER      | Quantity ordered                      | NOT NULL |
| attributes     | JSONB        | Item attributes                       | |
| created_at     | TIMESTAMP    | Record creation timestamp             | NOT NULL |

### Payment

Tracks payment transactions for orders.

| Column          | Type         | Description                           | Constraints |
|-----------------|--------------|---------------------------------------|-------------|
| id             | UUID         | Primary key                           | PK, NOT NULL |
| order_id       | UUID         | Reference to order                    | FK, NOT NULL |
| amount         | DECIMAL(10,2)| Payment amount                        | NOT NULL |
| status         | VARCHAR(50)  | Payment status                        | NOT NULL |
| provider       | VARCHAR(50)  | Payment provider                      | NOT NULL |
| transaction_id | VARCHAR(255) | Provider transaction ID               | UNIQUE |
| payment_date   | TIMESTAMP    | Date of payment                       | NOT NULL |
| payment_details| JSONB        | Additional payment information        | |

### Communication

Records of communications sent to customers.

| Column          | Type         | Description                           | Constraints |
|-----------------|--------------|---------------------------------------|-------------|
| id             | UUID         | Primary key                           | PK, NOT NULL |
| business_id    | UUID         | Reference to business                 | FK, NOT NULL |
| customer_id    | UUID         | Reference to customer                 | FK, NOT NULL |
| type           | VARCHAR(50)  | Communication type                    | NOT NULL |
| content        | TEXT         | Message content                       | NOT NULL |
| status         | VARCHAR(50)  | Delivery status                       | NOT NULL |
| sent_at        | TIMESTAMP    | Send timestamp                        | NOT NULL |
| metadata       | JSONB        | Additional message data               | |

### Analytics

Stores business analytics and metrics.

| Column          | Type         | Description                           | Constraints |
|-----------------|--------------|---------------------------------------|-------------|
| id             | UUID         | Primary key                           | PK, NOT NULL |
| business_id    | UUID         | Reference to business                 | FK, NOT NULL |
| metric_type    | VARCHAR(50)  | Type of metric                        | NOT NULL |
| value          | FLOAT        | Metric value                          | NOT NULL |
| period_start   | TIMESTAMP    | Start of measurement period           | NOT NULL |
| period_end     | TIMESTAMP    | End of measurement period             | NOT NULL |
| dimensions     | JSONB        | Additional metric dimensions          | |
| created_at     | TIMESTAMP    | Record creation timestamp             | NOT NULL |

## Indexes

### Business
- `idx_business_email` on `(email)`
- `idx_business_phone` on `(phone_number)`

### Customer
- `idx_customer_business` on `(business_id)`
- `idx_customer_phone` on `(phone_number)`
- `idx_customer_email` on `(email)`

### Order
- `idx_order_business` on `(business_id)`
- `idx_order_customer` on `(customer_id)`
- `idx_order_date` on `(order_date)`
- `idx_order_status` on `(status)`

### OrderItem
- `idx_orderitem_order` on `(order_id)`

### Payment
- `idx_payment_order` on `(order_id)`
- `idx_payment_transaction` on `(transaction_id)`
- `idx_payment_date` on `(payment_date)`

### Communication
- `idx_communication_business` on `(business_id)`
- `idx_communication_customer` on `(customer_id)`
- `idx_communication_sent` on `(sent_at)`

### Analytics
- `idx_analytics_business` on `(business_id)`
- `idx_analytics_period` on `(period_start, period_end)`
- `idx_analytics_type` on `(metric_type)`

## Constraints

### Foreign Keys
- `Customer.business_id` → `Business.id`
- `Order.business_id` → `Business.id`
- `Order.customer_id` → `Customer.id`
- `OrderItem.order_id` → `Order.id`
- `Payment.order_id` → `Order.id`
- `Communication.business_id` → `Business.id`
- `Communication.customer_id` → `Customer.id`
- `Analytics.business_id` → `Business.id`

### Check Constraints
- `Order.total_amount >= 0`
- `OrderItem.quantity > 0`
- `OrderItem.price >= 0`
- `Payment.amount >= 0`
- `Analytics.value >= 0`

## Triggers

1. **Update Order Total**
   - Automatically updates `Order.total_amount` when OrderItems are added/modified

2. **Update Last Order Date**
   - Updates `Customer.last_order_date` when new orders are created

3. **Timestamp Management**
   - Automatically sets `created_at` for all tables
   - Updates `updated_at` for tables with modification tracking

## Partitioning

Large tables are partitioned for better performance:

### Analytics
- Partitioned by month using `period_start`
- Retention policy: 24 months

### Communication
- Partitioned by month using `sent_at`
- Retention policy: 12 months

## Backup Strategy

1. **Full Backups**
   - Daily full database dumps
   - Retained for 30 days

2. **WAL Archiving**
   - Continuous WAL archiving
   - Point-in-time recovery capability
   - Retained for 7 days

## Performance Considerations

1. **Materialized Views**
   - Monthly business metrics
   - Customer order summaries
   - Payment statistics

2. **Vacuum Strategy**
   - Automated vacuum on tables with high update frequency
   - Manual vacuum full scheduled monthly

3. **Table Statistics**
   - Regular analysis of tables for query optimization
   - Custom statistics for specific columns 