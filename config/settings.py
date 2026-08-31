"""
Configuration settings for Safety System
"""

import os
from dataclasses import dataclass
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()


@dataclass
class TelegramConfig:
    """Telegram configuration"""
    bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")
    user_id: str = os.getenv("USER_ID", "")
    parent_phone: str = os.getenv("PARENT_PHONE", "")


@dataclass
class OllamaConfig:
    """Ollama configuration"""
    url: str = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
    model: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    temperature: float = 0.7
    max_tokens: int = 300
    timeout: int = 60


@dataclass
class AlertConfig:
    """Alert configuration"""
    cooldown_seconds: int = 30
    max_retries: int = 3
    distress_threshold: int = 50
    high_risk_threshold: int = 70


@dataclass
class AudioConfig:
    """Audio configuration"""
    energy_threshold: int = 1500
    pause_threshold: float = 1.0
    dynamic_energy: bool = True
    listen_timeout: int = 5
    phrase_time_limit: int = 10


@dataclass
class DatabaseConfig:
    """Database configuration"""
    path: str = os.getenv("DB_PATH", "guardian.db")


@dataclass
class Settings:
    """Main settings class"""
    telegram: TelegramConfig = TelegramConfig()
    ollama: OllamaConfig = OllamaConfig()
    alert: AlertConfig = AlertConfig()
    audio: AudioConfig = AudioConfig()
    database: DatabaseConfig = DatabaseConfig()
    
    # Monitoring Keywords
    distress_keywords: List[str] = None
    
    # Emergency Phrases
    emergency_phrases: List[str] = None
    
    def __post_init__(self):
        # Define monitoring keywords related to safety and assistance
        self.distress_keywords = [
            "help", "emergency", "save", "danger", 
            "hurt", "attack", "scared", "fear"
        ]
        
        # Define specific phrases for immediate attention
        self.emergency_phrases = [
            "help me please", "i need help", "emergency"
        ]


# Global settings instance
settings = Settings()
