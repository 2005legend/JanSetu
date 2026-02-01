"""
Pydantic models for JanSetu application
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class ConversationState(str, Enum):
    """Conversation state enumeration"""
    IDLE = "idle"
    INTENT_RECOGNITION = "intent_recognition"
    DATA_COLLECTION = "data_collection"
    CONFIRMATION_PENDING = "confirmation_pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class AutomationStatus(str, Enum):
    """Automation session status enumeration"""
    INITIATED = "initiated"
    FORM_FILLING = "form_filling"
    CAPTCHA_SOLVING = "captcha_solving"
    SUBMITTED = "submitted"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


class TelegramMessage(BaseModel):
    """Telegram message model"""
    message_id: str
    from_user: str
    timestamp: int
    type: str  # 'voice' | 'text'
    voice_file_id: Optional[str] = None
    text: Optional[str] = None
    chat_id: str


class TelegramResponse(BaseModel):
    """Telegram response model"""
    chat_id: str
    type: str  # 'text' | 'voice'
    text: Optional[str] = None
    voice_file_path: Optional[str] = None


class UserSession(BaseModel):
    """User session model"""
    id: Optional[int] = None
    user_id: int
    session_id: str
    conversation_state: ConversationState = ConversationState.IDLE
    current_intent: Optional[str] = None
    current_scheme_id: Optional[str] = None
    collected_data: Optional[Dict[str, Any]] = None
    last_activity: datetime
    created_at: datetime


class ExtractedData(BaseModel):
    """Extracted data from audio/text processing"""
    name: Optional[str] = None
    aadhaar: Optional[str] = None
    phone: Optional[str] = None
    problem: Optional[str] = None
    scheme: Optional[str] = None
    location: Optional[str] = None
    # New fields for extended data collection
    fathers_name: Optional[str] = None
    gender: Optional[str] = None
    dob: Optional[str] = None
    category: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None
    ifsc_code: Optional[str] = None
    land_size: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    village: Optional[str] = None
    pincode: Optional[str] = None
    # Photo and document fields
    passport_photo: Optional[str] = None  # Path to passport photo
    documents: Optional[Dict[str, str]] = None  # Dict of document_type -> file_path
    additional_details: Optional[Dict[str, Any]] = None


class GeminiRequest(BaseModel):
    """Gemini API request model"""
    audio_file_path: str
    user_context: Optional[Dict[str, Any]] = None
    language_hint: Optional[str] = None


class GeminiResponse(BaseModel):
    """Gemini API response model"""
    extracted_data: ExtractedData
    confidence: float
    raw_response: str
    processing_time: float
    clarification_needed: Optional[List[str]] = None


class GovernmentScheme(BaseModel):
    """Government scheme model"""
    scheme_id: str
    scheme_name: str
    department: str
    portal_url: str
    description: str
    keywords: List[str]
    form_fields: List[Dict[str, Any]]
    eligibility_criteria: Dict[str, Any]
    supported_languages: List[str]
    is_active: bool = True


class FormField(BaseModel):
    """Form field model"""
    field_id: str
    field_name: str
    field_type: str  # 'text' | 'number' | 'date' | 'dropdown' | 'file'
    required: bool
    selector: str
    alternative_selectors: Optional[List[str]] = None
    validation_rules: Optional[List[str]] = None


class AutomationSession(BaseModel):
    """Automation session model"""
    id: Optional[int] = None
    session_id: str
    user_id: int
    scheme_id: str
    portal_url: str
    form_data: Dict[str, Any]
    status: AutomationStatus = AutomationStatus.INITIATED
    attempts: int = 0
    error_log: Optional[str] = None
    submission_result: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime


class RPARequest(BaseModel):
    """RPA automation request model"""
    scheme_id: str
    form_data: Dict[str, Any]
    portal_credentials: Optional[Dict[str, str]] = None
    user_id: int


class RPAResponse(BaseModel):
    """RPA automation response model"""
    status: str  # 'success' | 'failed' | 'pending'
    submission_id: Optional[str] = None
    error_message: Optional[str] = None
    screenshot_url: Optional[str] = None
    next_steps: Optional[List[str]] = None


class CAPTCHASolution(BaseModel):
    """CAPTCHA solution model"""
    image_url: str
    solution: str
    confidence: float
    solving_time: float


class AuditTrail(BaseModel):
    """Audit trail model"""
    id: Optional[int] = None
    user_id: int
    session_id: Optional[str] = None
    action: str
    details: Dict[str, Any]
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime


class APIResponse(BaseModel):
    """Generic API response model"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class HealthCheck(BaseModel):
    """Health check response model"""
    status: str
    database: str
    telegram_bot: str
    gemini_api: str
    timestamp: datetime