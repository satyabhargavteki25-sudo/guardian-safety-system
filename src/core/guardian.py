"""
Main Guardian class - orchestrates the safety monitoring system
"""

import sys
import time
import os
import signal
from typing import Optional
from datetime import datetime

from config.settings import settings
from src.database.db_manager import DatabaseManager
from src.ai.rag_system import RAGSystem
from src.ai.ollama_client import OllamaClient
from src.analysis.pattern_recognizer import PatternRecognizer
from src.alerts.telegram import TelegramAlert
from src.audio.listener import AudioListener
from src.utils.logger import Logger
from src.utils.helpers import get_location, take_screenshot, take_camera_photo


class Guardian:
    """Main Guardian safety monitoring system"""
    
    def __init__(self):
        """Initialize Guardian with all components"""
        self.logger = Logger("guardian")
        self.running = True
        self.last_alert_time = 0
        
        # Initialize components
        self.db = DatabaseManager(settings.database.path)
        self.rag_system = RAGSystem()
        self.ollama_client = OllamaClient(settings.ollama)
        self.pattern_recognizer = PatternRecognizer()
        self.telegram_alert = TelegramAlert(
            settings.telegram.bot_token,
            settings.telegram.chat_id
        )
        
        # Audio listener
        self.audio_listener = None
        if self._check_audio_available():
            self.audio_listener = AudioListener(self.on_audio_detected)
        
        # Keyboard buffer
        self.keyboard_buffer = []
        self.word_buffer = []
        
        # Check Ollama
        if not self.ollama_client.is_running():
            self.logger.warning("?? Ollama is not running. Start with: ollama serve")
        
        self.logger.info("??? Guardian initialized successfully")
    
    def _check_audio_available(self) -> bool:
        """Check if audio libraries are available"""
        try:
            import speech_recognition as sr
            return True
        except ImportError:
            return False
    
    def on_audio_detected(self, text: str, source: str = "audio") -> None:
        """Callback for audio detection"""
        self.logger.info(f"?? Audio detected: {text[:50]}...")
        self.process_text(text, source)
    
    def on_key_press(self, key) -> None:
        """Handle keyboard key press events"""
        try:
            if hasattr(key, 'char') and key.char:
                char = key.char
                self.keyboard_buffer.append(char)
                
                # Process word on space or punctuation
                if char in [' ', '\n', '.', ',', '!', '?']:
                    if self.keyboard_buffer:
                        word = ''.join(self.keyboard_buffer).strip().lower()
                        self.keyboard_buffer = []
                        if word and len(word) > 1:
                            self.word_buffer.append(word)
                            self.process_text(word, "keyboard")
                            
                            # Process sentence every few words
                            if len(self.word_buffer) >= 3:
                                sentence = ' '.join(self.word_buffer[-5:])
                                self.process_text(sentence, "keyboard")
                
                # Buffer overflow protection
                if len(self.keyboard_buffer) > 50:
                    text = ''.join(self.keyboard_buffer).lower()
                    self.process_text(text, "keyboard")
                    self.keyboard_buffer = []
                    
            elif hasattr(key, 'name') and key.name == 'space':
                if self.keyboard_buffer:
                    word = ''.join(self.keyboard_buffer).strip().lower()
                    self.keyboard_buffer = []
                    if word:
                        self.word_buffer.append(word)
                        self.process_text(word, "keyboard")
                        
        except Exception as e:
            self.logger.error(f"Key press error: {e}")
    
    def process_text(self, text: str, source: str) -> None:
        """Process text for distress signals"""
        # Check for distress keywords
        triggered = False
        text_lower = text.lower()
        
        for keyword in settings.distress_keywords:
            if keyword in text_lower:
                triggered = True
                self.logger.info(f"?? {source} detected: '{keyword}'")
                break
        
        # Full analysis for triggered or longer texts
        if triggered or len(text) > 5:
            self._perform_full_analysis(text, source, triggered)
    
    def _perform_full_analysis(self, text: str, source: str, triggered: bool) -> None:
        """Perform complete analysis with RAG and patterns"""
        # RAG Analysis
        analysis = self.rag_system.analyze_text(text)
        distress = analysis.get('distress_level', 0)
        risk = analysis.get('risk_level', 'low')
        risk_category = analysis.get('risk_category', 'Safe')
        safety_tip = analysis.get('safety_tip', '')
        
        # Pattern Analysis
        patterns = self.pattern_recognizer.analyze(
            text,
            analysis.get('emotion', 'calm'),
            distress
        )
        
        # Log analysis
        self.logger.info(f"?? ANALYSIS: Distress: {distress}%, Risk: {risk}, Category: {risk_category}")
        
        # Determine if intervention needed
        needs_intervention = (
            analysis.get('needs_intervention', False) or
            patterns.get('needs_intervention', False) or
            distress > settings.alert.distress_threshold or
            risk in ['high', 'critical'] or
            triggered
        )
        
        # Save to database
        self.db.save_chat_history(text, analysis, source)
        
        # Trigger alert if needed
        if needs_intervention:
            self._trigger_alert(text, source, analysis, patterns, risk_category, safety_tip)
    
    def _trigger_alert(self, text: str, source: str, analysis: dict,
                       patterns: dict, risk_category: str, safety_tip: str) -> None:
        """Trigger an alert with evidence"""
        current_time = time.time()
        if current_time - self.last_alert_time < settings.alert.cooldown_seconds:
            cooldown_remaining = int(settings.alert.cooldown_seconds - 
                                   (current_time - self.last_alert_time))
            self.logger.info(f"? Alert cooldown: {cooldown_remaining}s")
            return
        
        self.last_alert_time = current_time
        
        # Collect evidence
        screenshot = take_screenshot()
        camera_photo = take_camera_photo()
        location = get_location()
        
        # Build alert message
        emotion = analysis.get('emotion', 'unknown')
        distress = analysis.get('distress_level', 0)
        risk = analysis.get('risk_level', 'low')
        
        message = f"""
??? <b>?? GUARDIAN ALERT - {risk_category}</b>

?? User: {settings.telegram.user_id}
? Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
?? Emotion: {emotion.upper()}
?? Distress: {distress}%
?? Risk: {risk.upper()}
?? Category: {risk_category}
?? Source: {source.upper()}
?? Text: {text[:200]}

?? <b>Action:</b> {safety_tip}

?? <b>IMMEDIATE ATTENTION REQUIRED!</b>
        """
        
        self.logger.info(f"?? ALERT: {risk_category} from {source} (Distress: {distress}%)")
        
        # Send alert with evidence
        images = [img for img in [screenshot, camera_photo] if img]
        self.telegram_alert.send_alert_with_evidence(message, images)
        
        # Save alert to database
        self.db.save_alert(
            trigger_word=text[:50],
            context=text,
            emotion=emotion,
            distress_level=distress,
            risk_category=risk_category,
            source=source
        )
        
        # Clean up images
        for img in images:
            try:
                if os.path.exists(img):
                    os.remove(img)
            except:
                pass
    
    def start(self) -> None:
        """Start the system monitoring pipelines"""
        self.logger.info("?? Starting safety system loops...")
        if self.audio_listener:
            self.audio_listener.start()
        
        # Keep process alive loop
        try:
            while self.running:
                time.sleep(1)
        except (KeyboardInterrupt, SystemExit):
            self.stop()
            
    def stop(self) -> None:
        """Gracefully stop background activities"""
        self.logger.info("?? Shutting down safety loops...")
        self.running = False
        if self.audio_listener:
            self.audio_listener.stop()
