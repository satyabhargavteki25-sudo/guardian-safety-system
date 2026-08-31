"""
Helper functions for Guardian
"""

import datetime
import requests
import pyautogui
import os
from typing import Optional, Dict

# Check OpenCV
OPENCV_WORKING = False
try:
    import cv2
    OPENCV_WORKING = True
except:
    pass


def take_screenshot() -> Optional[str]:
    """Take a screenshot and save it"""
    try:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        return filename
    except Exception:
        return None


def take_camera_photo() -> Optional[str]:
    """Take a photo using camera"""
    if not OPENCV_WORKING:
        return None
    
    try:
        import cv2
        # Try different camera indices
        for cam_idx in range(10):  # Try indices 0-9
            cap = cv2.VideoCapture(cam_idx)
            if cap.isOpened():
                break
            cap.release()
        else:
            return None
        
        import time
        time.sleep(0.5)
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            return None
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"camera_{timestamp}.png"
        
        # Add timestamp to image
        cv2.putText(frame, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imwrite(filename, frame)
        return filename
    except Exception:
        return None


def get_location() -> Optional[Dict]:
    """Get location from IP"""
    try:
        response = requests.get('http://ip-api.com/json/', timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                return {
                    'city': data.get('city', 'Unknown'),
                    'country': data.get('country', 'Unknown'),
                    'lat': data.get('lat', 0),
                    'lon': data.get('lon', 0)
                }
    except:
        pass
    return None
