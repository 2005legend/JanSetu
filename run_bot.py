"""
JanSetu Telegram Bot Runner
Run this script separately to start only the Telegram bot
"""

import asyncio
import signal
import sys
from dotenv import load_dotenv
from loguru import logger

from src.config import settings
from src.database import init_db, db_manager
from src.telegram_bot import TelegramBotService
from src.schemes_data import populate_initial_schemes

# Load environment variables
load_dotenv()

class BotRunner:
    """Standalone Telegram bot runner"""
    
    def __init__(self):
        self.bot_service = None
        self.running = False
    
    async def startup(self):
        """Initialize bot and dependencies"""
        logger.info("🤖 Starting JanSetu Telegram Bot...")
        
        # Initialize database
        await init_db()
        logger.info("✅ Database initialized")
        
        # Populate initial schemes
        await populate_initial_schemes(db_manager)
        logger.info("✅ Government schemes populated")
        
        # Initialize Telegram bot
        self.bot_service = TelegramBotService()
        await self.bot_service.initialize()
        logger.info("✅ Telegram bot started and listening for messages")
        
        self.running = True
    
    async def shutdown(self):
        """Shutdown bot gracefully"""
        logger.info("🛑 Shutting down Telegram bot...")
        self.running = False
        
        if self.bot_service:
            await self.bot_service.shutdown()
        
        logger.info("✅ Bot shutdown complete")
    
    async def run(self):
        """Run the bot"""
        await self.startup()
        
        try:
            # Keep the bot running
            while self.running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("🛑 Received interrupt signal")
        finally:
            await self.shutdown()

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info(f"🛑 Received signal {signum}")
    sys.exit(0)

async def main():
    """Main entry point"""
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create and run bot
    bot_runner = BotRunner()
    
    try:
        await bot_runner.run()
    except Exception as e:
        logger.error(f"❌ Bot runner failed: {str(e)}")
        await bot_runner.shutdown()
        sys.exit(1)

if __name__ == "__main__":
    logger.info("🚀 JanSetu Telegram Bot Runner")
    logger.info("📱 This will run only the Telegram bot service")
    logger.info("🌐 Make sure your FastAPI server is running separately on port 8000")
    logger.info("🔗 Press Ctrl+C to stop")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Fatal error: {str(e)}")
        sys.exit(1)