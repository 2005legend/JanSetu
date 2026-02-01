"""
Telegram Bot Service for JanSetu
"""

import os
import json
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from loguru import logger

from src.config import settings
from src.database import db_manager
from src.models import TelegramMessage, ConversationState
from src.orchestrator import orchestrator
from src.utils import generate_session_id


class TelegramBotService:
    """Telegram bot service for handling voice messages and conversations"""
    
    def __init__(self):
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.application: Optional[Application] = None
        self.bot: Optional[Bot] = None
        
    async def initialize(self):
        """Initialize the Telegram bot"""
        if not self.bot_token or self.bot_token == "your_telegram_bot_token_here":
            logger.warning("⚠️ Telegram bot token not configured. Bot will not start.")
            return
            
        try:
            # Create application
            self.application = Application.builder().token(self.bot_token).build()
            self.bot = self.application.bot
            
            # Add handlers
            self.application.add_handler(CommandHandler("start", self.start_command))
            self.application.add_handler(CommandHandler("help", self.help_command))
            self.application.add_handler(CommandHandler("status", self.status_command))
            self.application.add_handler(MessageHandler(filters.VOICE, self.handle_voice_message))
            self.application.add_handler(MessageHandler(filters.PHOTO, self.handle_photo_message))
            self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text_message))
            
            # Start polling (for development) with timeout handling
            await self.application.initialize()
            await self.application.start()
            
            # Try to start polling with timeout
            try:
                await asyncio.wait_for(self.application.updater.start_polling(), timeout=10.0)
                logger.info("✅ Telegram bot initialized and started polling")
            except asyncio.TimeoutError:
                logger.warning("⚠️ Telegram polling start timed out, but bot is configured")
                logger.info("✅ Telegram bot initialized (polling may start later)")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Telegram bot: {str(e)}")
            logger.warning("⚠️ Continuing without Telegram bot - server will still work for API calls")
            # Don't raise the exception - let the server start anyway
    
    async def shutdown(self):
        """Shutdown the Telegram bot"""
        if self.application:
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
            logger.info("🛑 Telegram bot shutdown complete")
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        # Create or get user
        db_user = await db_manager.get_or_create_user(
            telegram_id=str(user.id),
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name
        )
        
        # Log audit trail
        await db_manager.log_audit_trail(
            user_id=db_user['id'],
            action="start_command",
            details=json.dumps({"chat_id": chat_id, "username": user.username})
        )
        
        welcome_message = """
🙏 नमस्ते! JanSetu में आपका स्वागत है!

मैं आपकी सरकारी सेवाओं में मदद करने के लिए यहाँ हूँ।

📋 आप मुझे भेज सकते हैं:
🎤 आवाज़ संदेश - अपनी समस्या बताएं
📝 टेक्स्ट संदेश - अपना नाम, आधार नंबर लिखें
📷 फोटो - पासपोर्ट साइज फोटो भेजें

🎯 मुझे चाहिए:
• आपका नाम
• आधार नंबर (12 अंक)
• समस्या/योजना का नाम
• पासपोर्ट साइज फोटो

---

🙏 Welcome to JanSetu!

I'm here to help you with government services.

📋 You can send me:
🎤 Voice message - Describe your problem
📝 Text message - Type your name, Aadhaar number
📷 Photo - Send passport size photo

🎯 I need:
• Your name
• Aadhaar number (12 digits)
• Problem/scheme name
• Passport size photo

Type /help for more information.
        """
        
        await update.message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_message = """
🆘 JanSetu सहायता / Help

📋 उपलब्ध सेवाएं / Available Services:
• PM-KISAN (किसान आय सहायता)
• फसल बीमा योजना (Crop Insurance)
• आयुष्मान भारत (Health Insurance)
• किसान पेंशन योजना (Farmer Pension)
• आपदा राहत (Disaster Relief)

🎤 कैसे उपयोग करें / How to Use:
1. आवाज़ संदेश भेजें / Send voice message
2. अपनी जानकारी बताएं / Share your details
3. पुष्टि करें / Confirm information
4. फॉर्म स्वचालित रूप से भरा जाएगा / Form will be filled automatically

📞 Commands:
/start - शुरुआत करें / Start
/help - सहायता / Help  
/status - स्थिति देखें / Check status

🔒 आपकी जानकारी सुरक्षित है / Your information is secure
        """
        
        await update.message.reply_text(help_message)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        user = update.effective_user
        
        # Get user from database
        db_user = await db_manager.get_user_by_telegram_id(str(user.id))
        if not db_user:
            await update.message.reply_text("कृपया पहले /start कमांड का उपयोग करें।\nPlease use /start command first.")
            return
        
        # Get user stats
        stats = await db_manager.get_user_stats(db_user['id'])
        
        # Get active session
        active_session = await db_manager.get_active_session_by_user(db_user['id'])
        
        status_message = f"""
📊 आपकी स्थिति / Your Status

👤 उपयोगकर्ता: {db_user.get('first_name', 'Unknown')}
📱 टेलीग्राम ID: {user.id}

📈 आंकड़े / Statistics:
• कुल सत्र / Total Sessions: {stats['session_count']}
• सफल आवेदन / Successful Applications: {stats['success_count']}
• अंतिम गतिविधि / Last Activity: {stats.get('last_activity', 'N/A')}

🔄 वर्तमान स्थिति / Current Status:
"""
        
        if active_session:
            state_hindi = {
                'idle': 'निष्क्रिय',
                'intent_recognition': 'समझ रहा हूँ',
                'data_collection': 'जानकारी एकत्र कर रहा हूँ',
                'confirmation_pending': 'पुष्टि की प्रतीक्षा',
                'processing': 'प्रक्रिया में',
                'completed': 'पूर्ण',
                'failed': 'असफल'
            }
            
            status_message += f"• स्थिति: {state_hindi.get(active_session['conversation_state'], active_session['conversation_state'])}\n"
            if active_session.get('current_intent'):
                status_message += f"• योजना: {active_session['current_intent']}\n"
        else:
            status_message += "• कोई सक्रिय सत्र नहीं / No active session\n"
        
        status_message += "\n🎤 नया आवाज़ संदेश भेजें / Send new voice message to start"
        
        await update.message.reply_text(status_message)
    
    async def handle_voice_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle voice messages"""
        try:
            user = update.effective_user
            voice = update.message.voice
            chat_id = update.effective_chat.id
            
            logger.info(f"🎤 Received voice message from user {user.id}")
            
            # Get or create user
            db_user = await db_manager.get_or_create_user(
                telegram_id=str(user.id),
                username=user.username,
                first_name=user.first_name,
                last_name=user.last_name
            )
            
            # Send processing message
            processing_msg = await update.message.reply_text(
                "🎤 आपका आवाज़ संदेश मिल गया! प्रक्रिया कर रहा हूँ...\n"
                "🎤 Voice message received! Processing..."
            )
            
            # Download voice file
            voice_file = await context.bot.get_file(voice.file_id)
            audio_filename = f"voice_{user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.oga"
            audio_path = os.path.join(settings.AUDIO_STORAGE_PATH, audio_filename)
            
            await voice_file.download_to_drive(audio_path)
            logger.info(f"📁 Voice file saved: {audio_path}")
            
            # Create or get session
            session_id = generate_session_id(str(user.id))
            await db_manager.create_session(db_user['id'], session_id)
            
            # Update session state
            await db_manager.update_session_state(
                session_id=session_id,
                state=ConversationState.INTENT_RECOGNITION.value
            )
            
            # Log audit trail
            await db_manager.log_audit_trail(
                user_id=db_user['id'],
                session_id=session_id,
                action="voice_message_received",
                details=json.dumps({
                    "file_id": voice.file_id,
                    "duration": voice.duration,
                    "file_size": voice.file_size,
                    "audio_path": audio_path
                })
            )
            
            # Process with orchestrator
            result = await orchestrator.process_voice_message(
                user_id=db_user['id'],
                session_id=session_id,
                audio_path=audio_path,
                telegram_chat_id=str(chat_id)
            )
            
            # Update processing message based on result
            if result["status"] == "confirmation_required":
                await processing_msg.edit_text(result["message"])
            elif result["status"] == "clarification_needed":
                await processing_msg.edit_text(result["message"])
            else:
                await processing_msg.edit_text(
                    "❌ प्रक्रिया में समस्या हुई। कृपया पुनः प्रयास करें।\n"
                    "❌ Processing failed. Please try again."
                )
            
            # Store message info for next processing step
            context.user_data['last_audio_path'] = audio_path
            context.user_data['session_id'] = session_id
            context.user_data['user_id'] = db_user['id']
            
        except Exception as e:
            logger.error(f"❌ Error handling voice message: {str(e)}")
            await update.message.reply_text(
                "❌ आवाज़ संदेश प्रक्रिया में त्रुटि हुई। कृपया पुनः प्रयास करें।\n"
                "❌ Error processing voice message. Please try again."
            )
    
    async def handle_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages - extract data and process"""
        try:
            user = update.effective_user
            text = update.message.text.strip()
            text_lower = text.lower()
            
            # Get user
            db_user = await db_manager.get_user_by_telegram_id(str(user.id))
            if not db_user:
                await update.message.reply_text(
                    "कृपया पहले /start कमांड का उपयोग करें।\n"
                    "Please use /start command first."
                )
                return
            
            # Get active session
            active_session = await db_manager.get_active_session_by_user(db_user['id'])
            
            # Handle confirmation responses if awaiting confirmation
            if active_session and active_session['conversation_state'] == ConversationState.CONFIRMATION_PENDING.value:
                if text_lower in ['हाँ', 'हां', 'yes', 'y', 'ok', 'okay', 'सही', 'ठीक']:
                    await self.handle_confirmation_yes(update, context, active_session)
                    return
                elif text_lower in ['नहीं', 'नही', 'no', 'n', 'गलत', 'wrong']:
                    await self.handle_confirmation_no(update, context, active_session)
                    return
            
            # Process text to extract data
            logger.info(f"📝 Received text message from user {user.id}: {text[:100]}...")
            
            # Send processing message
            processing_msg = await update.message.reply_text(
                "📝 टेक्स्ट प्राप्त! प्रक्रिया कर रहा हूँ...\n"
                "📝 Text received! Processing..."
            )
            
            # Create or get session
            session_id = generate_session_id(str(user.id))
            await db_manager.create_session(db_user['id'], session_id)
            
            # Update session state
            await db_manager.update_session_state(
                session_id=session_id,
                state=ConversationState.DATA_COLLECTION.value
            )
            
            # Log audit trail
            await db_manager.log_audit_trail(
                user_id=db_user['id'],
                session_id=session_id,
                action="text_message_received",
                details=json.dumps({"text": text[:500]})
            )
            
            # Process with orchestrator
            result = await orchestrator.process_text_message(
                user_id=db_user['id'],
                session_id=session_id,
                text=text,
                telegram_chat_id=str(update.effective_chat.id)
            )
            
            # Update processing message based on result
            await processing_msg.edit_text(result["message"])
            
            # Store session info
            context.user_data['session_id'] = session_id
            context.user_data['user_id'] = db_user['id']
                
        except Exception as e:
            logger.error(f"❌ Error handling text message: {str(e)}")
            await update.message.reply_text(
                "❌ संदेश प्रक्रिया में त्रुटि हुई।\n"
                "❌ Error processing message."
            )
    
    async def handle_photo_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle photo messages - save passport photos for form submission"""
        try:
            user = update.effective_user
            photo = update.message.photo[-1]  # Get highest resolution photo
            chat_id = update.effective_chat.id
            
            logger.info(f"📷 Received photo from user {user.id}")
            
            # Get or create user
            db_user = await db_manager.get_or_create_user(
                telegram_id=str(user.id),
                username=user.username,
                first_name=user.first_name,
                last_name=user.last_name
            )
            
            # Send processing message
            processing_msg = await update.message.reply_text(
                "📷 फोटो प्राप्त! प्रक्रिया कर रहा हूँ...\n"
                "📷 Photo received! Processing..."
            )
            
            # Download photo file
            photo_file = await context.bot.get_file(photo.file_id)
            photo_filename = f"photo_{user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            photo_path = os.path.join(settings.TEMP_STORAGE_PATH, photo_filename)
            
            await photo_file.download_to_drive(photo_path)
            logger.info(f"📁 Photo saved: {photo_path}")
            
            # Get or create session
            active_session = await db_manager.get_active_session_by_user(db_user['id'])
            
            if active_session:
                session_id = active_session['session_id']
            else:
                session_id = generate_session_id(str(user.id))
                await db_manager.create_session(db_user['id'], session_id)
            
            # Log audit trail
            await db_manager.log_audit_trail(
                user_id=db_user['id'],
                session_id=session_id,
                action="photo_received",
                details=json.dumps({
                    "file_id": photo.file_id,
                    "width": photo.width,
                    "height": photo.height,
                    "photo_path": photo_path
                })
            )
            
            # Process photo with orchestrator
            result = await orchestrator.process_photo(
                user_id=db_user['id'],
                session_id=session_id,
                photo_path=photo_path,
                telegram_chat_id=str(chat_id)
            )
            
            # Update processing message
            await processing_msg.edit_text(result["message"])
            
            # Store session info
            context.user_data['session_id'] = session_id
            context.user_data['user_id'] = db_user['id']
            context.user_data['photo_path'] = photo_path
            
        except Exception as e:
            logger.error(f"❌ Error handling photo message: {str(e)}")
            await update.message.reply_text(
                "❌ फोटो प्रक्रिया में त्रुटि हुई। कृपया पुनः प्रयास करें।\n"
                "❌ Error processing photo. Please try again."
            )
    
    async def handle_confirmation_yes(self, update: Update, context: ContextTypes.DEFAULT_TYPE, session: Dict[str, Any]):
        """Handle confirmation yes response"""
        try:
            user = update.effective_user
            db_user = await db_manager.get_user_by_telegram_id(str(user.id))
            
            # Process confirmation with orchestrator
            result = await orchestrator.process_confirmation(
                user_id=db_user['id'],
                session_id=session['session_id'],
                confirmed=True,
                telegram_chat_id=str(update.effective_chat.id)
            )
            
            await update.message.reply_text(result["message"])
            
            logger.info(f"✅ User confirmed information for session {session['session_id']}")
            
        except Exception as e:
            logger.error(f"❌ Error handling confirmation yes: {str(e)}")
            await update.message.reply_text(
                "❌ पुष्टि प्रक्रिया में त्रुटि हुई।\n❌ Error in confirmation process."
            )
    
    async def handle_confirmation_no(self, update: Update, context: ContextTypes.DEFAULT_TYPE, session: Dict[str, Any]):
        """Handle confirmation no response"""
        try:
            user = update.effective_user
            db_user = await db_manager.get_user_by_telegram_id(str(user.id))
            
            # Process confirmation with orchestrator
            result = await orchestrator.process_confirmation(
                user_id=db_user['id'],
                session_id=session['session_id'],
                confirmed=False,
                telegram_chat_id=str(update.effective_chat.id)
            )
            
            await update.message.reply_text(result["message"])
            
            logger.info(f"❌ User rejected information for session {session['session_id']}")
            
        except Exception as e:
            logger.error(f"❌ Error handling confirmation no: {str(e)}")
            await update.message.reply_text(
                "❌ पुष्टि प्रक्रिया में त्रुटि हुई।\n❌ Error in confirmation process."
            )
    
    async def send_message(self, chat_id: str, message: str):
        """Send message to user"""
        try:
            if self.bot:
                await self.bot.send_message(chat_id=chat_id, text=message)
                logger.info(f"📤 Message sent to {chat_id}")
            else:
                logger.warning("⚠️ Bot not initialized, cannot send message")
        except Exception as e:
            logger.error(f"❌ Error sending message: {str(e)}")
    
    async def process_update(self, update_data: Dict[str, Any]):
        """Process webhook update"""
        try:
            if self.application:
                update = Update.de_json(update_data, self.bot)
                await self.application.process_update(update)
            else:
                logger.warning("⚠️ Application not initialized, cannot process update")
        except Exception as e:
            logger.error(f"❌ Error processing update: {str(e)}")