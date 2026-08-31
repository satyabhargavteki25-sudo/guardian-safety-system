"""
Main Guardian class - WITH LOCATION IN ALERTS
"""

import sys
import time
from datetime import datetime
import threading

from config.settings import settings
from src.database.db_manager import DatabaseManager
from src.ai.rag_system import RAGSystem
from src.analysis.pattern_recognizer import PatternRecognizer
from src.alerts.telegram import TelegramAlert
from src.audio.listener import AudioListener
from src.utils.logger import Logger
from src.utils.helpers import get_location, get_location_text, take_screenshot, take_camera_photo


class Guardian:
    """Main Guardian safety monitoring system"""
    
    def __init__(self):
        self.logger = Logger("guardian")
        self.running = True
        self.last_alert_time = 0
        
        # Initialize components
        print("Initializing Database...")
        self.db = DatabaseManager(settings.db_path)
        
        print("Initializing RAG System...")
        self.rag_system = RAGSystem()
        
        print("Initializing Pattern Recognizer...")
        self.pattern_recognizer = PatternRecognizer()
        
        print("Initializing Telegram Alert...")
        self.telegram_alert = TelegramAlert(
            settings.telegram_bot_token,
            settings.telegram_chat_id
        )
        
        # Audio listener
        self.audio_listener = None
        try:
            import speech_recognition as sr
            self.audio_listener = AudioListener(self.on_audio_detected)
            print("Audio loaded")
        except Exception as e:
            print(f"Audio not available: {e}")
        
        # Keyboard buffer
        self.keyboard_buffer = []
        self.word_buffer = []
        self.last_word_time = 0
        self.keyboard_listener = None
        
        self.logger.info("Guardian initialized successfully")
    
    def on_audio_detected(self, text: str, source: str = "audio") -> None:
        self.logger.info(f"Audio detected: {text[:50]}...")
        self.process_text(text, source)
    
    def on_key_press(self, key) -> None:
        """Handle keyboard key press events"""
        try:
            from pynput.keyboard import Key
            
            # Handle character keys
            if hasattr(key, 'char') and key.char:
                char = key.char
                self.keyboard_buffer.append(char)
                
                # Process word on space or punctuation
                if char in [' ', '\n', '.', ',', '!', '?']:
                    if self.keyboard_buffer:
                        # Remove the space/punctuation from the word
                        word = ''.join(self.keyboard_buffer[:-1]).strip().lower()
                        self.keyboard_buffer = []  # Reset buffer
                        
                        if word and len(word) > 1:
                            self.word_buffer.append(word)
                            print(f"⌨️ Word: {word}")
                            self.process_text(word, "keyboard")
                            
                            # Process sentence if we have enough words
                            if len(self.word_buffer) >= 3:
                                sentence = ' '.join(self.word_buffer[-5:])
                                print(f"📝 Sentence: {sentence}")
                                self.process_text(sentence, "keyboard")
                
                # Also check if buffer gets too long
                if len(self.keyboard_buffer) > 20 and not any(c in self.keyboard_buffer for c in [' ', '\n']):
                    word = ''.join(self.keyboard_buffer).strip().lower()
                    self.keyboard_buffer = []
                    if word and len(word) > 2:
                        self.word_buffer.append(word)
                        print(f"⌨️ Word: {word}")
                        self.process_text(word, "keyboard")
                    
            # Handle space key separately
            elif hasattr(key, 'name') and key.name == 'space':
                if self.keyboard_buffer:
                    word = ''.join(self.keyboard_buffer).strip().lower()
                    self.keyboard_buffer = []
                    if word and len(word) > 1:
                        self.word_buffer.append(word)
                        print(f"⌨️ Word: {word}")
                        self.process_text(word, "keyboard")
                        
            # Handle enter key - process full sentence
            elif hasattr(key, 'name') and key.name == 'enter':
                if self.keyboard_buffer:
                    word = ''.join(self.keyboard_buffer).strip().lower()
                    self.keyboard_buffer = []
                    if word and len(word) > 1:
                        self.word_buffer.append(word)
                        print(f"⌨️ Word: {word}")
                        self.process_text(word, "keyboard")
                        
                # Process all buffered words as a sentence
                if len(self.word_buffer) > 0:
                    sentence = ' '.join(self.word_buffer)
                    print(f"📝 Full Sentence: {sentence}")
                    self.process_text(sentence, "keyboard")
                    self.word_buffer = []  # Clear buffer after processing
                        
        except Exception as e:
            self.logger.error(f"Key press error: {e}")
    
    def process_text(self, text: str, source: str) -> None:
        """Process text for distress signals"""
        triggered = False
        text_lower = text.lower()
        
        for keyword in settings.distress_keywords:
            if keyword in text_lower:
                triggered = True
                self.logger.info(f"Detected: '{keyword}' from {source}")
                break
        
        # Always analyze text that contains potential distress
        self._perform_full_analysis(text, source, triggered)
    
    def _perform_full_analysis(self, text: str, source: str, triggered: bool) -> None:
        """Perform complete analysis with RAG and patterns"""
        analysis = self.rag_system.analyze_text(text)
        distress = analysis.get('distress_level', 0)
        risk = analysis.get('risk_level', 'low')
        risk_category = analysis.get('risk_category', 'Safe')
        safety_tip = analysis.get('safety_tip', '')
        
        patterns = self.pattern_recognizer.analyze(
            text,
            analysis.get('emotion', 'calm'),
            distress
        )
        
        print(f"\n📊 ANALYSIS from {source}:")
        print(f"   Text: '{text}'")
        print(f"   Distress: {distress}%")
        print(f"   Risk: {risk}")
        print(f"   Category: {risk_category}")
        
        needs_intervention = (
            analysis.get('needs_intervention', False) or
            patterns.get('needs_intervention', False) or
            distress > settings.distress_threshold or
            risk in ['high', 'critical'] or
            triggered
        )
        
        # Only save if distress is significant
        if distress > 20:
            self.db.save_chat_history(text, analysis, source)
        
        # Only trigger alert for HIGH or CRITICAL risk
        if needs_intervention and risk in ['high', 'critical']:
            self._trigger_alert(text, source, analysis, patterns, risk_category, safety_tip)
        elif triggered and distress > 50:
            # Moderate distress - alert but with less evidence
            self._trigger_alert(text, source, analysis, patterns, risk_category, safety_tip, moderate=True)
    
    def _trigger_alert(self, text: str, source: str, analysis: dict,
                       patterns: dict, risk_category: str, safety_tip: str, 
                       moderate: bool = False) -> None:
        """Trigger an alert with location and evidence"""
        current_time = time.time()
        if current_time - self.last_alert_time < settings.alert_cooldown:
            return
        
        self.last_alert_time = current_time
        
        emotion = analysis.get('emotion', 'unknown')
        distress = analysis.get('distress_level', 0)
        risk = analysis.get('risk_level', 'low')
        
        # Get location
        location_text = get_location_text()
        
        # Build comprehensive message with location
        message = f"""
🛡️ GUARDIAN ALERT - {risk_category}

👤 User: {settings.user_id}
⏰ Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
🎭 Emotion: {emotion.upper()}
📊 Distress: {distress}%
📈 Risk: {risk.upper()}
🔍 Source: {source.upper()}
📝 Text: {text[:200]}

💡 Action: {safety_tip}

{location_text}

⚠️ IMMEDIATE ATTENTION REQUIRED!
        """
        
        print(f"\n🚨 ALERT: {risk_category} (Distress: {distress}%)")
        print(location_text)
        
        # ONLY send evidence for CRITICAL situations
        is_critical = (distress > 70 or risk == "critical")
        
        if is_critical:
            print("📸 Collecting evidence (CRITICAL)...")
            screenshot = take_screenshot()
            camera_photo = take_camera_photo()
            
            # Prepare images list
            images = []
            if screenshot:
                images.append(screenshot)
            if camera_photo:
                images.append(camera_photo)
            
            print(f"📸 Collected {len(images)} images")
            
            # Send alert with images
            if images:
                print("📤 Sending alert with images to Telegram...")
                self.telegram_alert.send_alert_with_evidence(message, images)
            else:
                print("📤 No images captured, sending text only...")
                self.telegram_alert.send_message(message)
            
            # Clean up images
            for img in images:
                try:
                    import os
                    if os.path.exists(img):
                        os.remove(img)
                        print(f"🧹 Cleaned up: {img}")
                except:
                    pass
        else:
            # Moderate alert - text only with location
            print("📱 Sending text alert with location (moderate distress)")
            self.telegram_alert.send_message(message)
        
        # Save alert to database
        self.db.save_alert(
            trigger_word=text[:50],
            context=text,
            emotion=emotion,
            distress_level=distress,
            risk_category=risk_category,
            source=source
        )
    
    def start_keyboard_listener(self):
        """Start keyboard listener in a separate thread"""
        try:
            from pynput import keyboard
            
            self.logger.info("Starting keyboard listener...")
            print("⌨️ Keyboard monitoring started - Type something!")
            
            # Start listener in a thread
            def listen():
                with keyboard.Listener(on_press=self.on_key_press) as listener:
                    listener.join()
            
            thread = threading.Thread(target=listen, daemon=True)
            thread.start()
            self.keyboard_listener = thread
            
        except Exception as e:
            self.logger.error(f"Keyboard listener error: {e}")
            print(f"Keyboard listener error: {e}")
    
    def start(self) -> None:
        """Start the Guardian monitoring system"""
        print("""
============================================================
  GUARDIAN - AI + RAG + AUDIO CHILD SAFETY
  "Always watching, always protecting"
============================================================
        """)
        
        self.logger.info("Starting Guardian...")
        print("Features:")
        print("  Keyboard Monitoring: Yes")
        print("  Audio Listening: Yes" if self.audio_listener else "  Audio Listening: No")
        print("  Screenshot Capture: Yes (Critical Only)")
        print("  Camera Photo: Yes (Critical Only)")
        print("  Location Tracking: Yes")
        print("  RAG Knowledge: Yes")
        print("-" * 50)
        
        # Start audio listener
        if self.audio_listener:
            self.audio_listener.start()
        
        # Start keyboard listener
        self.start_keyboard_listener()
        
        print("\n🛡️ Guardian is running!")
        print("📱 Alerts sent for HIGH/CRITICAL distress only")
        print("📸 Evidence (screenshot/camera) only for CRITICAL situations")
        print("📍 Location included in all alerts")
        print("💡 Type 'want to die' to test detection")
        print("Press Ctrl+C to stop\n")
        
        try:
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self) -> None:
        """Stop the Guardian system"""
        self.running = False
        self.logger.info("Shutting down...")
        print("\n👋 Goodbye! Stay safe!")
        sys.exit(0)
