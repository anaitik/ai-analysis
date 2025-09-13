# Customer Interaction Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant C as Customer
    participant W as WhatsApp API
    participant CH as Communication Hub
    participant AI as AI Engine
    participant CM as Customer Management
    participant DB as MongoDB

    C->>W: Send Message
    W->>CH: Forward Message
    CH->>DB: Log Raw Message
    CH->>AI: Process Message
    
    AI->>CM: Get Customer Context
    CM->>DB: Fetch Customer Data
    DB->>CM: Return Customer Data
    CM->>AI: Provide Context
    
    AI->>AI: Generate Response
    AI->>CH: Return Response
    CH->>DB: Log Response
    CH->>W: Send Response
    W->>C: Deliver Message

    Note over AI: Intent Classification
    Note over AI: Context Processing
    Note over AI: Response Generation
```

## Flow Description

1. **Customer Initiates**
   - Customer sends a message through WhatsApp
   - Message is received by WhatsApp Business API

2. **Initial Processing**
   - Communication Hub receives the message
   - Raw message is logged in MongoDB
   - Message is forwarded to AI Engine

3. **Context Gathering**
   - AI Engine requests customer context
   - Customer Management service fetches relevant data
   - Context is provided back to AI Engine

4. **Response Generation**
   - AI Engine processes intent
   - Generates appropriate response
   - Response is sent back through communication chain

5. **Delivery**
   - Response is logged in database
   - Sent back through WhatsApp
   - Delivered to customer

## Key Components

1. **Customer**
   - End user interacting with the system
   - Uses WhatsApp as primary communication channel

2. **WhatsApp API**
   - Handles message transmission
   - Manages delivery status
   - Provides message metadata

3. **Communication Hub**
   - Routes messages
   - Manages message queue
   - Handles retries and failures

4. **AI Engine**
   - Processes natural language
   - Classifies intent
   - Generates responses

5. **Customer Management**
   - Maintains customer profiles
   - Tracks interaction history
   - Provides context for AI

6. **MongoDB**
   - Stores all interactions
   - Maintains customer data
   - Logs system activities 