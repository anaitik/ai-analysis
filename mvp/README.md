# AI CEO MVP

This MVP demonstrates the core functionality of the AI CEO platform, an AI-powered business assistant for small and medium businesses in India.

## Features

- **Multi-Agent System**: Specialized AI agents for finance, inventory, customers, and analytics
- **WhatsApp Integration**: Interact with AI CEO through WhatsApp
- **Business Dashboard**: Web-based dashboard with key metrics and insights
- **Adaptive Conversations**: Context-aware interactions that remember previous conversations
- **Visualization Capabilities**: Data visualizations to support business insights
- **Integration Ready**: Framework for connecting with business tools and data sources

## Technical Architecture

- **LangChain + Groq**: Leveraging the power of LangChain framework with Groq's LLM models
- **Agent-Based Design**: Each business domain handled by specialized agents
- **Contextual Memory**: Remembers conversation history and business context
- **Tool-Using Agents**: Agents can use specialized tools to perform data analysis and operations
- **Agentic Network**: Coordinator agent routes queries to appropriate specialized agents

## Getting Started

1. Clone this repository
2. Install requirements: `pip install -r requirements.txt`
3. Create a `.env` file with the required API keys:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   WHATSAPP_API_KEY=your_twilio_api_key_here
   WHATSAPP_PHONE_NUMBER=your_whatsapp_number_here
   ```
4. Start the API server: `python main.py`
5. Start the dashboard: `cd ui && streamlit run app.py`

## Using the WhatsApp Interface

Once configured with Twilio, users can interact with AI CEO by sending messages to the configured WhatsApp number:

- **Business Questions**: "How are my sales trending this month?"
- **Financial Queries**: "What's my current cash flow situation?"
- **Inventory Questions**: "Which products should I restock soon?"
- **Customer Insights**: "Who are my top 5 customers this quarter?"
- **Proactive Alerts**: AI CEO will send notifications about important business events

## Dashboard

The web dashboard provides:

- **Business Overview**: Key performance indicators and metrics
- **Financial Analysis**: Revenue, expenses, and profit trends
- **Inventory Management**: Stock levels and reordering recommendations
- **Customer Analytics**: Customer behavior and segmentation
- **AI Insights**: AI-generated observations and recommendations
- **Chat Interface**: Direct interaction with the AI CEO assistant

## Integration Capabilities

The MVP is designed to integrate with:

- **Accounting Software**: Connect to financial data sources
- **POS Systems**: Integrate with point-of-sale systems
- **E-commerce Platforms**: Connect to online stores
- **Inventory Systems**: Sync with inventory management tools
- **CRM Software**: Access customer relationship data

## License

This software is proprietary and confidential. 