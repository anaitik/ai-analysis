from typing import Dict, Any
import logging
import json
from langchain.tools import BaseTool
from langchain_core.messages import HumanMessage, AIMessage
from langchain.agents import AgentExecutor
from langchain.agents.structured_chat.base import StructuredChatAgent
from langchain.tools import tool
from tools.customer_tools import (
    get_customer_segments_tool,
    get_customer_lifetime_value_tool,
    get_customer_acquisition_cost_tool,
    get_retention_rate_tool
)

logger = logging.getLogger(__name__)

class CustomerAgent:
    """
    Agent specialized in customer relationship management.
    Handles questions about customer segments, lifetime value, and customer trends.
    """
    
    def __init__(self, llm, knowledge_base):
        self.llm = llm
        self.knowledge_base = knowledge_base
        self.tools = [
            get_customer_segments_tool(),
            get_customer_lifetime_value_tool(),
            get_customer_acquisition_cost_tool(),
            get_retention_rate_tool()
        ]
        
        # Create the customer agent with system message
        system_message = """You are a customer analytics expert for small businesses in India.
        You analyze customer data to help business owners understand their customer base,
        identify valuable segments, and improve customer relationships. Be practical and
        actionable in your advice, focusing on tactics that small businesses can implement.
        """
        
        # Create the agent with the updated API
        self.agent = StructuredChatAgent.from_llm_and_tools(
            llm=self.llm,
            tools=self.tools,
            system_message=system_message
        )
        
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True
        )
    
    def get_tool(self) -> BaseTool:
        """Get a tool for the routing agent to use this customer agent"""
        
        @tool("customer_assistant", return_direct=True)
        def customer_assistant(query: str) -> str:
            """
            Use for questions about customers, customer segments, customer lifetime value,
            customer acquisition, retention strategies, loyalty programs, and customer analysis.
            The input should be the user's complete customer-related question.
            """
            try:
                result = self.agent_executor.invoke({"input": query})
                return result.get("output", "I couldn't analyze the customer information properly.")
            except Exception as e:
                logger.error(f"Error in customer agent: {e}")
                return "I encountered an error while analyzing your customer data. Please try again with more specific information."
        
        return customer_assistant 