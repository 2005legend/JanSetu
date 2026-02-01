#!/bin/bash
# JanSetu Docker Entrypoint Script
# Handles initialization and startup

set -e

echo "🇮🇳 Starting JanSetu - Voice AI for Rural Government Services"
echo "=================================================="

# Function to wait for dependencies
wait_for_service() {
    local host=$1
    local port=$2
    local service=$3
    
    echo "⏳ Waiting for $service to be ready..."
    while ! nc -z $host $port; do
        sleep 1
    done
    echo "✅ $service is ready!"
}

# Create necessary directories
echo "📁 Creating storage directories..."
mkdir -p storage/audio storage/temp
chmod 755 storage/audio storage/temp

# Wait for database if using PostgreSQL
if [[ "$DATABASE_URL" == postgresql* ]]; then
    DB_HOST=$(echo $DATABASE_URL | sed -n 's/.*@\([^:]*\):.*/\1/p')
    DB_PORT=$(echo $DATABASE_URL | sed -n 's/.*:\([0-9]*\)\/.*/\1/p')
    wait_for_service $DB_HOST $DB_PORT "PostgreSQL"
fi

# Wait for Redis if configured
if [[ -n "$REDIS_URL" ]]; then
    REDIS_HOST=$(echo $REDIS_URL | sed -n 's/.*@\([^:]*\):.*/\1/p')
    REDIS_PORT=$(echo $REDIS_URL | sed -n 's/.*:\([0-9]*\)/\1/p')
    wait_for_service $REDIS_HOST $REDIS_PORT "Redis"
fi

# Run database migrations/initialization
echo "🗄️ Initializing database..."
python -c "
import asyncio
from src.database import init_db
from src.schemes_data import populate_initial_schemes
from src.database import db_manager

async def init():
    await init_db()
    await populate_initial_schemes(db_manager)
    print('✅ Database initialized successfully')

asyncio.run(init())
"

# Validate configuration
echo "🔧 Validating configuration..."
python -c "
from src.config import settings
print(f'✅ Configuration loaded')
print(f'   - Debug mode: {settings.DEBUG}')
print(f'   - Log level: {settings.LOG_LEVEL}')
print(f'   - Database: {settings.DATABASE_URL}')
print(f'   - Telegram bot: {\"Configured\" if settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_BOT_TOKEN != \"your_telegram_bot_token_here\" else \"Not configured\"}')
print(f'   - Gemini API: {\"Configured\" if settings.GEMINI_API_KEY else \"Not configured\"}')
"

# Test critical services
echo "🧪 Testing critical services..."
python -c "
import asyncio
from src.gemini import GeminiService

async def test_services():
    try:
        gemini = GeminiService()
        print('✅ Gemini service initialized')
    except Exception as e:
        print(f'⚠️ Gemini service warning: {e}')

asyncio.run(test_services())
"

echo "🚀 Starting JanSetu application..."
echo "=================================================="

# Execute the main command
exec "$@"