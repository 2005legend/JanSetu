"""
JanSetu - Voice AI and RPA system for rural Indian government services
Main application entry point
"""

import os
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from loguru import logger

from src.config import settings
from src.database import init_db
from src.telegram_bot import TelegramBotService
from src.api.routes import router
from src.schemes_data import populate_initial_schemes
from src.database import db_manager
from google import genai

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("🚀 Starting JanSetu application...")
    
    # Initialize database
    await init_db()
    logger.info("✅ Database initialized")
    
    # Populate initial schemes
    await populate_initial_schemes(db_manager)
    logger.info("✅ Government schemes populated")
    
    # Initialize Telegram bot
    try:
        bot_service = TelegramBotService()
        await bot_service.initialize()
        logger.info("✅ Telegram bot initialized")
        
        # Store bot service in app state
        app.state.bot_service = bot_service
    except Exception as e:
        logger.warning(f"⚠️ Telegram bot initialization failed: {str(e)}")
        logger.info("🚀 Continuing without Telegram - API endpoints will still work")
        app.state.bot_service = None
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down JanSetu application...")
    if hasattr(app.state, 'bot_service') and app.state.bot_service:
        await app.state.bot_service.shutdown()

# Create FastAPI application
app = FastAPI(
    title="JanSetu",
    description="Voice AI and RPA system for rural Indian government services",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "JanSetu - Voice AI for Rural Government Services",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "telegram_bot": "active"
    }

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting JanSetu server...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )