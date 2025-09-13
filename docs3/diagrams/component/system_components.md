# System Component Diagram

```mermaid
graph TB
    subgraph External["External Services"]
        WA[WhatsApp API]
        SMS[SMS Gateway]
        PG[Payment Gateway]
        AI[OpenAI API]
    end

    subgraph Frontend["Frontend Layer"]
        WEB[Web Dashboard]
        MOB[Mobile App]
    end

    subgraph API["API Gateway"]
        AUTH[Authentication]
        ROUTE[Request Routing]
        RATE[Rate Limiting]
    end

    subgraph Core["Core Services"]
        CH[Communication Hub]
        CMS[Customer Management]
        PAY[Payment Service]
        INV[Inventory Service]
        AIS[AI Service]
        TASK[Task Scheduler]
    end

    subgraph Queue["Message Queue"]
        MQ[Redis Queue]
        PUB[Pub/Sub]
    end

    subgraph Storage["Data Storage"]
        DB[(MongoDB)]
        CACHE[(Redis Cache)]
    end

    subgraph Workers["Background Workers"]
        CW[Celery Workers]
        BEAT[Celery Beat]
    end

    %% External Connections
    WA --> API
    SMS --> API
    PG --> PAY
    AI --> AIS

    %% Frontend Connections
    WEB --> API
    MOB --> API

    %% API Gateway Connections
    API --> AUTH
    API --> ROUTE
    API --> RATE

    %% Core Service Connections
    AUTH --> Core
    ROUTE --> Core
    CH --> MQ
    CMS --> DB
    PAY --> DB
    INV --> DB
    AIS --> CACHE

    %% Queue Connections
    MQ --> CW
    PUB --> CW
    BEAT --> TASK

    %% Storage Connections
    Core --> DB
    Core --> CACHE
```

## Component Descriptions

### External Services
- **WhatsApp API**: Primary communication channel
- **SMS Gateway**: Secondary communication channel
- **Payment Gateway**: Payment processing
- **OpenAI API**: AI/ML capabilities

### Frontend Layer
- **Web Dashboard**: Admin interface
- **Mobile App**: Business owner interface

### API Gateway
- **Authentication**: JWT-based auth
- **Request Routing**: Service routing
- **Rate Limiting**: API protection

### Core Services
- **Communication Hub**: Message handling
- **Customer Management**: Customer data
- **Payment Service**: Transaction processing
- **Inventory Service**: Stock management
- **AI Service**: Intelligence layer
- **Task Scheduler**: Background jobs

### Message Queue
- **Redis Queue**: Task queue
- **Pub/Sub**: Event system

### Data Storage
- **MongoDB**: Primary database
- **Redis Cache**: Caching layer

### Background Workers
- **Celery Workers**: Task processing
- **Celery Beat**: Scheduled tasks

## Component Interactions

### Communication Flow
1. External messages enter through API Gateway
2. Messages are authenticated and routed
3. Core services process requests
4. Results are cached when appropriate
5. Background tasks are queued

### Data Flow
1. Client requests through API Gateway
2. Services fetch/store data in MongoDB
3. Frequently accessed data cached in Redis
4. Background tasks processed by workers

### Event Flow
1. Services publish events to Pub/Sub
2. Workers subscribe to relevant events
3. Tasks are processed asynchronously
4. Results are stored or notifications sent

## Scaling Considerations

### Horizontal Scaling
- API Gateway nodes
- Core service instances
- Worker nodes
- Database replicas

### Vertical Scaling
- MongoDB resources
- Redis memory
- Worker processing power

### Cache Strategy
- Response caching
- Session storage
- Rate limit tracking
- Temporary data storage

## Monitoring Points

### Service Health
- API Gateway status
- Core service status
- Worker health
- Queue depth

### Performance Metrics
- Response times
- Queue latency
- Cache hit rates
- Database performance

### Business Metrics
- Message volume
- Transaction success
- AI accuracy
- Customer satisfaction

## Security Measures

### API Security
- JWT authentication
- Rate limiting
- IP filtering
- Request validation

### Data Security
- Encryption at rest
- Secure connections
- Access control
- Audit logging

### Infrastructure Security
- Network isolation
- Service authentication
- Secret management
- Regular updates 