"""
Utility functions for JanSetu application
"""

import os
import json
import hashlib
import subprocess
from typing import Dict, Any, Optional, List
from datetime import datetime
from loguru import logger

from src.config import settings


def generate_session_id(user_id: str, timestamp: datetime = None) -> str:
    """Generate unique session ID"""
    if timestamp is None:
        timestamp = datetime.now()
    
    data = f"{user_id}_{timestamp.isoformat()}"
    return hashlib.md5(data.encode()).hexdigest()


def validate_aadhaar(aadhaar: str) -> bool:
    """Validate Aadhaar number format"""
    if not aadhaar:
        return False
    
    # Remove spaces and hyphens
    aadhaar = aadhaar.replace(" ", "").replace("-", "")
    
    # Check if it's 12 digits
    if len(aadhaar) != 12 or not aadhaar.isdigit():
        return False
    
    # Basic Verhoeff algorithm check (simplified)
    return True


def validate_phone_number(phone: str) -> bool:
    """Validate Indian phone number format"""
    if not phone:
        return False
    
    # Remove spaces, hyphens, and country code
    phone = phone.replace(" ", "").replace("-", "").replace("+91", "")
    
    # Check if it's 10 digits starting with 6-9
    if len(phone) == 10 and phone.isdigit() and phone[0] in "6789":
        return True
    
    return False


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    # Remove or replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, '_')
    
    return filename


