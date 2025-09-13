import logging
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
from services.whatsapp_service import process_whatsapp_message
from agents.coordinator import CoordinatorAgent
from memory.business_knowledge import BusinessKnowledgeBase
from memory.conversation_memory import ConversationMemory

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="AI CEO", description="AI-powered business assistant")

# Initialize core components
knowledge_base = BusinessKnowledgeBase()
conversation_memory = ConversationMemory()
coordinator = CoordinatorAgent(knowledge_base, conversation_memory)

class WhatsAppMessage(BaseModel):
    from_number: str
    message_body: str
    media_url: str = None

@app.post("/api/whatsapp/webhook")
async def whatsapp_webhook(message: WhatsAppMessage, background_tasks: BackgroundTasks):
    """Handle incoming WhatsApp messages"""
    logger.info(f"Received message from {message.from_number}: {message.message_body}")
    
    # Process message in background to avoid timeout
    background_tasks.add_task(
        process_whatsapp_message, 
        message.from_number, 
        message.message_body, 
        coordinator
    )
    
    return JSONResponse(status_code=200, content={"status": "processing"})

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True) 