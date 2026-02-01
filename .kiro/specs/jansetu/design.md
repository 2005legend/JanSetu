# Design Document

## Overview

JanSetu is a voice AI and RPA system that bridges India's digital divide by enabling rural users to access government services through Telegram voice messages. The system employs a streamlined three-layer architecture that transforms voice input directly into structured data and automated government portal interactions, addressing the needs of 500M+ rural users who avoid complex government portals due to literacy and form complexity barriers.

The system leverages Telegram's widespread accessibility and Google Gemini 1.5 Flash's multimodal capabilities, providing an efficient interface that requires no additional app downloads or technical literacy. By combining direct audio processing and robotic process automation, JanSetu enables users to complete government applications through natural voice conversations.

## Architecture

### System Architecture Overview

JanSetu follows a streamlined microservices architecture with three distinct layers, optimized for hackathon development speed:

```mermaid
graph TB
    subgraph "User Interface"
        TG[Telegram Client]
    end
    
    subgraph "Layer 1: Voice Interface"
        TH[Telegram Bot Handler]
        VM[Voice Message Processor]
        AU[Audio Queue Manager]
    end
    
    subgraph "Layer 2: Gemini Processing"
        GM[Gemini 1.5 Flash API]
        AP[Audio Processor]
        JE[JSON Extractor]
    end
    
    subgraph "Layer 3: RPA Execution"
        RB[RPA Bot Controller]
        CS[CAPTCHA Solver]
        FF[Form Filler Engine]
        PS[Portal Session Manager]
    end
    
    subgraph "Data Layer"
        DB[(SQLite Database)]
        FS[File Storage]
    end
    
    TG --> TH
    TH --> VM
    VM --> AU
    AU --> AP
    AP --> GM
    GM --> JE
    JE --> RB
    RB --> CS
    RB --> FF
    RB --> PS
    FF --> TH
    
    VM --> DB
    RB --> DB
    FF --> FS
```

### Layer Responsibilities

**Layer 1 - Voice Interface Layer**: Handles Telegram bot integration, voice message reception, and audio preprocessing. Manages conversation context and user session state.

**Layer 2 - Gemini Processing Layer**: Processes audio directly using Gemini 1.5 Flash to extract structured JSON data including user details, problem description, and suggested government schemes.

**Layer 3 - RPA Execution Layer**: Automates government portal interactions using Selenium-based bots with CAPTCHA solving capabilities and dynamic selector adaptation.

## Components and Interfaces

### Telegram Integration Service

**Purpose**: Manages bidirectional communication with Telegram Bot API for voice message handling and response delivery.

**Key Components**:
- **Bot Handler**: Receives incoming voice messages and metadata via Telegram webhooks
- **Message Processor**: Extracts audio files and conversation context with deduplication
- **Response Manager**: Sends confirmations and status updates back to users
- **Rate Limiter**: Manages Telegram API throttling and government portal protection
- **Message Queue**: Simple queue for decoupling voice processing from Gemini API calls

**Interfaces**:
```python
@dataclass
class TelegramMessage:
    message_id: str
    from_user: str
    timestamp: int
    type: str  # 'voice' | 'text'
    voice_file_id: Optional[str] = None
    text: Optional[str] = None

@dataclass
class TelegramResponse:
    chat_id: str
    type: str  # 'text' | 'voice'
    text: Optional[str] = None
    voice_file_path: Optional[str] = None
```

### Gemini Audio Processing Service

**Purpose**: Directly converts voice messages to structured JSON using Google Gemini 1.5 Flash, eliminating the need for separate STT and intent mapping layers.

**Key Components**:
- **Audio Uploader**: Handles Gemini file upload for audio processing with format conversion fallback
- **Prompt Engineer**: Crafts context-aware prompts for rural Indian users
- **JSON Extractor**: Parses and validates Gemini responses into structured data
- **Confidence Evaluator**: Assesses extraction quality and triggers clarifications
- **Format Converter**: ffmpeg fallback for unsupported .oga formats

**Interfaces**:
```python
@dataclass
class GeminiRequest:
    audio_file_path: str
    user_context: Optional[Dict] = None
    language_hint: Optional[str] = None

@dataclass
class GeminiResponse:
    extracted_data: Dict[str, Any]  # name, aadhaar, problem, scheme
    confidence: float
    raw_response: str
    processing_time: float
    clarification_needed: Optional[List[str]] = None

# Example extracted_data structure:
{
    "name": "राम कुमार",
    "aadhaar": "1234-5678-9012",
    "problem": "Crop Flood",
    "scheme": "PM-KISAN Flood Relief",
    "location": "गाँव पटना",
    "phone": "9876543210"
}
```

