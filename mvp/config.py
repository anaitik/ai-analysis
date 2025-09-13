import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys and Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WHATSAPP_API_KEY = os.getenv("WHATSAPP_API_KEY")
WHATSAPP_PHONE_NUMBER = os.getenv("WHATSAPP_PHONE_NUMBER")
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./vector_db")

# LLM Configuration
LLM_MODEL = os.getenv("LLM_MODEL", "llama3-70b-8192")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))

# Business Domain Configuration
DEFAULT_CURRENCY = os.getenv("DEFAULT_CURRENCY", "₹")
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "en")
BUSINESS_DOMAINS = ["retail", "manufacturing", "restaurant", "professional"]

# Agent Configuration
AGENT_MEMORY_TOKEN_LIMIT = 4000
AGENT_TIMEOUT = 60  # seconds

# System Prompts
SYSTEM_PROMPT_TEMPLATE = """You are AI CEO, an intelligent business assistant for {business_type} businesses in India.
You help business owners with {business_focus} by providing actionable insights and automating routine tasks.
Your tone is professional, confident, and helpful. You focus on providing clear, concise, and accurate information.
""" 