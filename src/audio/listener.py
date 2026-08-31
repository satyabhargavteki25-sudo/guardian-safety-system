"""
Audio listener for Guardian - FASTER VERSION
"""

import threading
import time
from typing import Callable, Optional

AUDIO_WORKING = False
try:
    import speech_recognition as sr
    AUDIO_WORKING = True
except:
    pass


class AudioListener:
    """Listens to microphone and detects speech - FAST"""
    
    def __init__(self, callback: Callable[[str, str], None]):
        self.callback = callback
        self.running = False
        self.recognizer = None
        self._thread = None
        
        if AUDIO_WORKING:
            self.recognizer = sr.Recognizer()
            # FASTER SETTINGS
            self.recognizer.energy_threshold = 2000  # Higher = less sensitive to background
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 0.5  # Shorter pause = faster detection
            self.recognizer.phrase_threshold = 0.3  # Faster phrase detection
            print("? Audio libraries loaded")
        else:
            print("? Audio not available - Install: pip install SpeechRecognition")
    
    def start(self) -> None:
        """Start audio listening"""
        if not AUDIO_WORKING:
            print("? Audio not available")
            return
        
        self.running = True
        self._thread = threading.Thread(target=self._listen)
        self._thread.daemon = True
        self._thread.start()
        print("? Audio listener started - Say something!")
    
    def stop(self) -> None:
        """Stop audio listening"""
        self.running = False
        if self._thread:
            self._thread.join(timeout=1)
    
    def _listen(self) -> None:
        """Main audio listening loop - FASTER"""
        try:
            with sr.Microphone() as source:
                print("? Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)  # Faster calibration
                print("? Microphone ready! Speak now...")
                
                while self.running:
                    try:
                        # Listen with SHORTER timeout for faster response
                        audio = self.recognizer.listen(
                            source, 
                            timeout=2,  # Reduced from 5
                            phrase_time_limit=3  # Reduced from 10
                        )
                        
                        try:
                            text = self.recognizer.recognize_google(audio)
                            print(f"? AUDIO: {text}")
                            
                            if text and len(text) > 1:
                                self.callback(text.lower(), "audio")
                                
                        except sr.UnknownValueError:
                            continue
                        except sr.RequestError:
                            continue
                        except Exception:
                            continue
                            
                    except sr.WaitTimeoutError:
                        continue
                    except Exception:
                        continue
                        
        except Exception as e:
            print(f"? Microphone error: {e}")
