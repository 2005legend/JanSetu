# Implementation Plan: JanSetu

## Overview

This implementation plan converts the JanSetu voice AI and RPA system design into discrete Python coding tasks. The plan follows the streamlined three-layer architecture (Telegram Interface → Gemini Processing → RPA Execution) with rapid development focus for hackathon constraints, comprehensive testing, and early validation of core functionality.

## Tasks

- [x] 1. Set up project structure and core infrastructure
  - Create Python project with FastAPI, SQLite, and basic file storage
  - Set up development environment with virtual environment
  - Configure logging, environment management, and Gemini API integration
  - _Requirements: 8.1, 8.4, 8.5_

- [ ] 2. Implement core data models and database schema
  - [ ] 2.1 Create Pydantic models for streamlined data structures
    - Implement UserSession, ExtractedData, AutomationSession models
    - Add conversation state machine with valid transitions
    - Include basic audit trail support
    - _Requirements: 1.3, 7.1_

  - [ ] 2.2 Set up SQLite database schema and basic operations
    - Create tables for users, sessions, extracted data, automation logs
    - Add basic indexes for performance
    - Implement simple CRUD operations
    - _Requirements: 7.1_

- [ ] 3. Implement Telegram Bot integration (Layer 1)
  - [ ] 3.1 Create Telegram bot handler with python-telegram-bot
    - Implement voice message reception and validation
    - Add message deduplication and basic queue management
    - Set up webhook or polling for message handling
    - _Requirements: 1.1, 1.2, 8.1_

  - [ ] 3.2 Write property test for voice message processing integrity
    - **Property 1: Voice Message Processing Integrity**
    - **Validates: Requirements 1.1, 1.2, 1.5**

  - [ ] 3.3 Implement conversation context management
    - Add session tracking and context preservation
    - Handle multi-message conversations with ordering
    - Implement basic conversation state transitions
    - _Requirements: 1.3, 5.2_

  - [ ] 3.4 Write property test for conversation context preservation
    - **Property 2: Conversation Context Preservation**
    - **Validates: Requirements 1.3**

- [ ] 4. Implement Gemini Audio Processing service (Layer 2)
  - [ ] 4.1 Create Gemini API client for direct audio processing
    - Implement Google Gemini 1.5 Flash integration
    - Add audio file upload and processing (.oga/.ogg format handling)
    - Include ffmpeg fallback for unsupported formats
    - Create structured prompt for rural Indian context
    - _Requirements: 2.1, 2.2, 2.3_

  - [ ] 4.2 Write property test for direct audio processing accuracy
    - **Property 3: Direct Audio Processing Accuracy**
    - **Validates: Requirements 2.1, 2.2, 2.3**

  - [ ] 4.3 Implement JSON extraction and validation
    - Add response parsing and data validation
    - Implement confidence scoring and quality assessment
    - Create clarification request system for unclear extractions
    - _Requirements: 2.4, 3.1, 3.2_

  - [ ] 4.4 Write property test for data extraction accuracy
    - **Property 5: Integrated Data Extraction**
    - **Validates: Requirements 3.1, 3.2, 3.5**

  - [ ] 4.5 Create scheme matching and suggestion system
    - Implement basic scheme database with common government schemes
    - Add scheme suggestion based on extracted problem
    - Handle multiple scheme options with user selection
    - _Requirements: 3.3, 3.4, 9.1, 9.2_

- [ ] 5. Checkpoint - Ensure Gemini integration tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 6. Implement RPA Automation service (Layer 3)
  - [ ] 6.1 Create Selenium-based portal navigator
    - Implement basic government portal navigation
    - Add session management with cleanup procedures
    - Handle portal timeouts and basic authentication
    - _Requirements: 4.1, 4.4_

  - [ ] 6.2 Implement form filler with basic element detection
    - Create form field identification using CSS selectors
    - Add data population with basic validation
    - Implement simple retry logic for failed operations
    - _Requirements: 4.1, 4.3_

  - [ ] 6.3 Write property test for form automation accuracy
    - **Property 8: Form Automation Accuracy**
    - **Validates: Requirements 4.1, 4.3**

  - [ ] 6.4 Create basic CAPTCHA solver with OCR
    - Implement CAPTCHA detection and solving
    - Add OCR service integration (Tesseract)
    - Achieve basic success rate with retry logic
    - _Requirements: 4.2_

  - [ ] 6.5 Write property test for CAPTCHA solving performance
    - **Property 9: CAPTCHA Solving Performance**
    - **Validates: Requirements 4.2**

  - [ ] 6.6 Implement retry logic and basic error recovery
    - Add exponential backoff for failed submissions
    - Implement basic rollback procedures
    - Create simple error reporting back to user
    - _Requirements: 4.4, 10.2_

  - [ ] 6.7 Write property test for retry logic implementation
    - **Property 10: Retry Logic Implementation**
    - **Validates: Requirements 4.4**

