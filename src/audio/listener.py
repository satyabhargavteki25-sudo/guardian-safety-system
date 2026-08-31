"""
Audio listener for Guardian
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
    """Listens to microphone and detects speech"""
    
    def __init__(self, callback: Callable[[str, str], None]):
        self.callback = callback
        self.running = False
        self.recognizer = None
        
        if AUDIO_WORKING:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 1500
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 1.0
            print("? Audio libraries loaded")
        else:
            print("?? Audio not available")
    
    def start(self) -> None:
        """Start audio listening"""
        if not AUDIO_WORKING:
            print("?? Audio not available - install: pip install SpeechRecognition")
            return
        
        self.running = True
        thread = threading.Thread(target=self._listen)
        thread.daemon = True
        thread.start()
        print("?? Audio listener started - Say something!")
    
    def stop(self) -> None:
        """Stop audio listening"""
        self.running = False
    
    def _listen(self) -> None:
        """Main audio listening loop"""
        try:
            with sr.Microphone() as source:
                print("?? Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1.5)
                print("?? Microphone ready! Speak now...")
                
                while self.running:
                    try:
                        print("?? Listening...")
                        audio = self.recognizer.listen(
                            source, 
                            timeout=5, 
                            phrase_time_limit=10
                        )
                        
                        print("?? Processing audio...")
                        try:
                            text = self.recognizer.recognize_google(audio)
                            print(f"?? AUDIO DETECTED: {text}")
                            
                            if text and len(text) > 2:
                                self.callback(text.lower(), "audio")
                                
                        except sr.UnknownValueError:
                            print("?? Could not understand audio")
                            continue
                        except sr.RequestError as e:
                            print(f"?? Recognition error: {e}")
                            continue
                        except Exception as e:
                            print(f"?? Error: {e}")
                            continue
                            
                    except sr.WaitTimeoutError:
                        continue
                    except Exception as e:
                        print(f"?? Listening error: {e}")
                        continue
                        
        except Exception as e:
            print(f"?? Microphone error: {e}")
            print("?? Make sure your microphone is connected and accessible")
