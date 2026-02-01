"""
Database configuration and initialization for JanSetu
"""

import sqlite3
import aiosqlite
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger

from src.config import settings
import json


class DatabaseManager:
    """SQLite database manager for JanSetu"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.DATABASE_URL.replace("sqlite:///", "")
    
    async def init_database(self):
        """Initialize database with required tables"""
        async with aiosqlite.connect(self.db_path) as db:
            # Users table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id TEXT UNIQUE NOT NULL,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    phone_number TEXT,
                    preferred_language TEXT DEFAULT 'hindi',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # User sessions table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    session_id TEXT UNIQUE NOT NULL,
                    conversation_state TEXT DEFAULT 'idle',
                    current_intent TEXT,
                    current_scheme_id TEXT,
                    collected_data TEXT, -- JSON string
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Extracted data table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS extracted_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    user_id INTEGER NOT NULL,
                    audio_file_path TEXT,
                    extracted_json TEXT, -- JSON string
                    confidence_score REAL,
                    processing_time REAL,
                    gemini_response TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Automation sessions table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS automation_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    user_id INTEGER NOT NULL,
                    scheme_id TEXT NOT NULL,
                    portal_url TEXT,
                    form_data TEXT, -- JSON string
                    status TEXT DEFAULT 'initiated',
                    attempts INTEGER DEFAULT 0,
                    error_log TEXT,
                    submission_result TEXT, -- JSON string
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Government schemes table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS government_schemes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scheme_id TEXT UNIQUE NOT NULL,
                    scheme_name TEXT NOT NULL,
                    department TEXT,
                    portal_url TEXT,
                    description TEXT,
                    keywords TEXT, -- JSON array
                    form_fields TEXT, -- JSON array
                    eligibility_criteria TEXT, -- JSON object
                    supported_languages TEXT, -- JSON array
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Audit trail table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS audit_trail (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    session_id TEXT,
                    action TEXT NOT NULL,
                    details TEXT, -- JSON string
                    ip_address TEXT,
                    user_agent TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Create indexes for better performance
            await db.execute("CREATE INDEX IF NOT EXISTS idx_users_telegram_id ON users(telegram_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON user_sessions(user_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_sessions_session_id ON user_sessions(session_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_extracted_data_session_id ON extracted_data(session_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_automation_sessions_user_id ON automation_sessions(user_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_schemes_scheme_id ON government_schemes(scheme_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_audit_trail_user_id ON audit_trail(user_id)")
            
            await db.commit()
            logger.info("✅ Database tables created successfully")
    
    async def get_user_by_telegram_id(self, telegram_id: str) -> Optional[Dict[str, Any]]:
        """Get user by Telegram ID"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None
    
    async def create_user(self, telegram_id: str, username: str = None, 
                         first_name: str = None, last_name: str = None) -> int:
        """Create a new user"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                INSERT INTO users (telegram_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
            """, (telegram_id, username, first_name, last_name))
            await db.commit()
            return cursor.lastrowid
    
    async def get_or_create_user(self, telegram_id: str, username: str = None,
                                first_name: str = None, last_name: str = None) -> Dict[str, Any]:
        """Get existing user or create new one"""
        user = await self.get_user_by_telegram_id(telegram_id)
        if not user:
            user_id = await self.create_user(telegram_id, username, first_name, last_name)
            user = await self.get_user_by_telegram_id(telegram_id)
        return user
    
    async def create_session(self, user_id: int, session_id: str) -> bool:
        """Create a new user session"""
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute("""
                    INSERT INTO user_sessions (user_id, session_id, conversation_state)
                    VALUES (?, ?, 'idle')
                """, (user_id, session_id))
                await db.commit()
                return True
            except sqlite3.IntegrityError:
                return False
    
    async def update_session_state(self, session_id: str, state: str, 
                                  intent: str = None, scheme_id: str = None,
                                  collected_data: str = None) -> bool:
        """Update session state"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE user_sessions 
                SET conversation_state = ?, current_intent = ?, 
                    current_scheme_id = ?, collected_data = ?,
                    last_activity = CURRENT_TIMESTAMP
                WHERE session_id = ?
            """, (state, intent, scheme_id, collected_data, session_id))
            await db.commit()
            return True
    
    async def save_extracted_data(self, session_id: str, user_id: int,
                                 audio_file_path: str, extracted_json: str,
                                 confidence_score: float, processing_time: float,
                                 gemini_response: str) -> int:
        """Save extracted data from Gemini processing"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                INSERT INTO extracted_data 
                (session_id, user_id, audio_file_path, extracted_json, 
                 confidence_score, processing_time, gemini_response)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (session_id, user_id, audio_file_path, extracted_json,
                  confidence_score, processing_time, gemini_response))
            await db.commit()
            return cursor.lastrowid
    
    async def log_audit_trail(self, user_id: int, action: str, details: str,
                             session_id: str = None, ip_address: str = None,
                             user_agent: str = None) -> bool:
        """Log audit trail entry"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO audit_trail 
                (user_id, session_id, action, details, ip_address, user_agent)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, session_id, action, details, ip_address, user_agent))
            await db.commit()
            return True

    async def get_session_by_id(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by session ID"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM user_sessions WHERE session_id = ?", (session_id,)
            )
            row = await cursor.fetchone()
            if row:
                session_data = dict(row)
                if session_data.get('collected_data'):
                    session_data['collected_data'] = json.loads(session_data['collected_data'])
                return session_data
            return None

    async def get_active_session_by_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get active session for user"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT * FROM user_sessions 
                WHERE user_id = ? AND conversation_state != 'completed' AND conversation_state != 'failed'
                ORDER BY last_activity DESC LIMIT 1
            """, (user_id,))
            row = await cursor.fetchone()
            if row:
                session_data = dict(row)
                if session_data.get('collected_data'):
                    session_data['collected_data'] = json.loads(session_data['collected_data'])
                return session_data
            return None

    async def create_automation_session(self, session_id: str, user_id: int, 
                                       scheme_id: str, portal_url: str, 
                                       form_data: Dict[str, Any]) -> int:
        """Create automation session"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                INSERT INTO automation_sessions 
                (session_id, user_id, scheme_id, portal_url, form_data, status)
                VALUES (?, ?, ?, ?, ?, 'initiated')
            """, (session_id, user_id, scheme_id, portal_url, json.dumps(form_data)))
            await db.commit()
            return cursor.lastrowid

    async def update_automation_session(self, session_id: str, status: str,
                                       attempts: int = None, error_log: str = None,
                                       submission_result: Dict[str, Any] = None) -> bool:
        """Update automation session"""
        async with aiosqlite.connect(self.db_path) as db:
            if submission_result:
                submission_result = json.dumps(submission_result)
            
            await db.execute("""
                UPDATE automation_sessions 
                SET status = ?, attempts = COALESCE(?, attempts), 
                    error_log = COALESCE(?, error_log),
                    submission_result = COALESCE(?, submission_result),
                    updated_at = CURRENT_TIMESTAMP
                WHERE session_id = ?
            """, (status, attempts, error_log, submission_result, session_id))
            await db.commit()
            return True

    async def get_government_schemes(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get government schemes"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            query = "SELECT * FROM government_schemes"
            if active_only:
                query += " WHERE is_active = TRUE"
            query += " ORDER BY scheme_name"
            
            cursor = await db.execute(query)
            rows = await cursor.fetchall()
            
            schemes = []
            for row in rows:
                scheme_data = dict(row)
                # Parse JSON fields
                for field in ['keywords', 'form_fields', 'eligibility_criteria', 'supported_languages']:
                    if scheme_data.get(field):
                        scheme_data[field] = json.loads(scheme_data[field])
                schemes.append(scheme_data)
            
            return schemes

    async def add_government_scheme(self, scheme_data: Dict[str, Any]) -> int:
        """Add government scheme"""
        async with aiosqlite.connect(self.db_path) as db:
            try:
                cursor = await db.execute("""
                    INSERT INTO government_schemes 
                    (scheme_id, scheme_name, department, portal_url, description,
                     keywords, form_fields, eligibility_criteria, supported_languages)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    scheme_data['scheme_id'],
                    scheme_data['scheme_name'],
                    scheme_data['department'],
                    scheme_data['portal_url'],
                    scheme_data['description'],
                    json.dumps(scheme_data['keywords']),
                    json.dumps(scheme_data['form_fields']),
                    json.dumps(scheme_data['eligibility_criteria']),
                    json.dumps(scheme_data['supported_languages'])
                ))
                await db.commit()
                return cursor.lastrowid
            except sqlite3.IntegrityError:
                # Scheme already exists
                return 0

    async def get_user_stats(self, user_id: int) -> Dict[str, Any]:
        """Get user statistics"""
        async with aiosqlite.connect(self.db_path) as db:
            # Count sessions
            cursor = await db.execute(
                "SELECT COUNT(*) as session_count FROM user_sessions WHERE user_id = ?", 
                (user_id,)
            )
            session_count = (await cursor.fetchone())[0]
            
            # Count successful automations
            cursor = await db.execute(
                "SELECT COUNT(*) as success_count FROM automation_sessions WHERE user_id = ? AND status = 'submitted'", 
                (user_id,)
            )
            success_count = (await cursor.fetchone())[0]
            
            # Get last activity
            cursor = await db.execute(
                "SELECT MAX(last_activity) as last_activity FROM user_sessions WHERE user_id = ?", 
                (user_id,)
            )
            last_activity = (await cursor.fetchone())[0]
            
            return {
                "session_count": session_count,
                "success_count": success_count,
                "last_activity": last_activity
            }

    async def cleanup_old_sessions(self, days_old: int = 7) -> int:
        """Clean up old completed sessions"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                DELETE FROM user_sessions 
                WHERE conversation_state IN ('completed', 'failed') 
                AND datetime(last_activity) < datetime('now', '-{} days')
            """.format(days_old))
            await db.commit()
            return cursor.rowcount


# Global database manager instance
db_manager = DatabaseManager()

async def init_db():
    """Initialize database"""
    await db_manager.init_database()
    logger.info("✅ Database initialized successfully")