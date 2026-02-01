"""
Integration tests for JanSetu end-to-end workflows
"""

import pytest
import asyncio
import tempfile
import json
from unittest.mock import AsyncMock, MagicMock, patch

from src.orchestrator import JanSetuOrchestrator
from src.models import ExtractedData, GeminiResponse, RPAResponse


@pytest.mark.asyncio
async def test_end_to_end_voice_workflow():
    """Test complete voice-to-submission workflow"""
    
    # Mock services
    with patch('src.orchestrator.GeminiService') as mock_gemini:
        with patch('src.orchestrator.RPAService') as mock_rpa:
            with patch('src.database.db_manager') as mock_db:
                
                # Setup mocks
                mock_gemini_instance = MagicMock()
                mock_rpa_instance = MagicMock()
                mock_gemini.return_value = mock_gemini_instance
                mock_rpa.return_value = mock_rpa_instance
                
                # Mock Gemini response
                mock_extracted_data = ExtractedData(
                    name="राम कुमार",
                    aadhaar="1234-5678-9012",
                    phone="9876543210",
                    problem="Crop Flood Damage",
                    scheme="PM-KISAN"
                )
                
                mock_gemini_response = GeminiResponse(
                    extracted_data=mock_extracted_data,
                    confidence=0.85,
                    raw_response="Mock response",
                    processing_time=2.5
                )
                
                mock_gemini_instance.process_audio = AsyncMock(return_value=mock_gemini_response)
                mock_gemini_instance.validate_extracted_data.return_value = {
                    "name_valid": True,
                    "aadhaar_valid": True,
                    "phone_valid": True,
                    "problem_valid": True,
                    "overall_valid": True
                }
                mock_gemini_instance.suggest_schemes.return_value = [
                    {"scheme_id": "pm_kisan", "name": "PM-KISAN", "relevance": 0.9}
                ]
                
                # Mock RPA response
                mock_rpa_response = RPAResponse(
                    status="success",
                    submission_id="PMKISAN_123456",
                    next_steps=["Application submitted", "Check status in 7 days"]
                )
                
                mock_rpa_instance.process_automation_request = AsyncMock(return_value=mock_rpa_response)
                
                # Mock database operations
                mock_db.save_extracted_data = AsyncMock(return_value=1)
                mock_db.log_audit_trail = AsyncMock(return_value=True)
                mock_db.update_session_state = AsyncMock(return_value=True)
                mock_db.get_session_by_id = AsyncMock(return_value={
                    'session_id': 'test_session',
                    'collected_data': json.dumps({
                        'extracted_data': mock_extracted_data.dict(),
                        'selected_scheme': {"scheme_id": "pm_kisan", "name": "PM-KISAN"}
                    })
                })
                
                # Create orchestrator
                orchestrator = JanSetuOrchestrator()
                
                # Test voice message processing
                result = await orchestrator.process_voice_message(
                    user_id=1,
                    session_id="test_session",
                    audio_path="/tmp/test_audio.oga",
                    telegram_chat_id="123456"
                )
                
                # Verify voice processing result
                assert result["status"] == "confirmation_required"
                assert "extracted_data" in result
                assert result["confidence"] == 0.85
                
                # Test confirmation processing
                confirmation_result = await orchestrator.process_confirmation(
                    user_id=1,
                    session_id="test_session",
                    confirmed=True,
                    telegram_chat_id="123456"
                )
                
                # Verify confirmation result
                assert confirmation_result["status"] == "completed"
                assert confirmation_result["submission_id"] == "PMKISAN_123456"
                
                # Verify all services were called
                mock_gemini_instance.process_audio.assert_called_once()
                mock_rpa_instance.process_automation_request.assert_called_once()


@pytest.mark.asyncio
async def test_error_handling_workflow():
    """Test error handling in workflows"""
    
    with patch('src.orchestrator.GeminiService') as mock_gemini:
        with patch('src.database.db_manager') as mock_db:
            
            # Setup mocks to simulate failure
            mock_gemini_instance = MagicMock()
            mock_gemini.return_value = mock_gemini_instance
            
            # Mock Gemini failure
            mock_gemini_instance.process_audio = AsyncMock(side_effect=Exception("Gemini API error"))
            
            # Mock database operations
            mock_db.save_extracted_data = AsyncMock(return_value=1)
            mock_db.log_audit_trail = AsyncMock(return_value=True)
            mock_db.update_session_state = AsyncMock(return_value=True)
            
            # Create orchestrator
            orchestrator = JanSetuOrchestrator()
            
            # Test voice message processing with error
            result = await orchestrator.process_voice_message(
                user_id=1,
                session_id="test_session",
                audio_path="/tmp/test_audio.oga",
                telegram_chat_id="123456"
            )
            
            # Verify error handling
            assert result["status"] == "error"
            assert "error" in result
            
            # Verify session state was updated to failed
            mock_db.update_session_state.assert_called()


def test_multilingual_support():
    """Test multilingual confirmation system"""
    
    # Test Hindi confirmation
    from src.utils import create_hindi_confirmation
    
    test_data = {
        "name": "राम कुमार",
        "aadhaar": "1234-5678-9012",
        "problem": "फसल नुकसान",
        "scheme": "PM-KISAN"
    }
    
    hindi_message = create_hindi_confirmation(test_data)
    
    # Verify Hindi content
    assert "कृपया अपनी जानकारी की पुष्टि करें" in hindi_message
    assert "राम कुमार" in hindi_message
    assert "1234-5678-9012" in hindi_message
    
    # Test English confirmation
    from src.utils import create_english_confirmation
    
    english_message = create_english_confirmation(test_data)
    
    # Verify English content
    assert "Please confirm your information" in english_message
    assert "राम कुमार" in english_message  # Name should be preserved
    assert "1234-5678-9012" in english_message


def test_data_security_implementation():
    """Test data security and validation"""
    
    from src.utils import validate_aadhaar, validate_phone_number
    
    # Test Aadhaar validation
    assert validate_aadhaar("1234-5678-9012") == True
    assert validate_aadhaar("123456789012") == True
    assert validate_aadhaar("invalid") == False
    assert validate_aadhaar("") == False
    
    # Test phone validation
    assert validate_phone_number("9876543210") == True
    assert validate_phone_number("+91 9876543210") == True
    assert validate_phone_number("1234567890") == False  # Doesn't start with 6-9
    assert validate_phone_number("invalid") == False


@pytest.mark.asyncio
async def test_status_communication():
    """Test status communication system"""
    
    with patch('src.database.db_manager') as mock_db:
        
        # Mock user stats
        mock_db.get_user_stats = AsyncMock(return_value={
            "session_count": 5,
            "success_count": 4,
            "last_activity": "2024-01-01 12:00:00"
        })
        
        # Mock active session
        mock_db.get_active_session_by_user = AsyncMock(return_value={
            "session_id": "active_session",
            "conversation_state": "processing",
            "current_intent": "crop_damage"
        })
        
        # Create orchestrator
        orchestrator = JanSetuOrchestrator()
        
        # Test status retrieval
        status = await orchestrator.get_user_status(user_id=1)
        
        # Verify status information
        assert status["has_active_session"] == True
        assert status["stats"]["session_count"] == 5
        assert status["stats"]["success_count"] == 4
        assert status["active_session"]["conversation_state"] == "processing"


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])