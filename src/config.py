"""
Configuration settings for JanSetu application
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN: str = Field(..., description="Telegram bot token")
    TELEGRAM_WEBHOOK_URL: Optional[str] = Field(None, description="Telegram webhook URL")
    
    # Google Gemini API (legacy, kept for reference)
    GEMINI_API_KEY: str = Field(default="", description="Google Gemini API key (deprecated)")
    
    # AssemblyAI API
    ASSEMBLYAI_API_KEY: str = Field(..., description="AssemblyAI API key for audio transcription")
    
    # Database
    DATABASE_URL: str = Field(default="sqlite:///./jansetu.db", description="Database URL")
    
    # Application Settings
    DEBUG: bool = Field(default=True, description="Debug mode")
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    
    # RPA Settings
    SELENIUM_HEADLESS: bool = Field(default=True, description="Run Selenium in headless mode")
    CAPTCHA_SOLVER_TIMEOUT: int = Field(default=30, description="CAPTCHA solver timeout in seconds")
    
    # File Storage
    AUDIO_STORAGE_PATH: str = Field(default="./storage/audio", description="Audio files storage path")
    TEMP_STORAGE_PATH: str = Field(default="./storage/temp", description="Temporary files storage path")
    
    # API Settings
    MAX_AUDIO_SIZE_MB: int = Field(default=20, description="Maximum audio file size in MB")
    MAX_PROCESSING_TIME: int = Field(default=300, description="Maximum processing time in seconds")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create storage directories
        os.makedirs(self.AUDIO_STORAGE_PATH, exist_ok=True)
        os.makedirs(self.TEMP_STORAGE_PATH, exist_ok=True)


# Global settings instance
settings = Settings()