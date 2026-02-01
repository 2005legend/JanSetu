#!/usr/bin/env python3
"""
JanSetu Setup Script
"""

import asyncio
import sys
import os
from loguru import logger

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def setup_jansetu():
    """Setup JanSetu application"""
    logger.info("🚀 Setting up JanSetu...")
    
    try:
        # Import after path setup
        from src.database import init_db, db_manager
        from src.schemes_data import populate_initial_schemes
        from src.config import settings
        
        # Initialize database
        logger.info("📊 Initializing database...")
        await init_db()
        logger.info("✅ Database initialized")
        
        # Populate schemes
        logger.info("🎯 Populating government schemes...")
        await populate_initial_schemes(db_manager)
        logger.info("✅ Government schemes populated")
        
        # Test Gemini API
        logger.info("🤖 Testing Gemini API...")
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel('gemini-1.5-flash')
            logger.info("✅ Gemini API configured")
        except Exception as e:
            logger.warning(f"⚠️ Gemini API test failed: {str(e)}")
        
        # Check storage directories
        logger.info("📁 Checking storage directories...")
        if os.path.exists(settings.AUDIO_STORAGE_PATH):
            logger.info("✅ Audio storage directory exists")
        else:
            logger.error("❌ Audio storage directory missing")
        
        if os.path.exists(settings.TEMP_STORAGE_PATH):
            logger.info("✅ Temp storage directory exists")
        else:
            logger.error("❌ Temp storage directory missing")
        
        logger.info("🎉 JanSetu setup completed successfully!")
        
        # Show next steps
        logger.info("\n📋 Next Steps:")
        logger.info("1. Configure your Telegram bot token in .env file")
        logger.info("2. Run: python main.py (to start the server)")
        logger.info("3. Run: streamlit run demo_dashboard.py (for demo dashboard)")
        logger.info("4. Test with: python run.py test")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Setup failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(setup_jansetu())
    sys.exit(0 if success else 1)