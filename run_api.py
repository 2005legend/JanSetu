"""
JanSetu API Server Runner
Run this script to start only the FastAPI server without Telegram bot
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
from src.api.routes import router
from src.schemes_data import populate_initial_schemes
from src.database import db_manager

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("🚀 Starting JanSetu API server...")
    
    # Initialize database
    await init_db()
    logger.info("✅ Database initialized")
    
    # Populate initial schemes
    await populate_initial_schemes(db_manager)
    logger.info("✅ Government schemes populated")
    
    logger.info("🌐 API server ready - Telegram bot should be run separately")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down JanSetu API server...")

# Create FastAPI application
app = FastAPI(
    title="JanSetu API",
    description="Voice AI and RPA system for rural Indian government services - API Only",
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
        "message": "JanSetu API - Voice AI for Rural Government Services",
        "status": "running",
        "version": "1.0.0",
        "mode": "API-only (Telegram bot running separately)"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "telegram_bot": "running_separately"
    }

@app.post("/webhook")
async def telegram_webhook(update: dict):
    """Telegram webhook endpoint - requires bot service"""
    logger.warning("⚠️ Webhook called but bot is running separately")
    return {"status": "bot_running_separately"}

if __name__ == "__main__":
    import uvicorn
    
    logger.info("🚀 Starting JanSetu API server (without Telegram bot)...")
    logger.info("🤖 Run 'python run_bot.py' in another terminal for Telegram bot")
    
    uvicorn.run(
        "run_api:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )