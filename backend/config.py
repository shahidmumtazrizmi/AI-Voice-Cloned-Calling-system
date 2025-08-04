from pydantic_settings import BaseSettings
from typing import Dict, Any
from functools import lru_cache

class Settings(BaseSettings):
    # Firebase Configuration
    FIREBASE_CREDENTIALS: Dict[str, Any]
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_PHONE_NUMBER: str
    
    # ElevenLabs Configuration
    ELEVENLABS_API_KEY: str
    ELEVENLABS_VOICE_ID: str
    
    # Google Cloud Configuration
    GOOGLE_CLOUD_PROJECT: str
    GOOGLE_APPLICATION_CREDENTIALS: str
    
    # Dialogflow Configuration
    DIALOGFLOW_PROJECT_ID: str
    
    # Application Settings
    APP_NAME: str = "Voice Clone Calling System"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS Settings
    CORS_ORIGINS: list = [
        "http://localhost:3000",  # Next.js development server
        "http://localhost:8000",  # FastAPI development server
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()