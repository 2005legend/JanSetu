"""
Main orchestrator for JanSetu
Coordinates between Telegram, Gemini, and RPA services
"""

import json
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

from loguru import logger

from src.config import settings
from src.database import db_manager
from src.models import ConversationState, GeminiRequest, RPARequest, ExtractedData, RPAResponse
from src.gemini import GeminiService
from src.gemini import GeminiService
from src.rpa import RPAService
from src.utils import create_confirmation_message, get_scheme_suggestions


class JanSetuOrchestrator:
    """Main orchestrator for JanSetu voice AI and RPA system"""
    
    def __init__(self):
        self.gemini_service = GeminiService()
        self.rpa_service = RPAService()
    
    async def process_voice_message(self, user_id: int, session_id: str, 
                                   audio_path: str, telegram_chat_id: str) -> Dict[str, Any]:
        """Process voice message through the complete pipeline"""
        try:
            logger.info(f"🎯 Starting voice message processing for user {user_id}")
            
            # Get current session to retrieve previously collected data
            current_session = await db_manager.get_session_by_id(session_id)
            previous_data = {}
            if current_session and current_session.get('collected_data'):
                # Handle nested extracted_data if present (from previous partial saves)
                data = current_session.get('collected_data', {})
                if 'extracted_data' in data:
                    previous_data = data['extracted_data']
                else:
                    previous_data = data

            # Step 1: Process audio with Gemini
            logger.info("🤖 Step 1: Processing audio with Gemini AI...")
            
            gemini_request = GeminiRequest(
                audio_file_path=audio_path,
                language_hint="hindi"
            )
            
            gemini_response = await self.gemini_service.process_audio(gemini_request)
            
            # Merge new data with previous data
            new_data = gemini_response.extracted_data.dict()
            merged_data_dict = previous_data.copy()
            
            for key, value in new_data.items():
                # Only overwrite if new value is not None and not empty
                if value:
                    merged_data_dict[key] = value
            
            # Create ExtractedData object from merged data
            merged_extracted_data = ExtractedData(**merged_data_dict)
            
            # Update the gemini response with merged data for downstream usage
            gemini_response.extracted_data = merged_extracted_data
            
            # Save extracted data to database (log the raw new extraction)
            await db_manager.save_extracted_data(
                session_id=session_id,
                user_id=user_id,
                audio_file_path=audio_path,
                extracted_json=json.dumps(new_data),
                confidence_score=gemini_response.confidence,
                processing_time=gemini_response.processing_time,
                gemini_response=gemini_response.raw_response
            )
            
            # Log audit trail
            await db_manager.log_audit_trail(
                user_id=user_id,
                session_id=session_id,
                action="gemini_processing_completed",
                details=json.dumps({
                    "confidence": gemini_response.confidence,
                    "processing_time": gemini_response.processing_time,
                    "extracted_fields": list(new_data.keys()),
                    "merged_fields": list(merged_data_dict.keys())
                })
            )
            
            # Step 2: Validate and enhance extracted data
            logger.info("✅ Step 2: Validating extracted data...")
            
            validation_results = self.gemini_service.validate_extracted_data(merged_extracted_data)
            
            if not validation_results["overall_valid"]:
                logger.warning("⚠️ Extracted data validation failed")
                
                # Construct specific missing fields message
                missing_msg_parts = []
                if not validation_results["name_valid"]:
                    missing_msg_parts.append("नाम (Name)")
                if not validation_results["aadhaar_valid"]:
                    missing_msg_parts.append("आधार नंबर (Aadhaar Number)")
                if not validation_results["problem_valid"]:
                    missing_msg_parts.append("समस्या (Problem)")
                
                missing_str = ", ".join(missing_msg_parts)
                
                response_msg = f"धन्यवाद {merged_extracted_data.name or ''}! \n\nमुझे अभी भी कुछ जानकारी चाहिए:\n• {missing_str}\n\nकृपया बोलकर बताएं।"
                eng_msg = f"Thanks {merged_extracted_data.name or ''}! \n\nI still need some details:\n• {missing_str}\n\nPlease analyze and tell me."

                # Update session state to data collection with MERGED data
                await db_manager.update_session_state(
                    session_id=session_id,
                    state=ConversationState.DATA_COLLECTION.value,
                    collected_data=json.dumps({"extracted_data": merged_data_dict})
                )
                
                return {
                    "status": "clarification_needed",
                    "message": f"{response_msg}\n\n{eng_msg}",
                    "missing_fields": [field for field, valid in validation_results.items() if not valid and field != "overall_valid"],
                    "confidence": gemini_response.confidence
                }
            
            # Step 3: Suggest schemes
            logger.info("🎯 Step 3: Suggesting government schemes...")
            
            scheme_suggestions = self.gemini_service.suggest_schemes(merged_extracted_data.problem or "")
            
            # Select best scheme (highest relevance)
            selected_scheme = scheme_suggestions[0] if scheme_suggestions else {
                "scheme_id": "pm_kisan", 
                "name": "PM-KISAN", 
                "relevance": 0.5
            }
            
            # Update session with extracted data and selected scheme
            session_data = {
                "extracted_data": merged_extracted_data.dict(),
                "selected_scheme": selected_scheme,
                "scheme_suggestions": scheme_suggestions,
                "validation_results": validation_results
            }
            
            await db_manager.update_session_state(
                session_id=session_id,
                state=ConversationState.CONFIRMATION_PENDING.value,
                intent=merged_extracted_data.problem,
                scheme_id=selected_scheme["scheme_id"],
                collected_data=json.dumps(session_data)
            )
            
            # Step 4: Create confirmation message
            logger.info("📝 Step 4: Creating confirmation message...")
            
            confirmation_message = create_confirmation_message(
                merged_extracted_data.dict(),
                language="hindi"
            )
            
            # Add scheme suggestion to confirmation
            confirmation_message += f"\n\n🎯 सुझाई गई योजना / Suggested Scheme:\n{selected_scheme['name']}"
            
            if len(scheme_suggestions) > 1:
                confirmation_message += f"\n\n📋 अन्य विकल्प / Other options:"
                for i, scheme in enumerate(scheme_suggestions[1:3], 1):
                    confirmation_message += f"\n{i+1}. {scheme['name']}"
            
            logger.info("✅ Voice message processing completed successfully")
            
            return {
                "status": "confirmation_required",
                "message": confirmation_message,
                "extracted_data": merged_extracted_data.dict(),
                "selected_scheme": selected_scheme,
                "confidence": gemini_response.confidence,
                "processing_time": gemini_response.processing_time
            }
            
        except Exception as e:
            logger.error(f"❌ Voice message processing failed: {str(e)}")
            
            # Update session state to failed
            await db_manager.update_session_state(
                session_id=session_id,
                state=ConversationState.FAILED.value
            )
            
            return {
                "status": "error",
                "message": "आवाज़ संदेश प्रक्रिया में त्रुटि हुई। कृपया पुनः प्रयास करें।\nError processing voice message. Please try again.",
                "error": str(e)
            }
    
    async def process_text_message(self, user_id: int, session_id: str,
                                   text: str, telegram_chat_id: str) -> Dict[str, Any]:
        """Process text message to extract data"""
        try:
            logger.info(f"📝 Processing text message for user {user_id}")
            
            # Get current session to retrieve previously collected data
            current_session = await db_manager.get_session_by_id(session_id)
            previous_data = {}
            if current_session and current_session.get('collected_data'):
                data = current_session.get('collected_data', {})
                if isinstance(data, str):
                    data = json.loads(data)
                if 'extracted_data' in data:
                    previous_data = data['extracted_data']
                else:
                    previous_data = data
            
            # Parse text to extract data
            extracted_data = self._parse_text_for_data(text)
            
            # Merge with previous data
            merged_data_dict = previous_data.copy()
            for key, value in extracted_data.items():
                if value:
                    merged_data_dict[key] = value
            
            # Create ExtractedData object
            merged_extracted_data = ExtractedData(**merged_data_dict)
            
            # Validate data
            validation_results = self.gemini_service.validate_extracted_data(merged_extracted_data)
            
            # Check for missing photo
            photo_missing = not merged_data_dict.get('passport_photo')
            
            if not validation_results["overall_valid"] or photo_missing:
                missing_msg_parts = []
                if not validation_results["name_valid"]:
                    missing_msg_parts.append("नाम (Name)")
                if not validation_results["aadhaar_valid"]:
                    missing_msg_parts.append("आधार नंबर (Aadhaar Number)")
                if not validation_results["problem_valid"]:
                    missing_msg_parts.append("समस्या (Problem)")
                if photo_missing:
                    missing_msg_parts.append("📷 पासपोर्ट साइज फोटो (Passport Photo)")
                
                missing_str = "\n• ".join(missing_msg_parts)
                
                response_msg = f"✅ जानकारी प्राप्त हुई!\n\n"
                if merged_extracted_data.name:
                    response_msg += f"👤 नाम: {merged_extracted_data.name}\n"
                if merged_extracted_data.aadhaar:
                    response_msg += f"🔢 आधार: {merged_extracted_data.aadhaar}\n"
                if merged_extracted_data.phone:
                    response_msg += f"📱 फोन: {merged_extracted_data.phone}\n"
                
                response_msg += f"\n⚠️ अभी भी चाहिए:\n• {missing_str}\n\nकृपया बाकी जानकारी भेजें।"
                
                # Update session
                await db_manager.update_session_state(
                    session_id=session_id,
                    state=ConversationState.DATA_COLLECTION.value,
                    collected_data=json.dumps({"extracted_data": merged_data_dict})
                )
                
                return {
                    "status": "clarification_needed",
                    "message": response_msg,
                    "missing_fields": [f for f, v in validation_results.items() if not v and f != "overall_valid"]
                }
            
            # All data collected, proceed to confirmation
            scheme_suggestions = self.gemini_service.suggest_schemes(merged_extracted_data.problem or "")
            selected_scheme = scheme_suggestions[0] if scheme_suggestions else {"scheme_id": "pm_kisan", "name": "PM-KISAN", "relevance": 0.5}
            
            session_data = {
                "extracted_data": merged_extracted_data.dict(),
                "selected_scheme": selected_scheme,
                "validation_results": validation_results
            }
            
            await db_manager.update_session_state(
                session_id=session_id,
                state=ConversationState.CONFIRMATION_PENDING.value,
                collected_data=json.dumps(session_data)
            )
            
            from src.utils import create_confirmation_message
            confirmation_message = create_confirmation_message(merged_extracted_data.dict(), language="hindi")
            confirmation_message += f"\n\n🎯 सुझाई गई योजना: {selected_scheme['name']}"
            confirmation_message += "\n\nक्या यह जानकारी सही है? (हाँ/नहीं)"
            
            return {
                "status": "confirmation_required",
                "message": confirmation_message,
                "extracted_data": merged_extracted_data.dict()
            }
            
        except Exception as e:
            logger.error(f"❌ Text message processing failed: {str(e)}")
            return {
                "status": "error",
                "message": "टेक्स्ट प्रक्रिया में त्रुटि हुई।\nError processing text.",
                "error": str(e)
            }
    
    def _parse_text_for_data(self, text: str) -> Dict[str, Any]:
        """Parse text message to extract structured data"""
        import re
        
        data = {}
        text_lower = text.lower()
        
        # Extract name
        name_patterns = [
            r'(?:mera\s+naam|my\s+name\s+is|naam|name)\s*[:\-]?\s*([a-zA-Z\s]+?)(?:hai|is|aadhar|aadhaar|phone|mobile|,|$)',
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})',  # Capitalized name at start
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                if 2 <= len(name) <= 50 and not name.isdigit():
                    data['name'] = name.title()
                    break
        
        # Extract Aadhaar
        aadhaar_match = re.search(r'\b(\d{4}[\s\-]?\d{4}[\s\-]?\d{4})\b', text)
        if aadhaar_match:
            aadhaar = re.sub(r'[\s\-]', '', aadhaar_match.group(1))
            if len(aadhaar) == 12:
                data['aadhaar'] = aadhaar
        
        # Extract phone
        phone_match = re.search(r'\b(?:\+?91[\s\-]?)?([6-9]\d{9})\b', text)
        if phone_match:
            data['phone'] = phone_match.group(1)
        
        # Extract problem (the main descriptive text)
        problem_keywords = ['problem', 'samasya', 'help', 'madad', 'chahiye', 'apply', 'scheme', 'yojana']
        if any(kw in text_lower for kw in problem_keywords):
            data['problem'] = text.strip()
        
        return data
    
    async def process_photo(self, user_id: int, session_id: str,
                           photo_path: str, telegram_chat_id: str) -> Dict[str, Any]:
        """Process photo upload for passport photo"""
        try:
            logger.info(f"📷 Processing photo for user {user_id}")
            
            # Get current session
            current_session = await db_manager.get_session_by_id(session_id)
            previous_data = {}
            if current_session and current_session.get('collected_data'):
                data = current_session.get('collected_data', {})
                if isinstance(data, str):
                    data = json.loads(data)
                if 'extracted_data' in data:
                    previous_data = data['extracted_data']
                else:
                    previous_data = data
            
            # Add photo to data
            previous_data['passport_photo'] = photo_path
            
            # Create ExtractedData object
            merged_extracted_data = ExtractedData(**previous_data)
            
            # Validate data
            validation_results = self.gemini_service.validate_extracted_data(merged_extracted_data)
            
            if not validation_results["overall_valid"]:
                missing_msg_parts = []
                if not validation_results["name_valid"]:
                    missing_msg_parts.append("नाम (Name)")
                if not validation_results["aadhaar_valid"]:
                    missing_msg_parts.append("आधार नंबर (Aadhaar Number)")
                if not validation_results["problem_valid"]:
                    missing_msg_parts.append("समस्या (Problem)")
                
                missing_str = "\n• ".join(missing_msg_parts)
                
                response_msg = f"✅ फोटो प्राप्त हो गई!\n📷 Photo saved successfully!\n\n"
                response_msg += f"⚠️ अभी भी चाहिए:\n• {missing_str}\n\nकृपया बाकी जानकारी भेजें।"
                
                await db_manager.update_session_state(
                    session_id=session_id,
                    state=ConversationState.DATA_COLLECTION.value,
                    collected_data=json.dumps({"extracted_data": previous_data})
                )
                
                return {
                    "status": "photo_saved",
                    "message": response_msg
                }
            
            # All data collected
            scheme_suggestions = self.gemini_service.suggest_schemes(merged_extracted_data.problem or "")
            selected_scheme = scheme_suggestions[0] if scheme_suggestions else {"scheme_id": "pm_kisan", "name": "PM-KISAN", "relevance": 0.5}
            
            session_data = {
                "extracted_data": previous_data,
                "selected_scheme": selected_scheme
            }
            
            await db_manager.update_session_state(
                session_id=session_id,
                state=ConversationState.CONFIRMATION_PENDING.value,
                collected_data=json.dumps(session_data)
            )
            
            from src.utils import create_confirmation_message
            confirmation_message = "✅ फोटो प्राप्त हो गई!\n📷 Photo saved!\n\n"
            confirmation_message += create_confirmation_message(previous_data, language="hindi")
            confirmation_message += f"\n\n🎯 सुझाई गई योजना: {selected_scheme['name']}"
            confirmation_message += "\n\nक्या यह जानकारी सही है? (हाँ/नहीं)"
            
            return {
                "status": "confirmation_required",
                "message": confirmation_message,
                "extracted_data": previous_data
            }
            
        except Exception as e:
            logger.error(f"❌ Photo processing failed: {str(e)}")
            return {
                "status": "error",
                "message": "फोटो प्रक्रिया में त्रुटि हुई।\nError processing photo.",
                "error": str(e)
            }
    
    async def process_confirmation(self, user_id: int, session_id: str, 
                                  confirmed: bool, telegram_chat_id: str) -> Dict[str, Any]:
        """Process user confirmation and trigger RPA if confirmed"""
        try:
            logger.info(f"🎯 Processing confirmation for session {session_id}: {confirmed}")
            
            # Get session data
            session = await db_manager.get_session_by_id(session_id)
            if not session:
                raise Exception("Session not found")
            
            if not confirmed:
                # User rejected, reset session
                await db_manager.update_session_state(
                    session_id=session_id,
                    state=ConversationState.IDLE.value,
                    collected_data=None
                )
                
                return {
                    "status": "rejected",
                    "message": "🔄 कोई बात नहीं! कृपया फिर से आवाज़ संदेश भेजें।\n🔄 No problem! Please send voice message again."
                }
            
            # User confirmed, start RPA automation
            logger.info("🤖 Starting RPA automation...")
            
            # Update session state to processing
            await db_manager.update_session_state(
                session_id=session_id,
                state=ConversationState.PROCESSING.value
            )
            
            # Extract data from session
            collected_data = session.get('collected_data', {})
            if isinstance(collected_data, str):
                collected_data = json.loads(collected_data)
            
            extracted_data = collected_data.get('extracted_data', {})
            selected_scheme = collected_data.get('selected_scheme', {})
            
            # Prepare RPA request
            rpa_request = RPARequest(
                scheme_id=selected_scheme.get('scheme_id', 'pm_kisan'),
                form_data={
                    "name": extracted_data.get('name'),
                    "aadhaar": extracted_data.get('aadhaar'),
                    "phone": extracted_data.get('phone'),
                    "problem": extracted_data.get('problem'),
                    "location": extracted_data.get('location'),
                    **extracted_data.get('additional_details', {})
                },
                user_id=user_id
            )
            
            # Execute RPA automation
            rpa_response = await self.rpa_service.process_automation_request(rpa_request)
            
            # Log audit trail
            await db_manager.log_audit_trail(
                user_id=user_id,
                session_id=session_id,
                action="rpa_automation_completed",
                details=json.dumps({
                    "scheme_id": selected_scheme.get('scheme_id'),
                    "status": rpa_response.status,
                    "submission_id": rpa_response.submission_id
                })
            )
            
            if rpa_response.status == "success":
                # Update session state to completed
                await db_manager.update_session_state(
                    session_id=session_id,
                    state=ConversationState.COMPLETED.value
                )
                
                success_message = f"""
✅ सफलता! आपका आवेदन जमा हो गया!
✅ Success! Your application has been submitted!

📋 विवरण / Details:
• योजना / Scheme: {selected_scheme.get('name', 'N/A')}
• संदर्भ संख्या / Reference: {rpa_response.submission_id}

📞 अगले कदम / Next Steps:
"""
                
                if rpa_response.next_steps:
                    for i, step in enumerate(rpa_response.next_steps, 1):
                        success_message += f"\n{i}. {step}"
                
                success_message += "\n\n🙏 JanSetu का उपयोग करने के लिए धन्यवाद!"
                
                return {
                    "status": "completed",
                    "message": success_message,
                    "submission_id": rpa_response.submission_id,
                    "scheme_name": selected_scheme.get('name')
                }
            else:
                # RPA failed
                await db_manager.update_session_state(
                    session_id=session_id,
                    state=ConversationState.FAILED.value
                )
                
                error_message = f"""
❌ आवेदन जमा करने में समस्या हुई।
❌ Problem submitting application.

🔍 कारण / Reason: {rpa_response.error_message}

🔄 कृपया बाद में पुनः प्रयास करें या सीधे पोर्टल पर जाएं।
🔄 Please try again later or visit the portal directly.

📞 सहायता के लिए हेल्पलाइन से संपर्क करें।
📞 Contact helpline for assistance.
                """
                
                return {
                    "status": "failed",
                    "message": error_message,
                    "error": rpa_response.error_message
                }
                
        except Exception as e:
            logger.error(f"❌ Confirmation processing failed: {str(e)}")
            
            # Update session state to failed
            await db_manager.update_session_state(
                session_id=session_id,
                state=ConversationState.FAILED.value
            )
            
            return {
                "status": "error",
                "message": "पुष्टि प्रक्रिया में त्रुटि हुई। कृपया पुनः प्रयास करें।\nError in confirmation process. Please try again.",
                "error": str(e)
            }
    
    async def get_user_status(self, user_id: int) -> Dict[str, Any]:
        """Get user status and active sessions"""
        try:
            # Get user stats
            stats = await db_manager.get_user_stats(user_id)
            
            # Get active session
            active_session = await db_manager.get_active_session_by_user(user_id)
            
            return {
                "stats": stats,
                "active_session": active_session,
                "has_active_session": bool(active_session)
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting user status: {str(e)}")
            return {
                "stats": {"session_count": 0, "success_count": 0},
                "active_session": None,
                "has_active_session": False,
                "error": str(e)
            }
    
    async def cleanup_old_data(self):
        """Cleanup old sessions and temporary files"""
        try:
            # Cleanup old sessions
            cleaned_sessions = await db_manager.cleanup_old_sessions(days_old=7)
            logger.info(f"🧹 Cleaned up {cleaned_sessions} old sessions")
            
            # Cleanup temporary files
            from src.utils import cleanup_temp_files
            cleanup_temp_files(settings.TEMP_STORAGE_PATH, max_age_hours=24)
            cleanup_temp_files(settings.AUDIO_STORAGE_PATH, max_age_hours=48)
            
            logger.info("✅ Cleanup completed")
            
        except Exception as e:
            logger.error(f"❌ Cleanup failed: {str(e)}")


# Global orchestrator instance
orchestrator = JanSetuOrchestrator()