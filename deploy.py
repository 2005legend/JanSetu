#!/usr/bin/env python3
"""
JanSetu Deployment Script
Complete deployment and testing
"""

import subprocess
import sys
import os
import asyncio
from loguru import logger

async def deploy_jansetu():
    """Deploy JanSetu application"""
    logger.info("🚀 Starting JanSetu deployment...")
    
    steps = [
        ("📦 Installing dependencies", "pip install -r requirements.txt"),
        ("🔧 Setting up application", "python setup.py"),
        ("🧪 Running tests", "python test_runner.py"),
    ]
    
    for step_name, command in steps:
        logger.info(f"{step_name}...")
        
        try:
            result = subprocess.run(
                command.split(), 
                capture_output=True, 
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode == 0:
                logger.info(f"✅ {step_name} completed successfully")
            else:
                logger.error(f"❌ {step_name} failed")
                logger.error(f"Error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error(f"⏰ {step_name} timed out")
            return False
        except Exception as e:
            logger.error(f"❌ {step_name} error: {str(e)}")
            return False
    
    # Final deployment summary
    logger.info("\n🎉 JanSetu deployment completed successfully!")
    
    logger.info("\n📋 Deployment Summary:")
    logger.info("✅ Dependencies installed")
    logger.info("✅ Database initialized")
    logger.info("✅ Government schemes populated")
    logger.info("✅ Tests passed")
    
    logger.info("\n🚀 Ready to launch:")
    logger.info("1. Configure Telegram bot token in .env")
    logger.info("2. Start server: python main.py")
    logger.info("3. Open dashboard: streamlit run demo_dashboard.py")
    
    logger.info("\n📱 Telegram Bot Setup:")
    logger.info("1. Message @BotFather on Telegram")
    logger.info("2. Create new bot with /newbot")
    logger.info("3. Copy token to .env file")
    logger.info("4. Set webhook or use polling")
    
    logger.info("\n🎯 Test the system:")
    logger.info("1. Send voice message to your bot")
    logger.info("2. Describe your problem in Hindi/English")
    logger.info("3. Confirm extracted information")
    logger.info("4. Watch automated form filling")
    
    return True

def check_prerequisites():
    """Check system prerequisites"""
    logger.info("🔍 Checking prerequisites...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        logger.error("❌ Python 3.8+ required")
        return False
    
    logger.info(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Check pip
    try:
        subprocess.run(["pip", "--version"], capture_output=True, check=True)
        logger.info("✅ pip available")
    except:
        logger.error("❌ pip not available")
        return False
    
    # Check ffmpeg (optional)
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        logger.info("✅ ffmpeg available")
    except:
        logger.warning("⚠️ ffmpeg not found (optional for audio conversion)")
    
    return True

def main():
    """Main deployment function"""
    logger.info("🇮🇳 JanSetu - Voice AI for Rural Government Services")
    logger.info("=" * 60)
    
    if not check_prerequisites():
        logger.error("❌ Prerequisites check failed")
        sys.exit(1)
    
    success = asyncio.run(deploy_jansetu())
    
    if success:
        logger.info("\n🎊 Deployment successful! JanSetu is ready to serve rural India!")
    else:
        logger.error("\n💥 Deployment failed! Check logs above.")
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()