#!/usr/bin/env python3
"""
JanSetu startup script for development
"""

import asyncio
import sys
from loguru import logger

from src.config import settings
from src.database import init_db


async def test_setup():
    """Test basic setup"""
    logger.info("🧪 Testing JanSetu setup...")
    
    # Test database initialization
    try:
        await init_db()
        logger.info("✅ Database setup successful")
    except Exception as e:
        logger.error(f"❌ Database setup failed: {e}")
        return False
    
    # Test Gemini API key
    if settings.GEMINI_API_KEY:
        logger.info("✅ Gemini API key configured")
    else:
        logger.warning("⚠️ Gemini API key not configured")
    
    # Test storage directories
    import os
    if os.path.exists(settings.AUDIO_STORAGE_PATH):
        logger.info("✅ Audio storage directory exists")
    else:
        logger.error("❌ Audio storage directory missing")
    
    if os.path.exists(settings.TEMP_STORAGE_PATH):
        logger.info("✅ Temp storage directory exists")
    else:
        logger.error("❌ Temp storage directory missing")
    
    logger.info("🎉 Setup test completed!")
    return True


async def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        await test_setup()
    else:
        # Start the main application
        logger.info("🚀 Starting JanSetu application...")
        import uvicorn
        from main import app
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=settings.DEBUG,
            log_level=settings.LOG_LEVEL.lower()
        )


if __name__ == "__main__":
    asyncio.run(main())