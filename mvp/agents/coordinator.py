from typing import Dict, List, Any
import logging
from langchain_core.messages import HumanMessage, AIMessage
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor
from langchain.agents.structured_chat.base import StructuredChatAgent
from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from agents.financial_agent import FinancialAgent
from agents.inventory_agent import InventoryAgent
from agents.customer_agent import CustomerAgent
from agents.analytics_agent import AnalyticsAgent
from config import GROQ_API_KEY, LLM_MODEL, TEMPERATURE, SYSTEM_PROMPT_TEMPLATE

logger = logging.getLogger(__name__)

class BusinessContext(BaseModel):
    business_id: str
    business_type: str
    business_name: str
    owner_name: str
    language: str = "en"
    
    # Dynamic business context that gets updated
    current_focus: str = "general"
    recent_topics: List[str] = Field(default_factory=list)
    active_workflows: List[str] = Field(default_factory=list)

class CoordinatorAgent:
    """
    Central agent that orchestrates specialized business agents.
    Routes queries to the appropriate specialist agent and maintains conversation context.
    """
    
    def __init__(self, knowledge_base, conversation_memory):
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model_name=LLM_MODEL,
            temperature=TEMPERATURE
        )
        self.knowledge_base = knowledge_base
        self.conversation_memory = conversation_memory
        self.business_contexts: Dict[str, BusinessContext] = {}
        
        # Initialize specialized agents
        self.financial_agent = FinancialAgent(self.llm, knowledge_base)
        self.inventory_agent = InventoryAgent(self.llm, knowledge_base)
        self.customer_agent = CustomerAgent(self.llm, knowledge_base)
        self.analytics_agent = AnalyticsAgent(self.llm, knowledge_base)
        
        # Create the routing agent with tools
        self._create_routing_agent()
    
    def _create_routing_agent(self):
        """Create the LangChain agent for routing queries"""
        tools = self._get_tools()
        
        system_message = """You are the coordinator for AI CEO, an intelligent business assistant.
        Your job is to understand user queries and route them to the appropriate specialized agent.
        Always use the most relevant tool based on the user's request.
        If a request spans multiple domains, break it down and use multiple tools as needed.
        Provide comprehensive, actionable responses that combine insights across domains when appropriate.
        """
        
        self.agent = StructuredChatAgent.from_llm_and_tools(
            llm=self.llm,
            tools=tools,
            system_message=system_message
        )
        
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True
        )
    
    def _get_tools(self) -> List[BaseTool]:
        """Get tools for the routing agent"""
        return [
            self.financial_agent.get_tool(),
            self.inventory_agent.get_tool(),
            self.customer_agent.get_tool(),
            self.analytics_agent.get_tool()
        ]
    
    def _get_business_context(self, user_id: str) -> BusinessContext:
        """Get or create a business context for a user"""
        if user_id not in self.business_contexts:
            # In a real implementation, this would load from a database
            # For MVP, we'll create a default context
            self.business_contexts[user_id] = BusinessContext(
                business_id=user_id,
                business_type="retail",  # Default type
                business_name="Your Business",
                owner_name="Owner"
            )
        return self.business_contexts[user_id]
    
    def _update_context(self, user_id: str, query: str, response: str):
        """Update the business context based on the conversation"""
        context = self._get_business_context(user_id)
        
        # Use LLM to extract topic from the conversation
        topic_extraction_prompt = f"""
        Based on this conversation, what business topic is being discussed?
        Choose the most specific category from: finance, inventory, customers, sales, operations, marketing, or general.
        
        User query: {query}
        Response: {response}
        
        Topic (just the single word):
        """
        
        topic_message = self.llm.invoke(topic_extraction_prompt)
        topic = topic_message.content.strip().lower()
        
        # Update context
        context.current_focus = topic
        if topic not in context.recent_topics:
            context.recent_topics.insert(0, topic)
            context.recent_topics = context.recent_topics[:5]  # Keep only 5 most recent
    
    async def process_message(self, user_id: str, message: str) -> str:
        """Process an incoming message and return the response"""
        logger.info(f"Processing message for user {user_id}: {message}")
        
        # Get business context
        context = self._get_business_context(user_id)
        
        # Retrieve conversation history
        history = self.conversation_memory.get_conversation_history(user_id)
        
        # Add context to the query if we have relevant context
        if history and context.current_focus != "general":
            augmented_message = f"[Current focus: {context.current_focus}] {message}"
        else:
            augmented_message = message
        
        # Execute the agent
        response = await self.agent_executor.ainvoke({"input": augmented_message})
        result = response.get("output", "I'm sorry, I couldn't process that request properly.")
        
        # Update conversation memory
        self.conversation_memory.add_exchange(user_id, message, result)
        
        # Update business context
        self._update_context(user_id, message, result)
        
        return result 