### Intent Recognition and Schema Mapping Service

**Purpose**: Extracts user intent from transcribed text and maps to appropriate government scheme schemas using semantic similarity.

**Key Components**:
- **Intent Classifier**: Identifies user's service request type
- **Entity Extractor**: Pulls relevant information (names, dates, amounts)
- **Schema Matcher**: Maps colloquial terms to bureaucratic equivalents
- **Clarification Manager**: Handles ambiguous requests

**Interfaces**:
```typescript
interface IntentRequest {
  transcription: string;
  language: string;
  userId: string;
  conversationContext?: ConversationContext;
}

interface IntentResponse {
  intent: string;
  entities: Record<string, any>;
  schemaId: string;
  confidence: number;
  clarificationNeeded?: string[];
}

interface SchemaMapping {
  schemaId: string;
  portalUrl: string;
  formFields: FormField[];
  eligibilityCriteria: string[];
}
```

### RPA Automation Service

**Purpose**: Automates government portal form filling using extracted user data with CAPTCHA handling and error recovery.

**Key Components**:
- **Portal Navigator**: Handles login and form navigation with session management
- **Form Filler**: Populates form fields with ML-based element detection and visual selectors
- **CAPTCHA Solver**: OCR-based CAPTCHA recognition with 70%+ success rate
- **Session Manager**: Maintains portal sessions and handles timeouts with cleanup procedures
- **Circuit Breaker**: Hystrix-pattern protection for government portal API calls

**Interfaces**:
```typescript
interface RPARequest {
  schemaId: string;
  formData: Record<string, any>;
  portalCredentials?: PortalCredentials;
  userId: string;
}

interface RPAResponse {
  status: 'success' | 'failed' | 'pending';
  submissionId?: string;
  errorMessage?: string;
  screenshotUrl?: string;
  nextSteps?: string[];
}

interface CAPTCHASolution {
  imageUrl: string;
  solution: string;
  confidence: number;
  solvingTime: number;
}
```

### Feedback and Confirmation Service

**Purpose**: Provides user confirmation through TTS and manages status tracking throughout the automation process.

**Key Components**:
- **Confirmation Generator**: Creates user-friendly summaries for approval
- **TTS Service**: Converts text responses to natural speech
- **Status Tracker**: Monitors submission progress and updates
- **Notification Manager**: Sends proactive updates to users

**Interfaces**:
```typescript
interface ConfirmationRequest {
  formData: Record<string, any>;
  schemaId: string;
  language: string;
  userId: string;
}

interface ConfirmationResponse {
  summary: string;
  audioUrl?: string;
  requiresApproval: boolean;
  estimatedTime: number;
}

interface StatusUpdate {
  submissionId: string;
  status: 'submitted' | 'processing' | 'approved' | 'rejected';
  message: string;
  nextAction?: string;
}
```

## Data Models

### User Session Model

```typescript
enum ConversationState {
  idle = 'idle',
  intent_recognition = 'intent_recognition',
  data_collection = 'data_collection',
  confirmation_pending = 'confirmation_pending',
  processing = 'processing',
  completed = 'completed',
  failed = 'failed'
}

type StateTransition = Record<ConversationState, ConversationState[]>;

interface UserSession {
  userId: string;
  phoneNumber: string;
  preferredLanguage: string;
  currentConversation?: {
    intent: string;
    schemaId: string;
    collectedData: Record<string, any>;
    stage: ConversationState;
    validTransitions: ConversationState[];
    lastActivity: Date;
    messageHash?: string; // For idempotency
  };
  userProfile: {
    name?: string;
    location?: string;
    frequentSchemes: string[];
  };
}
```

### Government Scheme Schema Model

```typescript
interface SchemeEligibility {
  schemaId: string;
  rules: Array<{
    field: string;
    operator: 'eq' | 'gt' | 'lt' | 'in' | 'contains';
    value: any;
    priority: number;
  }>;
}

interface GovernmentScheme {
  schemaId: string;
  schemeName: string;
  department: string;
  portalUrl: string;
  description: string;
  eligibilityCriteria: SchemeEligibility;
  requiredDocuments: string[];
  formFields: FormField[];
  keywords: string[];
  supportedLanguages: string[];
  estimatedProcessingTime: number;
  version: string; // For schema evolution
}

interface FormField {
  fieldId: string;
  fieldName: string;
  fieldType: 'text' | 'number' | 'date' | 'dropdown' | 'file';
  required: boolean;
  validation?: ValidationRule[];
  selector: string;
  alternativeSelectors?: string[];
  visualFeatures?: { // For ML-based element detection
    xpath: string;
    cssSelector: string;
    textContent?: string;
    placeholder?: string;
  };
}
```

