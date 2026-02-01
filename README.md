# JanSetu - Voice AI for Rural Government Services

JanSetu is a voice AI and RPA system that bridges India's digital divide by enabling rural users to access government services through Telegram voice messages. The system employs a streamlined three-layer architecture optimized for hackathon development.

## 🚀 Features

- **Voice Interface**: Telegram bot for voice message processing
- **Direct Audio Processing**: Google Gemini 1.5 Flash for audio-to-JSON conversion
- **RPA Automation**: Selenium-based government portal form filling
- **Multilingual Support**: Hindi and English support
- **CAPTCHA Solving**: OCR-based CAPTCHA recognition
- **Real-time Status**: Live updates on form submission progress

## 🏗️ Architecture

### 3-Layer Streamlined Architecture

1. **Layer 1 - Telegram Interface**: Voice message reception and conversation management
2. **Layer 2 - Gemini Processing**: Direct audio-to-structured data conversion
3. **Layer 3 - RPA Execution**: Automated government portal interactions

## 🛠️ Tech Stack

- **Backend**: FastAPI, Python 3.8+
- **Database**: SQLite (for rapid development)
- **Bot Framework**: python-telegram-bot
- **AI Processing**: Google Gemini 1.5 Flash API
- **Web Automation**: Selenium WebDriver
- **OCR**: Tesseract
- **Audio Processing**: ffmpeg (fallback)

## 📋 Prerequisites

- Python 3.8 or higher
- ffmpeg (for audio format conversion)
- Chrome/Chromium browser (for Selenium)

### Install ffmpeg

```bash
# Windows (using Chocolatey)
choco install ffmpeg

# macOS (using Homebrew)
brew install ffmpeg

# Linux (Ubuntu/Debian)
sudo apt install ffmpeg
```

## 🚀 Quick Start

### Option 1: One-Command Deployment

```bash
python deploy.py
```

This will automatically:
- Install all dependencies
- Set up the database
- Populate government schemes
- Run all tests
- Provide next steps

### Option 2: Manual Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Setup application
python setup.py

# 3. Run tests
python test_runner.py

# 4. Start application
python main.py
```

## 📱 Usage

1. Start a conversation with your Telegram bot
2. Send a voice message describing your government service need
3. The bot will extract your details and suggest appropriate schemes
4. Confirm the extracted information
5. The system will automatically fill and submit government forms
6. Receive status updates and confirmation

### Example Voice Message

*"Namaste, mera naam Ram Kumar hai. Mera Aadhaar number 1234-5678-9012 hai. Mere khet mein flood ke wajah se nuksan hua hai. Kya koi scheme hai jo meri madad kar sake?"*

## 🧪 Testing

### Run All Tests
```bash
python test_runner.py
```

### Run Property-Based Tests Only
```bash
python test_runner.py property
```

### Run Specific Test Categories
```bash
# Telegram bot tests
pytest tests/test_telegram_bot.py -v

# Gemini service tests  
pytest tests/test_gemini_service.py -v

# RPA service tests
pytest tests/test_rpa_service.py -v

# Integration tests
pytest tests/test_integration.py -v
```

### Test Coverage
The test suite includes:
- **Property-based tests**: 12 core properties validated with Hypothesis
- **Integration tests**: End-to-end workflow testing
- **Unit tests**: Component-specific functionality
- **Error handling tests**: Failure scenario validation

## 📊 API Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /api/v1/health` - Detailed health check
- `POST /api/v1/webhook/telegram` - Telegram webhook
- `GET /api/v1/schemes` - Available government schemes
- `GET /api/v1/stats` - Application statistics

## 🔧 Development

### Project Structure

```
jansetu/
├── src/
│   ├── api/           # API routes and endpoints
│   ├── telegram_bot/  # Telegram bot implementation (to be created)
│   ├── gemini/        # Gemini API integration (to be created)
│   ├── rpa/           # RPA automation (to be created)
│   ├── config.py      # Configuration settings
│   ├── database.py    # Database operations
│   ├── models.py      # Pydantic models
│   └── utils.py       # Utility functions
├── storage/
│   ├── audio/         # Audio file storage
│   └── temp/          # Temporary files
├── tests/             # Test files (to be created)
├── main.py            # Application entry point
└── requirements.txt   # Dependencies
```

### Adding New Features

1. Create feature branch
2. Implement feature with tests
3. Update documentation
4. Submit pull request

## 🎯 Hackathon Optimizations

- **Simplified Architecture**: 3 layers instead of 5
- **Direct Processing**: Gemini handles audio → JSON in one step
- **Lightweight Database**: SQLite for faster setup
- **Minimal Dependencies**: Reduced external services
- **Focused Testing**: Essential tests only

## 🔐 Security

- Aadhaar numbers are encrypted at rest
- Secure API key management
- Audit trail for all operations
- Temporary file cleanup
- Input validation and sanitization

## 📈 Monitoring

- Health check endpoints
- Processing metrics logging
- Error tracking and reporting
- Performance monitoring

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Contact the development team

## 🎉 Acknowledgments

- Google Gemini API for multimodal AI capabilities
- Telegram Bot API for messaging platform
- Open source community for tools and libraries

---

**JanSetu** - Bridging the digital divide, one voice message at a time. 🇮🇳