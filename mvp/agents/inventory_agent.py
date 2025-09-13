from typing import Dict, Any
import logging
import json
from langchain.tools import BaseTool
from langchain_core.messages import HumanMessage, AIMessage
from langchain.agents import AgentExecutor
from langchain.agents.structured_chat.base import StructuredChatAgent
from langchain.tools import tool
from tools.inventory_tools import (
    get_inventory_status_tool,
    check_stock_levels_tool,
    forecast_inventory_needs_tool,
    get_supplier_data_tool
)

logger = logging.getLogger(__name__)

class InventoryAgent:
    """
    Agent specialized in inventory and supply chain management.
    Handles questions about stock levels, inventory forecasting, and supplier management.
    """
    
    def __init__(self, llm, knowledge_base):
        self.llm = llm
        self.knowledge_base = knowledge_base
        self.tools = [
            get_inventory_status_tool(),
            check_stock_levels_tool(),
            forecast_inventory_needs_tool(),
            get_supplier_data_tool()
        ]
        
        # Create the inventory agent with system message
        system_message = """You are an inventory and supply chain expert for small businesses in India.
        You help business owners optimize their inventory, manage stock levels, and improve
        their supply chain. Be practical and actionable in your advice, focusing on 
        efficiency and cost reduction while maintaining proper stock levels.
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
        """Get a tool for the routing agent to use this inventory agent"""
        
        @tool("inventory_assistant", return_direct=True)
        def inventory_assistant(query: str) -> str:
            """
            Use for questions about inventory management, stock levels, product availability,
            supplier relationships, procurement, stock forecasting, and supply chain optimization.
            The input should be the user's complete inventory-related question.
            """
            try:
                result = self.agent_executor.invoke({"input": query})
                return result.get("output", "I couldn't analyze the inventory information properly.")
            except Exception as e:
                logger.error(f"Error in inventory agent: {e}")
                return "I encountered an error while analyzing your inventory data. Please try again with more specific information."
        
        return inventory_assistant 