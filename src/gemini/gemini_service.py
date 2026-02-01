"""
AssemblyAI Service for JanSetu
Handles audio transcription and data extraction using AssemblyAI
"""

import time
import json
import re
from typing import Dict, Any, List, Optional

import assemblyai as aai
from loguru import logger

from src.config import settings
from src.models import GeminiRequest, GeminiResponse, ExtractedData


class GeminiService:
    """
    Service for audio transcription using AssemblyAI
    Note: Class name kept as GeminiService for backward compatibility
    """
    
    def __init__(self):
        """Initialize AssemblyAI service with API key"""
        aai.settings.api_key = settings.ASSEMBLYAI_API_KEY
        self.transcriber = aai.Transcriber()
        logger.info("✅ AssemblyAI service initialized")
    
    async def process_audio(self, request: GeminiRequest) -> GeminiResponse:
        """
        Process audio file and extract structured data using AssemblyAI
        
        Args:
            request: GeminiRequest with audio file path and context
            
        Returns:
            GeminiResponse with extracted data
        """
        start_time = time.time()
        
        try:
            logger.info(f"🎙️ Processing audio file: {request.audio_file_path}")
            
            # Configure transcription with language detection
            config = aai.TranscriptionConfig(
                language_detection=True,  # Auto-detect language (supports Hindi)
                punctuate=True,
                format_text=True
            )
            
            # Transcribe audio file
            logger.info("📤 Uploading and transcribing audio...")
            transcript = self.transcriber.transcribe(
                request.audio_file_path,
                config=config
            )
            
            if transcript.status == aai.TranscriptStatus.error:
                raise Exception(f"Transcription failed: {transcript.error}")
            
            raw_response = transcript.text or ""
            logger.info(f"📥 Transcription result: {raw_response[:200]}...")
            
            # Parse the transcribed text to extract structured data
            extracted_data = self._parse_transcription(raw_response)
            
            processing_time = time.time() - start_time
            
            # Calculate confidence based on filled fields
            confidence = self._calculate_confidence(extracted_data)
            
            logger.info(f"✅ Audio processing completed in {processing_time:.2f}s with confidence {confidence:.2f}")
            
            return GeminiResponse(
                extracted_data=extracted_data,
                confidence=confidence,
                raw_response=raw_response,
                processing_time=processing_time,
                clarification_needed=self._get_missing_fields(extracted_data)
            )
            
        except Exception as e:
            logger.error(f"❌ Error processing audio: {str(e)}")
            processing_time = time.time() - start_time
            
            # Return empty response on error
            return GeminiResponse(
                extracted_data=ExtractedData(),
                confidence=0.0,
                raw_response=str(e),
                processing_time=processing_time,
                clarification_needed=["name", "aadhaar", "problem"]
            )
    
    def _parse_transcription(self, text: str) -> ExtractedData:
        """
        Parse transcribed text to extract structured data
        Uses pattern matching for common Indian data formats
        """
        if not text:
            return ExtractedData()
        
        text_lower = text.lower()
        
        # Extract name - look for patterns like "mera naam X hai" or "my name is X"
        name = None
        name_patterns = [
            r'(?:mera\s+naam|my\s+name\s+is|naam\s+hai|name\s+is)\s+([a-zA-Z\s]+?)(?:\s+hai|\s+and|\s+aur|,|\.|\s+mera|\s+my)',
            r'(?:main|i\s+am|mai)\s+([a-zA-Z\s]+?)(?:\s+bol|\s+speaking|\s+hoon|,|\.)',
            r'^([a-zA-Z]+(?:\s+[a-zA-Z]+){1,3})(?:\s+bol|\s+speaking|\s+here)',
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                potential_name = match.group(1).strip()
                # Clean up and validate name
                if len(potential_name) >= 2 and len(potential_name) <= 50:
                    name = potential_name.title()
                    break
        
        # Extract Aadhaar number - 12 digits, may have spaces
        aadhaar = None
        aadhaar_patterns = [
            r'(?:aadhaar|aadhar|आधार|uidai)\s*(?:number|no|नंबर)?\s*(?:is|hai|:)?\s*(\d[\d\s-]{10,14}\d)',
            r'\b(\d{4}[\s-]?\d{4}[\s-]?\d{4})\b',
            r'\b(\d{12})\b'
        ]
        for pattern in aadhaar_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                aadhaar_raw = match.group(1)
                aadhaar = self._clean_aadhaar(aadhaar_raw)
                if aadhaar:
                    break
        
        # Extract phone number - 10 digits
        phone = None
        phone_patterns = [
            r'(?:phone|mobile|मोबाइल|फोन)\s*(?:number|no|नंबर)?\s*(?:is|hai|:)?\s*(\+?91)?[\s-]?(\d[\d\s-]{8,12}\d)',
            r'\b(?:91)?[\s-]?([6-9]\d{9})\b'
        ]
        for pattern in phone_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                phone_raw = match.group(2) if len(match.groups()) > 1 else match.group(1)
                phone = self._clean_phone(phone_raw)
                if phone:
                    break
        
        # Extract problem/issue - the main content
        problem = None
        problem_keywords = [
            'problem', 'issue', 'samasya', 'dikkat', 'pareshani', 
            'help', 'madad', 'sahayata', 'chahiye', 'need',
            'apply', 'registration', 'scheme', 'yojana'
        ]
        
        # Check if text mentions any problem-related keywords
        for keyword in problem_keywords:
            if keyword in text_lower:
                # Use the full transcription as the problem description
                problem = text.strip()
                break
        
        # If no keywords found, still use the text if it's long enough
        if not problem and len(text.strip()) > 10:
            problem = text.strip()
        
        # Extract location - look for city/state names
        location = None
        location_patterns = [
            r'(?:from|se|में|रहता|रहती|गांव|village|city|शहर|district|जिला)\s+([a-zA-Z\s]+?)(?:,|\.|$|\s+में)',
            r'(?:uttar\s+pradesh|bihar|madhya\s+pradesh|rajasthan|maharashtra|karnataka|tamil\s+nadu|gujarat|west\s+bengal|andhra\s+pradesh|telangana|kerala|punjab|haryana)',
        ]
        for pattern in location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                location = match.group(0).strip().title() if match.lastindex == 0 else match.group(1).strip().title()
                break
        
        # Extract scheme mentions
        scheme = None
        scheme_keywords = {
            'pm kisan': 'PM-KISAN',
            'pmkisan': 'PM-KISAN',
            'kisan': 'PM-KISAN',
            'fasal bima': 'Pradhan Mantri Fasal Bima Yojana',
            'crop insurance': 'Pradhan Mantri Fasal Bima Yojana',
            'ayushman': 'Ayushman Bharat - PM-JAY',
            'health insurance': 'Ayushman Bharat - PM-JAY',
            'pension': 'PM Kisan Maandhan Yojana',
            'maandhan': 'PM Kisan Maandhan Yojana'
        }
        for keyword, scheme_name in scheme_keywords.items():
            if keyword in text_lower:
                scheme = scheme_name
                break
        
        return ExtractedData(
            name=name,
            aadhaar=aadhaar,
            phone=phone,
            problem=problem,
            scheme=scheme,
            location=location,
            additional_details={"raw_transcription": text}
        )
    
    def _clean_aadhaar(self, aadhaar: Optional[str]) -> Optional[str]:
        """Clean and validate Aadhaar number"""
        if not aadhaar:
            return None
        # Remove spaces and dashes
        cleaned = re.sub(r'[\s\-]', '', str(aadhaar))
        # Keep only digits
        cleaned = re.sub(r'[^\d]', '', cleaned)
        # Aadhaar should be 12 digits
        if len(cleaned) == 12:
            return cleaned
        return None
    
    def _clean_phone(self, phone: Optional[str]) -> Optional[str]:
        """Clean and validate phone number"""
        if not phone:
            return None
        # Remove spaces and dashes
        cleaned = re.sub(r'[\s\-\+]', '', str(phone))
        # Keep only digits
        cleaned = re.sub(r'[^\d]', '', cleaned)
        # Remove country code if present
        if len(cleaned) > 10 and cleaned.startswith('91'):
            cleaned = cleaned[2:]
        # Phone should be 10 digits
        if len(cleaned) == 10:
            return cleaned
        return None
    
    def _calculate_confidence(self, data: ExtractedData) -> float:
        """Calculate confidence score based on extracted fields"""
        weights = {
            'name': 0.25,
            'aadhaar': 0.25,
            'phone': 0.15,
            'problem': 0.25,
            'location': 0.10
        }
        
        score = 0.0
        if data.name:
            score += weights['name']
        if data.aadhaar:
            score += weights['aadhaar']
        if data.phone:
            score += weights['phone']
        if data.problem:
            score += weights['problem']
        if data.location:
            score += weights['location']
        
        return round(score, 2)
    
    def _get_missing_fields(self, data: ExtractedData) -> List[str]:
        """Get list of missing required fields"""
        missing = []
        if not data.name:
            missing.append("name")
        if not data.aadhaar:
            missing.append("aadhaar")
        if not data.problem:
            missing.append("problem")
        return missing
    
    def validate_extracted_data(self, data: ExtractedData) -> Dict[str, bool]:
        """
        Validate extracted data for completeness
        
        Args:
            data: ExtractedData object to validate
            
        Returns:
            Dictionary with validation results for each field
        """
        name_valid = bool(data.name and len(data.name.strip()) >= 2)
        aadhaar_valid = bool(data.aadhaar and len(data.aadhaar) == 12 and data.aadhaar.isdigit())
        problem_valid = bool(data.problem and len(data.problem.strip()) >= 3)
        
        return {
            "name_valid": name_valid,
            "aadhaar_valid": aadhaar_valid,
            "problem_valid": problem_valid,
            "overall_valid": name_valid and aadhaar_valid and problem_valid
        }
    
    def suggest_schemes(self, problem: str) -> List[Dict[str, Any]]:
        """
        Suggest relevant government schemes based on the problem
        
        Args:
            problem: Description of the user's problem
            
        Returns:
            List of scheme suggestions with relevance scores
        """
        from src.schemes_data import INITIAL_SCHEMES
        
        if not problem:
            # Return default schemes if no problem specified
            return [
                {"scheme_id": "pm_kisan", "name": "PM-KISAN", "relevance": 0.5}
            ]
        
        problem_lower = problem.lower()
        suggestions = []
        
        for scheme in INITIAL_SCHEMES:
            relevance = 0.0
            matched_keywords = []
            
            # Check keyword matches
            for keyword in scheme.get('keywords', []):
                if keyword.lower() in problem_lower:
                    relevance += 0.2
                    matched_keywords.append(keyword)
            
            # Check scheme name match
            if scheme.get('scheme_name', '').lower() in problem_lower:
                relevance += 0.3
            
            # Check description match
            desc_words = scheme.get('description', '').lower().split()
            for word in desc_words:
                if len(word) > 4 and word in problem_lower:
                    relevance += 0.05
            
            # Cap relevance at 1.0
            relevance = min(relevance, 1.0)
            
            if relevance > 0:
                suggestions.append({
                    "scheme_id": scheme.get('scheme_id'),
                    "name": scheme.get('scheme_name'),
                    "relevance": round(relevance, 2),
                    "matched_keywords": matched_keywords
                })
        
        # Sort by relevance (descending)
        suggestions.sort(key=lambda x: x['relevance'], reverse=True)
        
        # If no matches, return default suggestions
        if not suggestions:
            suggestions = [
                {"scheme_id": "pm_kisan", "name": "PM-KISAN", "relevance": 0.5},
                {"scheme_id": "ayushman_bharat", "name": "Ayushman Bharat - PM-JAY", "relevance": 0.3}
            ]
        
        return suggestions[:5]  # Return top 5 suggestions
