from typing import Dict, List, Tuple, Optional
import time
from langchain_core.messages import HumanMessage, AIMessage
from config import AGENT_MEMORY_TOKEN_LIMIT

class ConversationMemory:
    """
    Manages conversation history for each user.
    Provides retrieval and storage of conversation exchanges.
    """
    
    def __init__(self):
        # In-memory storage for conversations
        # In a production system, this would be stored in a database
        self.conversations: Dict[str, List[Tuple[float, HumanMessage, AIMessage]]] = {}
        
    def add_exchange(self, user_id: str, user_message: str, ai_response: str):
        """Add a message exchange to the conversation history"""
        if user_id not in self.conversations:
            self.conversations[user_id] = []
        
        # Add the exchange with a timestamp
        exchange = (
            time.time(),
            HumanMessage(content=user_message),
            AIMessage(content=ai_response)
        )
        
        self.conversations[user_id].append(exchange)
        self._prune_history(user_id)
    
    def get_conversation_history(self, user_id: str, limit: Optional[int] = None) -> List[Tuple[HumanMessage, AIMessage]]:
        """Get the conversation history for a user"""
        if user_id not in self.conversations:
            return []
        
        # Get the most recent exchanges, limited by count if specified
        exchanges = self.conversations[user_id]
        if limit:
            exchanges = exchanges[-limit:]
        
        # Return just the messages without timestamps
        return [(exchange[1], exchange[2]) for exchange in exchanges]
    
    def get_formatted_history(self, user_id: str, limit: Optional[int] = None) -> str:
        """Get the conversation history as a formatted string"""
        history = self.get_conversation_history(user_id, limit)
        if not history:
            return ""
        
        formatted = []
        for human_msg, ai_msg in history:
            formatted.append(f"User: {human_msg.content}")
            formatted.append(f"AI CEO: {ai_msg.content}")
        
        return "\n\n".join(formatted)
    
    def _prune_history(self, user_id: str):
        """Prune conversation history to stay within token limits"""
        if user_id not in self.conversations:
            return
        
        # Simple approximation of token count based on character count
        # In a production system, this would use a proper tokenizer
        total_chars = sum(
            len(exchange[1].content) + len(exchange[2].content)
            for exchange in self.conversations[user_id]
        )
        
        # Assuming ~4 chars per token on average
        estimated_tokens = total_chars // 4
        
        # If we're over the limit, remove oldest exchanges until under limit
        while estimated_tokens > AGENT_MEMORY_TOKEN_LIMIT and self.conversations[user_id]:
            # Remove the oldest exchange
            self.conversations[user_id].pop(0)
            
            # Recalculate token count
            total_chars = sum(
                len(exchange[1].content) + len(exchange[2].content)
                for exchange in self.conversations[user_id]
            )
            estimated_tokens = total_chars // 4
    
    def clear_history(self, user_id: str):
        """Clear the conversation history for a user"""
        if user_id in self.conversations:
            self.conversations[user_id] = [] 