### Automation Session Model

```typescript
interface AuditTrail {
  trailId: string;
  userId: string;
  timestamp: Date;
  action: string;
  voiceInput?: {
    messageId: string;
    transcription: string;
    confidence: number;
  };
  intentExtraction?: {
    intent: string;
    entities: Record<string, any>;
    schemaId: string;
  };
  formData?: Record<string, any>;
  submissionResult?: {
    referenceNumber: string;
    status: string;
  };
  hash: string; // Tamper-proof verification
}

interface AutomationSession {
  sessionId: string;
  userId: string;
  schemaId: string;
  status: 'initiated' | 'form_filling' | 'captcha_solving' | 'submitted' | 'failed' | 'rolled_back';
  formData: Record<string, any>;
  portalSession?: {
    sessionId: string;
    cookies: string;
    currentUrl: string;
    lastActivity: Date;
    cleanupRequired: boolean; // For rollback procedures
  };
  attempts: number;
  errors: AutomationError[];
  auditTrail: AuditTrail[];
  submissionResult?: {
    referenceNumber: string;
    submissionDate: Date;
    expectedProcessingTime: number;
  };
}

interface AutomationError {
  errorType: 'captcha_failed' | 'form_validation' | 'portal_timeout' | 'network_error' | 'layout_changed';
  errorMessage: string;
  timestamp: Date;
  screenshotUrl?: string;
  retryable: boolean;
  adaptationAttempts?: number; // For layout changes
}
```

### Vector Store Schema Model

```typescript
interface SchemaVector {
  schemaId: string;
  embedding: number[];
  keywords: string[];
  description: string;
  category: string;
  language: string;
}

interface IntentVector {
  intentId: string;
  embedding: number[];
  examples: string[];
  schemaIds: string[];
  confidence_threshold: number;
}
```

Now I need to use the prework tool to analyze the acceptance criteria before writing the Correctness Properties section:
## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Based on the prework analysis of acceptance criteria, the following properties ensure JanSetu's correctness across all operational scenarios:

### Property 1: Voice Message Processing Integrity
*For any* voice message sent via WhatsApp, the Voice_Interface should successfully receive, queue, and maintain message integrity including metadata, regardless of dialect or input type (voice/text).
**Validates: Requirements 1.1, 1.2, 1.5**

### Property 2: Conversation Context Preservation  
*For any* sequence of voice messages from a user, the Voice_Interface should preserve conversation context and message ordering throughout the interaction.
**Validates: Requirements 1.3**

### Property 3: STT Accuracy Standards
*For any* voice input in supported Indian languages, the STT_Engine should achieve word error rates below defined thresholds (15% for Hindi, 25% for regional languages) and implement appropriate fallback mechanisms when primary services fail.
**Validates: Requirements 2.1, 2.2, 2.3**

### Property 4: STT Quality Control
*For any* audio input with poor quality or low confidence transcription, the STT_Engine should detect quality issues and request user clarification or flag uncertain segments appropriately.
**Validates: Requirements 2.4, 2.5**

### Property 5: Semantic Intent Mapping
*For any* colloquial user input, the Intent_Mapper should translate terms to appropriate bureaucratic terminology and map to correct government scheme classifications using semantic alignment.
**Validates: Requirements 3.2**

### Property 6: Multi-Option Intent Handling
*For any* ambiguous user intent that matches multiple schemes, the Intent_Mapper should present ranked options for user selection and ask clarifying questions in the user's preferred language when intent is unclear.
**Validates: Requirements 3.3, 3.4**

### Property 7: Schema Update Integration
*For any* new government scheme added to the system, the Intent_Mapper should incorporate schema updates into the vector store and make them available for intent matching.
**Validates: Requirements 3.5**

### Property 8: Form Automation Accuracy
*For any* identified form fields and extracted user data, the RPA_Bot should populate forms correctly and adapt to portal layout changes using dynamic visual selectors.
**Validates: Requirements 4.1, 4.3**

