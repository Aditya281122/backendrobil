"""
🚀 START THE BACKEND SERVER

This file starts your backend server.
Run this to start the server that your Android app connects to.

TO START:
python start.py

WHAT IT DOES:
- Starts the FastAPI server on port 8000
- Makes your backend accessible to your Android app
- Shows logs of what's happening

AFTER STARTING:
- Open: http://localhost:8000/docs
- Test: python test_connection.py
"""
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    reload = os.getenv("RELOAD", "false").lower() == "true"
    log_level = os.getenv("LOG_LEVEL", "info")
    
    # For Render deployment, disable reload in production
    if os.getenv("RENDER"):
        reload = False
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level=log_level,
        access_log=True
    )
