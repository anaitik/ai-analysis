import os
import shutil
from dotenv import load_dotenv

def setup_environment():
    """Set up the development environment for AI CEO MVP"""
    
    print("Setting up AI CEO MVP development environment...")
    
    # Check if .env file exists, if not, create from template
    if not os.path.exists(".env"):
        if os.path.exists(".env.example"):
            shutil.copy(".env.example", ".env")
            print("Created .env file from template. Please update with your API keys.")
        else:
            print("Warning: .env.example not found. Creating empty .env file.")
            with open(".env", "w") as f:
                f.write("# API Keys\n")
                f.write("GROQ_API_KEY=your_groq_api_key_here\n")
                f.write("WHATSAPP_API_KEY=your_twilio_api_key_here\n")
                f.write("WHATSAPP_PHONE_NUMBER=your_whatsapp_number_here\n\n")
                f.write("# LLM Configuration\n")
                f.write("LLM_MODEL=llama3-70b-8192\n")
                f.write("TEMPERATURE=0.2\n")
                f.write("MAX_TOKENS=4096\n")
    else:
        print(".env file already exists.")
    
    # Create the vector_db directory if it doesn't exist
    vector_db_path = os.getenv("VECTOR_DB_PATH", "./vector_db")
    if not os.path.exists(vector_db_path):
        os.makedirs(vector_db_path)
        print(f"Created vector database directory at {vector_db_path}")
    
    print("Setup complete! You can now run the application.")
    print("Start the API server: python main.py")
    print("Start the dashboard: cd ui && streamlit run app.py")

if __name__ == "__main__":
    # Load environment variables
    load_dotenv()
    
    # Run setup
    setup_environment() 