### Property 9: CAPTCHA Solving Performance
*For any* CAPTCHA encountered during portal automation, the RPA_Bot should solve it using OCR with a success rate of at least 70% (failure rate below 30%).
**Validates: Requirements 4.2**

### Property 10: Retry Logic Implementation
*For any* failed form submission, the RPA_Bot should implement exponential backoff retry logic with up to 3 attempts before escalating to alternative handling.
**Validates: Requirements 4.4**

### Property 11: Multilingual Confirmation System
*For any* extracted form data, the Feedback_System should generate confirmation summaries in the user's preferred language and handle confirmation workflows appropriately.
**Validates: Requirements 5.1, 5.2**

### Property 12: Status Communication
*For any* submission attempt (successful or failed), the Feedback_System should provide appropriate status updates, reference numbers for success, or explanatory guidance for failures.
**Validates: Requirements 5.3, 5.4, 5.5**

### Property 13: Comprehensive Language Support
*For any* user communication in Hindi or major regional Indian languages, the JanSetu_System should process input and generate responses in the same language, maintaining context when users switch languages mid-conversation.
**Validates: Requirements 6.1, 6.2, 6.3**

### Property 14: Text-to-Speech Quality
*For any* text requiring audio conversion, the JanSetu_System should generate natural-sounding speech in the user's language with appropriate quality metrics.
**Validates: Requirements 6.5**

### Property 15: Data Security Implementation
*For any* personal data collected or transmitted, the JanSetu_System should encrypt data in transit and at rest, use secure authentication methods for portal access, and implement secure deletion procedures.
**Validates: Requirements 7.1, 7.3, 7.4**

### Property 16: User Data Deletion Compliance
*For any* user request for data deletion, the JanSetu_System should remove all personal information within 30 days and verify complete removal.
**Validates: Requirements 7.5**

### Property 17: Network Resilience
*For any* network connectivity issues, the JanSetu_System should implement retry mechanisms with exponential backoff and maintain functionality under poor network conditions.
**Validates: Requirements 8.1**

### Property 18: Performance Standards
*For any* voice message under 2 minutes, the system should complete transcription within 30 seconds, and for any concurrent user access, maintain response times under 10 seconds.
**Validates: Requirements 8.2, 8.3**

### Property 19: Fault Tolerance
*For any* system component failure or increasing load, the JanSetu_System should implement graceful degradation, error recovery, and automatic scaling to maintain performance.
**Validates: Requirements 8.4, 8.5**

### Property 20: Government Scheme Coverage
*For any* user inquiry about agricultural or social welfare services, the JanSetu_System should provide access to relevant government schemes (PM-KISAN, pension, healthcare, education) and incorporate new schemes within 30 days of launch.
**Validates: Requirements 9.1, 9.2, 9.3**

### Property 21: Eligibility and Information Accuracy
*For any* scheme eligibility check or information request, the JanSetu_System should provide accurate qualification assessments and current scheme details in the user's preferred language.
**Validates: Requirements 9.4, 9.5**

### Property 22: Comprehensive Error Handling
*For any* system error (transcription failure, automation error, CAPTCHA failure, maintenance), the JanSetu_System should provide appropriate user guidance, fallback options, escalation procedures, and detailed logging while maintaining user-friendly communication.
**Validates: Requirements 10.1, 10.2, 10.3, 10.4, 10.5**

### Property 23: Data Consistency Guarantee
*For any* partially completed automation session that fails, the system should ensure no partial form data remains on government portals and user session state remains consistent.
**Validates: Requirements 4.4, 7.4**

### Property 24: Idempotency Guarantee
*For any* duplicate voice message processing request, the system should produce identical results without duplicate submissions or side effects.
**Validates: Requirements 1.1, 4.1**

### Property 25: Portal Layout Adaptation
*For any* government portal layout change detected during form filling, the RPA_Bot should achieve >90% field mapping success using visual selectors and ML-based element detection within 3 adaptation cycles.
**Validates: Requirements 4.3**

### Property 26: Conversation State Integrity
*For any* conversation transition (intent→data_collection→confirmation→processing), the UserSession should maintain valid state transitions and prevent invalid state access.
**Validates: Requirements 1.3, 5.2**

### Property 27: Audit Trail Completeness
*For any* user interaction or automation session, the system should maintain a complete, tamper-proof audit trail linking voice input → extracted intent → form data → submission result.
**Validates: Requirements 7.1, 7.2**

## Error Handling

### Error Classification and Recovery Strategies

