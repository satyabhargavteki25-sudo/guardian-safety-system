"""
Configuration settings for Guardian Safety System
"""

import os
from dataclasses import dataclass, field
from typing import List
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    """Main settings class"""
    # Telegram
    telegram_bot_token: str = "8134358449:AAEIBDSyQ_lIIC0uTSQ6ZWgIJHFcqSKlqMc"
    telegram_chat_id: str = "6603485937"
    user_id: str = "8333879474"
    parent_phone: str = "8688856097"
    
    # Ollama
    ollama_url: str = "http://localhost:11434/api/generate"
    ollama_model: str = "llama3.2:3b"
    
    # Alert
    alert_cooldown: int = 30
    distress_threshold: int = 50
    
    # Database
    db_path: str = "guardian.db"
    
    # Audio
    energy_threshold: int = 1500
    pause_threshold: float = 1.0
    
    # Distress Keywords
    distress_keywords: List[str] = field(default_factory=lambda: [
        "die", "suicide", "kill", "kill myself", "want to die",
        "end my life", "no reason to live", "worthless", "hopeless",
        "depressed", "sad", "lonely", "anxiety", "anxious", "scared",
        "panic", "stress", "crying", "pain", "help", "emergency",
        "save me", "danger", "hurt", "bleeding", "attack",
        "bully", "bullying", "harass", "abuse", "alone",
        "khatam", "marna", "akela", "tension", "fear"
    ])
    
    # Emergency Phrases
    emergency_phrases: List[str] = field(default_factory=lambda: [
        "i want to die", "kill myself", "end my life", 
        "help me please", "someone help me", "i need help", 
        "save me", "emergency"
    ])


# Global settings instance
settings = Settings()
