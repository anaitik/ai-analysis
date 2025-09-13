from typing import Dict, Any
import logging
import json
from langchain.tools import BaseTool
from langchain_core.messages import HumanMessage, AIMessage
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor
from langchain.agents.structured_chat.base import StructuredChatAgent
from langchain.tools import tool
from tools.financial_tools import (
    get_cashflow_tool,
    get_profit_loss_tool,
    get_invoice_status_tool,
    forecast_revenue_tool
)

logger = logging.getLogger(__name__)

class FinancialAgent:
    """
    Agent specialized in financial matters for small businesses.
    Handles questions about cash flow, profit/loss, invoices, and financial forecasting.
    """
    
    def __init__(self, llm, knowledge_base):
        self.llm = llm
        self.knowledge_base = knowledge_base
        self.tools = [
            get_cashflow_tool(),
            get_profit_loss_tool(),
            get_invoice_status_tool(),
            forecast_revenue_tool()
        ]
        
        # Create the financial agent with system message
        system_message = """You are a financial expert for small businesses in India.
        You analyze financial data and provide insights that help business owners
        make better financial decisions. Be clear, concise, and actionable in your advice.
        Always explain financial concepts in simple terms that non-experts can understand.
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
        """Get a tool for the routing agent to use this financial agent"""
        
        @tool("financial_assistant", return_direct=True)
        def financial_assistant(query: str) -> str:
            """
            Use for questions about business finances, cash flow, profit/loss statements,
            invoices, payments, financial forecasting, expenses, revenue, and financial management.
            The input should be the user's complete financial question.
            """
            try:
                result = self.agent_executor.invoke({"input": query})
                return result.get("output", "I couldn't analyze the financial information properly.")
            except Exception as e:
                logger.error(f"Error in financial agent: {e}")
                return "I encountered an error while analyzing your financial data. Please try again with more specific information."
        
        return financial_assistant 