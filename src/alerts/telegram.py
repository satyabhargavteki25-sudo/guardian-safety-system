"""
Telegram alert system for Guardian - FIXED
"""

import requests
import time
import os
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
            if response.status_code == 200:
                print("✅ Text message sent to Telegram")
                return True
            else:
                print(f"❌ Failed to send message: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Telegram send error: {e}")
            return False
    
    def send_photo(self, photo_path: str, caption: str = "") -> bool:
        """Send a photo with caption - handles PNG and JPG"""
        try:
            # Check if file exists
            if not os.path.exists(photo_path):
                print(f"❌ Photo not found: {photo_path}")
                return False
            
            # Check file size
            file_size = os.path.getsize(photo_path)
            if file_size == 0:
                print(f"❌ Photo file is empty: {photo_path}")
                return False
            
            print(f"📤 Sending photo: {photo_path} ({file_size} bytes)")
            
            url = f"{self.base_url}/sendPhoto"
            
            # Try sending with different file types
            with open(photo_path, 'rb') as photo:
                files = {'photo': photo}
                data = {
                    'chat_id': self.chat_id,
                    'caption': caption[:1024]  # Telegram caption limit
                }
                response = requests.post(url, files=files, data=data, timeout=60)
                
                if response.status_code == 200:
                    print(f"✅ Photo sent: {photo_path}")
                    return True
                else:
                    print(f"❌ Failed to send photo: {response.status_code}")
                    print(f"   Response: {response.text[:200]}")
                    return False
                    
        except Exception as e:
            print(f"❌ Telegram photo error: {e}")
            return False
    
    def send_alert_with_evidence(self, message: str, images: List[str]) -> None:
        """Send alert with multiple images"""
        try:
            print(f"📤 Sending alert with {len(images)} images...")
            
            # Send text message first
            self.send_message(message)
            time.sleep(0.5)
            
            # Send each image
            for img in images:
                if os.path.exists(img):
                    # Check file size
                    file_size = os.path.getsize(img)
                    if file_size > 0:
                        # Add a simple caption with timestamp
                        caption = f"📸 Evidence at {time.strftime('%Y-%m-%d %H:%M:%S')}"
                        self.send_photo(img, caption)
                        time.sleep(0.5)  # Small delay between images
                    else:
                        print(f"⚠️ Image file is empty: {img}")
                else:
                    print(f"⚠️ Image not found: {img}")
            
        except Exception as e:
            print(f"❌ Failed to send alert with evidence: {e}")
            # Fallback to text only
            self.send_message(message)
