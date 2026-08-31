"""
Telegram alert system for Guardian
"""

import requests
import time
from typing import List, Optional


class TelegramAlert:
    """Handles Telegram alerts with evidence"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, message: str) -> bool:
        """Send a text message"""
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "HTML"
            }
            response = requests.post(url, json=payload, timeout=30)
            return response.status_code == 200
        except:
            return False
    
    def send_photo(self, photo_path: str, caption: str = "") -> bool:
        """Send a photo with caption"""
        try:
            url = f"{self.base_url}/sendPhoto"
            with open(photo_path, 'rb') as photo:
                files = {'photo': photo}
                data = {
                    'chat_id': self.chat_id,
                    'caption': caption[:1000]
                }
                response = requests.post(url, files=files, data=data, timeout=60)
                return response.status_code == 200
        except:
            return False
    
    def send_alert_with_evidence(self, message: str, images: List[str]) -> None:
        """Send alert with multiple images"""
        try:
            if len(images) > 1:
                # Send first image with message
                if images:
                    self.send_photo(images[0], message)
                    time.sleep(1)
                    # Send remaining images
                    for img in images[1:]:
                        self.send_photo(img)
                        time.sleep(0.5)
            elif len(images) == 1:
                self.send_photo(images[0], message)
            else:
                self.send_message(message)
        except Exception as e:
            print(f"?? Failed to send alert: {e}")
            # Fallback to text only
            self.send_message(message)