def convert_audio_format(input_path: str, output_path: str, 
                        target_format: str = "wav", sample_rate: int = 16000) -> bool:
    """Convert audio file format using ffmpeg"""
    try:
        cmd = [
            'ffmpeg', '-i', input_path,
            '-ar', str(sample_rate),
            '-ac', '1',  # mono
            '-y',  # overwrite output file
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info(f"✅ Audio converted: {input_path} -> {output_path}")
            return True
        else:
            logger.error(f"❌ Audio conversion failed: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Audio conversion error: {str(e)}")
        return False


def extract_json_from_text(text: str) -> Optional[Dict[str, Any]]:
    """Extract JSON from text response"""
    try:
        # Try to find JSON in the text
        start_idx = text.find('{')
        end_idx = text.rfind('}') + 1
        
        if start_idx != -1 and end_idx != 0:
            json_str = text[start_idx:end_idx]
            return json.loads(json_str)
        
        # If no JSON found, try to parse the entire text
        return json.loads(text)
        
    except json.JSONDecodeError:
        logger.warning(f"Failed to extract JSON from text: {text[:100]}...")
        return None


def calculate_confidence_score(gemini_response: str, extracted_data: Dict[str, Any]) -> float:
    """Calculate confidence score based on extracted data completeness"""
    if not extracted_data:
        return 0.0
    
    # Define required fields and their weights
    required_fields = {
        'name': 0.2,
        'aadhaar': 0.3,
        'problem': 0.3,
        'scheme': 0.2
    }
    
    score = 0.0
    for field, weight in required_fields.items():
        if field in extracted_data and extracted_data[field]:
            # Additional validation for specific fields
            if field == 'aadhaar' and validate_aadhaar(extracted_data[field]):
                score += weight
            elif field == 'phone' and extracted_data.get('phone') and validate_phone_number(extracted_data['phone']):
                score += weight * 0.5  # Bonus for valid phone
            elif field != 'aadhaar':
                score += weight
    
    # Bonus for additional valid fields
    if extracted_data.get('phone') and validate_phone_number(extracted_data['phone']):
        score += 0.1
    
    if extracted_data.get('location'):
        score += 0.05
    
    return min(score, 1.0)


def create_confirmation_message(extracted_data: Dict[str, Any], language: str = "hindi") -> str:
    """Create confirmation message in specified language"""
    if language.lower() == "hindi":
        return create_hindi_confirmation(extracted_data)
    else:
        return create_english_confirmation(extracted_data)


def create_hindi_confirmation(data: Dict[str, Any]) -> str:
    """Create confirmation message in Hindi"""
    message = "कृपया अपनी जानकारी की पुष्टि करें:\n\n"
    
    if data.get('name'):
        message += f"नाम: {data['name']}\n"
    
    if data.get('aadhaar'):
        message += f"आधार नंबर: {data['aadhaar']}\n"
    
    if data.get('phone'):
        message += f"फोन नंबर: {data['phone']}\n"
    
    if data.get('problem'):
        message += f"समस्या: {data['problem']}\n"
    
    if data.get('scheme'):
        message += f"सुझाई गई योजना: {data['scheme']}\n"
    
    if data.get('location'):
        message += f"स्थान: {data['location']}\n"
    
    message += "\nक्या यह जानकारी सही है? कृपया 'हाँ' या 'नहीं' में उत्तर दें।"
    
    return message


def create_english_confirmation(data: Dict[str, Any]) -> str:
    """Create confirmation message in English"""
    message = "Please confirm your information:\n\n"
    
    if data.get('name'):
        message += f"Name: {data['name']}\n"
    
    if data.get('aadhaar'):
        message += f"Aadhaar Number: {data['aadhaar']}\n"
    
    if data.get('phone'):
        message += f"Phone Number: {data['phone']}\n"
    
    if data.get('problem'):
        message += f"Problem: {data['problem']}\n"
    
    if data.get('scheme'):
        message += f"Suggested Scheme: {data['scheme']}\n"
    
    if data.get('location'):
        message += f"Location: {data['location']}\n"
    
    message += "\nIs this information correct? Please reply with 'Yes' or 'No'."
    
    return message


def cleanup_temp_files(directory: str, max_age_hours: int = 24):
    """Clean up temporary files older than specified hours"""
    try:
        current_time = datetime.now()
        
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            
            if os.path.isfile(file_path):
                file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                age_hours = (current_time - file_time).total_seconds() / 3600
                
                if age_hours > max_age_hours:
                    os.remove(file_path)
                    logger.info(f"🗑️ Cleaned up temp file: {filename}")
                    
    except Exception as e:
        logger.error(f"❌ Error cleaning temp files: {str(e)}")


def log_processing_metrics(operation: str, processing_time: float, 
                          success: bool, additional_data: Dict[str, Any] = None):
    """Log processing metrics for monitoring"""
    metrics = {
        "operation": operation,
        "processing_time": processing_time,
        "success": success,
        "timestamp": datetime.now().isoformat()
    }
    
    if additional_data:
        metrics.update(additional_data)
    
    logger.info(f"📊 Metrics: {json.dumps(metrics)}")


def get_scheme_suggestions(problem: str) -> List[Dict[str, str]]:
    """Get scheme suggestions based on problem description"""
    # Basic scheme mapping (can be enhanced with ML/AI)
    scheme_mappings = {
        "crop": [
            {"scheme_id": "pm_kisan", "name": "PM-KISAN", "description": "Income support for farmers"},
            {"scheme_id": "crop_insurance", "name": "Pradhan Mantri Fasal Bima Yojana", "description": "Crop insurance scheme"}
        ],
        "flood": [
            {"scheme_id": "disaster_relief", "name": "State Disaster Response Fund", "description": "Disaster relief assistance"},
            {"scheme_id": "pm_kisan", "name": "PM-KISAN", "description": "Income support for farmers"}
        ],
        "pension": [
            {"scheme_id": "pm_kisan_pension", "name": "PM Kisan Maandhan Yojana", "description": "Pension scheme for farmers"},
            {"scheme_id": "apy", "name": "Atal Pension Yojana", "description": "Pension scheme for unorganized sector"}
        ],
        "health": [
            {"scheme_id": "ayushman_bharat", "name": "Ayushman Bharat", "description": "Health insurance scheme"},
            {"scheme_id": "pmjay", "name": "PM-JAY", "description": "Health protection scheme"}
        ]
    }
    
    problem_lower = problem.lower()
    suggestions = []
    
    for keyword, schemes in scheme_mappings.items():
        if keyword in problem_lower:
            suggestions.extend(schemes)
    
    # Remove duplicates
    seen = set()
    unique_suggestions = []
    for scheme in suggestions:
        if scheme['scheme_id'] not in seen:
            seen.add(scheme['scheme_id'])
            unique_suggestions.append(scheme)
    
    return unique_suggestions[:3]  # Return top 3 suggestions