**Transient Errors**: Network timeouts, temporary API unavailability, portal session timeouts
- **Strategy**: Exponential backoff retry with jitter (base delay: 1s, max delay: 30s, max attempts: 3)
- **Fallback**: Switch to alternative service endpoints or manual assistance escalation

**Permanent Errors**: Invalid user data, unsupported scheme types, authentication failures
- **Strategy**: Immediate user notification with specific guidance for resolution
- **Fallback**: Provide manual form completion instructions or contact information

**Quality Errors**: Poor audio quality, low transcription confidence, CAPTCHA solving failures
- **Strategy**: Request user clarification or retry with enhanced processing
- **Fallback**: Human operator assistance for complex cases

**System Errors**: Component failures, database connectivity issues, critical service outages
- **Strategy**: Graceful degradation with reduced functionality
- **Fallback**: Offline mode with message queuing for later processing

### Error Recovery Mechanisms

**Circuit Breaker Pattern**: Implement circuit breakers for external API calls (Bhashini, WhatsApp, government portals) with configurable failure thresholds and recovery timeouts.

**Compensation Actions**: For partially completed automation sessions, implement rollback procedures to clean up portal sessions and notify users of incomplete submissions.

**Dead Letter Queues**: Route failed messages to dead letter queues for manual review and reprocessing, ensuring no user requests are lost.

**Health Monitoring**: Continuous monitoring of all system components with automated alerting and self-healing capabilities where possible.

## Testing Strategy

### Dual Testing Approach

JanSetu requires both unit testing and property-based testing to ensure comprehensive coverage across the complex voice AI and RPA pipeline.

**Unit Tests** focus on:
- Specific examples of intent mapping (e.g., "crop damage" → "Flood Category B")
- Edge cases like oversized audio files, poor network conditions
- Integration points between services (WhatsApp → STT → Intent → RPA → Feedback)
- Error conditions and fallback mechanisms
- CAPTCHA solving with known test images
- Specific government scheme form structures

**Property Tests** focus on:
- Universal properties that hold across all inputs and scenarios
- Comprehensive input coverage through randomization
- Voice message processing integrity across dialects
- STT accuracy across language variations
- Intent mapping consistency across colloquial variations
- Form automation reliability across portal changes
- Performance characteristics under varying loads

### Property-Based Testing Configuration

**Testing Framework**: Use Hypothesis (Python) for property-based testing with minimum 100 iterations per property test.

**High Priority Property Tests (Week 1)**:
- **Property 3 (STT Accuracy)**: Generate 1000+ dialect audio samples across Hindi and regional languages
- **Property 5 (Semantic Mapping)**: Fuzz test "crop damage" → schema classification with colloquial variations
- **Property 9 (CAPTCHA Solving)**: Test with 500+ CAPTCHA images across government portal types

**Medium Priority Property Tests (Week 2)**:
- **Property 8 (Form Accuracy)**: Portal layout mutation testing with dynamic selector adaptation
- **Property 17 (Network Resilience)**: Simulate rural 2G network conditions with packet loss

**Test Data Generation**:
- **Audio Generators**: Synthetic voice samples in multiple Indian languages and dialects
- **Intent Generators**: Colloquial phrase variations for government service requests  
- **Form Data Generators**: Valid and invalid user information combinations
- **Portal Layout Generators**: Simulated government portal variations for RPA testing

**Chaos Engineering Tests**:
- Bhashini outage simulation (Property 3 fallback validation)
- Portal downtime injection (Property 10 retry validation)
- WhatsApp rate limiting (Property 1 integrity under throttling)

**Contract Testing**:
- WhatsApp Business API contract tests with schema validation
- Bhashini API response contract verification
- Government portal response contract fuzzing

**Property Test Tagging**: Each property test must reference its design document property using the format:
**Feature: jansetu, Property {number}: {property_text}**

**Performance Testing**: Load testing with simulated rural network conditions, concurrent user scenarios, and government portal response variations.

**Integration Testing**: End-to-end testing with WhatsApp sandbox, Bhashini staging APIs, and mock government portals to validate complete user journeys.

### Test Environment Strategy

**Staging Environment**: Mirror production with sanitized government portal access and test user accounts for safe automation testing.

**Mock Services**: Implement mock versions of Bhashini, WhatsApp, and government portals for isolated unit testing and CI/CD pipeline integration.

**Dialect Testing**: Collaborate with native speakers for dialect-specific audio sample collection and validation of transcription accuracy across regional variations.