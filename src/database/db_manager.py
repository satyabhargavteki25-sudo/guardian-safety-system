"""
Database manager for Guardian
"""

import sqlite3
import datetime
from typing import Dict, Optional


class DatabaseManager:
    """Manages database operations for Guardian"""
    
    def __init__(self, db_path: str = "guardian.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self) -> None:
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Safety knowledge table
        c.execute('''CREATE TABLE IF NOT EXISTS safety_knowledge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT, content TEXT, keywords TEXT,
            safety_advice TEXT, responses TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Chat history table
        c.execute('''CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT, emotion TEXT, distress_level INTEGER,
            risk_category TEXT, source TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Alerts table
        c.execute('''CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trigger_word TEXT, context TEXT, emotion TEXT,
            distress_level INTEGER, risk_category TEXT,
            source TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )''')
        
        conn.commit()
        conn.close()
        print(f"Database initialized at {self.db_path}")
    
    def save_chat_history(self, text: str, analysis: Dict, source: str) -> None:
        """Save chat history to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('''
                INSERT INTO chat_history (text, emotion, distress_level, risk_category, source)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                text[:500],
                analysis.get('emotion', 'unknown'),
                analysis.get('distress_level', 0),
                analysis.get('risk_category', 'Safe'),
                source
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Database error: {e}")
    
    def save_alert(self, trigger_word: str, context: str, emotion: str,
                   distress_level: int, risk_category: str, source: str) -> None:
        """Save alert to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('''
                INSERT INTO alerts (trigger_word, context, emotion, distress_level, risk_category, source)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                trigger_word[:100],
                context[:500],
                emotion,
                distress_level,
                risk_category,
                source
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Database error: {e}")
