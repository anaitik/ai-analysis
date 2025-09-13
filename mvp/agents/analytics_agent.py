from typing import Dict, Any
import logging
import json
from langchain.tools import BaseTool
from langchain_core.messages import HumanMessage, AIMessage
from langchain.agents import AgentExecutor
from langchain.agents.structured_chat.base import StructuredChatAgent
from langchain.tools import tool
from tools.analytics_tools import (
    analyze_trend_tool,
    create_forecast_tool,
    identify_anomalies_tool,
    perform_comparison_tool
)

logger = logging.getLogger(__name__)

class AnalyticsAgent:
    """
    Agent specialized in business analytics and insights.
    Handles questions about trends, forecasts, and business performance analysis.
    """
    
    def __init__(self, llm, knowledge_base):
        self.llm = llm
        self.knowledge_base = knowledge_base
        self.tools = [
            analyze_trend_tool(),
            create_forecast_tool(),
            identify_anomalies_tool(),
            perform_comparison_tool()
        ]
        
        # Create the analytics agent with system message
        system_message = """You are a business analytics expert for small businesses in India.
        You analyze business data to find trends, patterns, and insights that help
        business owners make better decisions. Be clear and actionable in your analysis,
        focusing on practical recommendations that drive business improvement.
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
        """Get a tool for the routing agent to use this analytics agent"""
        
        @tool("analytics_assistant", return_direct=True)
        def analytics_assistant(query: str) -> str:
            """
            Use for questions about business trends, performance analysis, forecasting,
            competitive benchmarking, anomaly detection, and business intelligence.
            The input should be the user's complete analytics-related question.
            """
            try:
                result = self.agent_executor.invoke({"input": query})
                return result.get("output", "I couldn't perform the analytics properly.")
            except Exception as e:
                logger.error(f"Error in analytics agent: {e}")
                return "I encountered an error while analyzing your business data. Please try again with more specific information."
        
        return analytics_assistant 