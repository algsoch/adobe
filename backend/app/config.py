import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(Path(__file__).parent.parent / ".env")

class Settings:
    # AI Providers
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    
    # Paths
    RULES_DIR = Path(__file__).parent.parent / "rules"
    DATA_DIR = Path(__file__).parent.parent / "data"
    AUDIT_DIR = Path(__file__).parent.parent / "data" / "audit_logs"
    
    # Cache settings
    CACHE_TTL = 3600
    ENABLE_CACHE = True
    
    # Rate limiting
    RATE_LIMIT_REQUESTS = 100
    RATE_LIMIT_PERIOD = 60
    
    # Compliance thresholds
    CRITICAL_SCORE_THRESHOLD = 60
    WARNING_SCORE_THRESHOLD = 80
    
    # Auto-fix settings
    ENABLE_AUTO_FIX = True
    MAX_AUTO_FIX_ATTEMPTS = 3
    
    def __init__(self):
        self.RULES_DIR.mkdir(parents=True, exist_ok=True)
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    
settings = Settings()