- [ ] 7. Implement feedback and confirmation system
  - [ ] 7.1 Create confirmation generator with basic multilingual support
    - Implement form data summarization
    - Add basic confirmation generation in Hindi/English
    - Create simple user approval workflow via Telegram
    - _Requirements: 5.1, 5.2, 6.1_

  - [ ] 7.2 Write property test for confirmation system
    - **Property 11: Multilingual Confirmation System**
    - **Validates: Requirements 5.1, 5.2**

  - [ ] 7.3 Create status tracking and notification system
    - Implement basic submission status monitoring
    - Add simple user notifications via Telegram
    - Handle success/failure communication
    - _Requirements: 5.3, 5.4, 5.5_

  - [ ] 7.4 Write property test for status communication
    - **Property 12: Status Communication**
    - **Validates: Requirements 5.3, 5.4, 5.5**

- [ ] 8. Implement basic security and data protection
  - [ ] 8.1 Add basic encryption for sensitive data
    - Implement simple encryption for Aadhaar numbers
    - Add basic secure storage for user data
    - Create simple data cleanup procedures
    - _Requirements: 7.1, 7.4_

  - [ ] 8.2 Write property test for data security
    - **Property 15: Data Security Implementation**
    - **Validates: Requirements 7.1, 7.4**

- [ ] 9. Integration and system wiring
  - [ ] 9.1 Wire all services together with simple queues
    - Connect all three layers with basic message passing
    - Implement end-to-end message flow
    - Add basic health checks
    - _Requirements: 8.4, 8.5_

  - [ ] 9.2 Create simple API endpoints for testing
    - Implement basic FastAPI endpoints for debugging
    - Add simple status and health check endpoints
    - Create basic API documentation
    - _Requirements: 8.3_

- [ ] 10. Create demo and testing infrastructure
  - [ ] 10.1 Build simple Streamlit dashboard for demo
    - Create basic user interface for testing workflows
    - Add debugging tools for each processing layer
    - Implement simple admin interface for monitoring
    - _Requirements: 10.4_

  - [ ] 10.2 Set up Telegram bot testing environment
    - Configure Telegram bot with test token
    - Create test scenarios and sample voice messages
    - Add mock government portal for testing
    - _Requirements: 1.1, 4.1_

  - [ ] 10.3 Write integration tests for end-to-end workflows
    - Test complete voice-to-submission workflows
    - Validate error handling and fallback scenarios
    - Test basic multilingual support
    - _Requirements: 6.1, 6.2_

- [ ] 11. Final checkpoint - Ensure all tests pass and demo is ready
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Streamlined architecture focuses on rapid development for hackathon constraints
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation of core functionality
- Property tests validate key correctness properties with basic iterations
- Integration tests validate end-to-end workflows
- Python ecosystem leverages FastAPI, SQLite, python-telegram-bot, Selenium, and Google Gemini API
- Gemini API Key: AIzaSyCHLQ9IXcYqZMwzt3Jw4HcgWfcqixSe56k (embedded in code)

## Key Technical Changes for Hackathon Speed

1. **Simplified Architecture**: 3 layers instead of 5 (removed separate STT and Intent layers)
2. **Direct Audio Processing**: Gemini 1.5 Flash processes audio → JSON in one step
3. **Lightweight Database**: SQLite instead of Supabase for faster setup
4. **Telegram Bot**: Simpler than WhatsApp Business API integration
5. **Focused Testing**: Essential property tests only, not comprehensive coverage
6. **Minimal Dependencies**: Reduced external services and complexity

## Audio Format Handling

**Important**: Telegram sends voice notes in `.oga` (Opus) format. While Gemini 1.5 Flash handles most audio formats well, keep ffmpeg installed as fallback:

```bash
# Install ffmpeg (if needed)
# Windows: choco install ffmpeg
# macOS: brew install ffmpeg  
# Linux: sudo apt install ffmpeg

# Conversion fallback (if Gemini rejects .oga)
ffmpeg -i voice_note.oga -ar 16000 voice_note.wav
```

## Gemini Integration Code Pattern

```python
import google.generativeai as genai
import subprocess
import os

# Configure API
genai.configure(api_key="AIzaSyCHLQ9IXcYqZMwzt3Jw4HcgWfcqixSe56k")
model = genai.GenerativeModel('gemini-1.5-flash')

def process_telegram_audio(audio_path):
    try:
        # Try direct upload first
        audio_file = genai.upload_file(audio_path)
        
        prompt = """
        Listen to this audio. The user is a rural Indian farmer.
        Extract the following in JSON format:
        1. Name
        2. Aadhaar Number  
        3. Problem (e.g., 'Crop Flood')
        4. Suggested Scheme (e.g., 'PM-KISAN')
        """
        
        response = model.generate_content([prompt, audio_file])
        return response.text
        
    except Exception as e:
        if "Unsupported File Format" in str(e):
            # Fallback: Convert .oga to .wav using ffmpeg
            wav_path = audio_path.replace('.oga', '.wav')
            subprocess.run([
                'ffmpeg', '-i', audio_path, 
                '-ar', '16000', wav_path, '-y'
            ])
            
            # Retry with converted file
            audio_file = genai.upload_file(wav_path)
            response = model.generate_content([prompt, audio_file])
            
            # Cleanup
            os.remove(wav_path)
            return response.text
        else:
            raise e
```