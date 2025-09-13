import logging
from twilio.rest import Client
from config import WHATSAPP_API_KEY, WHATSAPP_PHONE_NUMBER

logger = logging.getLogger(__name__)

class WhatsAppService:
    """Service for sending and receiving WhatsApp messages using Twilio"""
    
    def __init__(self):
        self.client = Client(WHATSAPP_API_KEY, WHATSAPP_API_KEY)
        self.from_number = WHATSAPP_PHONE_NUMBER
    
    async def send_message(self, to_number: str, message: str):
        """Send a WhatsApp message to a user"""
        try:
            message = self.client.messages.create(
                body=message,
                from_=f"whatsapp:{self.from_number}",
                to=f"whatsapp:{to_number}"
            )
            logger.info(f"Sent message to {to_number}: {message.sid}")
            return message.sid
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
            raise
    
    async def send_image(self, to_number: str, image_url: str, caption: str = None):
        """Send an image via WhatsApp"""
        try:
            message = self.client.messages.create(
                media_url=[image_url],
                body=caption,
                from_=f"whatsapp:{self.from_number}",
                to=f"whatsapp:{to_number}"
            )
            logger.info(f"Sent image to {to_number}: {message.sid}")
            return message.sid
        except Exception as e:
            logger.error(f"Error sending WhatsApp image: {e}")
            raise

# Initialize WhatsApp service
whatsapp_service = WhatsAppService()

async def process_whatsapp_message(from_number: str, message_body: str, coordinator):
    """Process an incoming WhatsApp message and send a response"""
    try:
        # Process the message with the coordinator agent
        response = await coordinator.process_message(from_number, message_body)
        
        # Check if response contains visualization indicators
        if "[CHART]" in response:
            # Extract the chart description and generate visualization
            from services.visualization_service import generate_visualization
            
            chart_start = response.find("[CHART]")
            chart_end = response.find("[/CHART]")
            
            if chart_start >= 0 and chart_end >= 0:
                chart_description = response[chart_start + 7:chart_end]
                text_response = response[:chart_start] + response[chart_end + 8:]
                
                # Generate visualization
                image_url = await generate_visualization(chart_description, from_number)
                
                # Send text response
                await whatsapp_service.send_message(from_number, text_response.strip())
                
                # Send visualization
                await whatsapp_service.send_image(
                    from_number, 
                    image_url, 
                    "Here's the visualization you requested"
                )
                
                return
        
        # Send text response
        await whatsapp_service.send_message(from_number, response)
        
    except Exception as e:
        logger.error(f"Error processing WhatsApp message: {e}")
        error_message = "I'm sorry, I encountered an issue processing your request. Please try again in a moment."
        await whatsapp_service.send_message(from_number, error_message) 