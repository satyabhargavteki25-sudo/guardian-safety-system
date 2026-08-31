"""
Helper functions for Guardian - FIXED CAMERA SAVING
"""

import datetime
import requests
import pyautogui
import os
import socket
import time
from typing import Optional, Dict

# Check OpenCV
OPENCV_WORKING = False
OPENCV_ERROR = None

try:
    import cv2
    OPENCV_WORKING = True
    print("✅ OpenCV loaded - Camera available")
except ImportError:
    OPENCV_ERROR = "OpenCV not installed"
    print("⚠️ OpenCV not installed - Camera disabled")
except AttributeError as e:
    OPENCV_ERROR = f"OpenCV compatibility error: {e}"
    print(f"⚠️ OpenCV compatibility error: {e}")
    print("💡 Run: pip uninstall opencv-python numpy -y && pip install opencv-python==4.10.0.84 numpy==1.26.4")
except Exception as e:
    OPENCV_ERROR = str(e)
    print(f"⚠️ OpenCV error: {e}")


def take_screenshot() -> Optional[str]:
    """Take a screenshot and save it"""
    try:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        print(f"📸 Screenshot saved: {filename} ({os.path.getsize(filename)} bytes)")
        return filename
    except Exception as e:
        print(f"❌ Screenshot error: {e}")
        return None


def take_camera_photo() -> Optional[str]:
    """Take a photo using camera - FIXED VERSION"""
    if not OPENCV_WORKING:
        print(f"⚠️ Camera not available: {OPENCV_ERROR}")
        return None
    
    try:
        import cv2
        
        # Try multiple camera indices
        camera_indices = [0, 1, 2]
        cap = None
        
        for idx in camera_indices:
            try:
                print(f"📷 Trying camera index {idx}...")
                cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
                if cap.isOpened():
                    print(f"✅ Camera found at index {idx}")
                    break
                else:
                    cap.release()
                    cap = None
            except:
                if cap:
                    cap.release()
                cap = None
                continue
        
        if not cap:
            print("❌ No camera found")
            return None
        
        # Give camera time to warm up
        time.sleep(0.5)
        
        # Read frame with retry
        retry_count = 3
        frame = None
        for i in range(retry_count):
            ret, frame = cap.read()
            if ret and frame is not None:
                print(f"✅ Frame captured: {frame.shape}")
                break
            print(f"⏳ Camera retry {i+1}/{retry_count}...")
            time.sleep(0.3)
        
        cap.release()
        
        if not ret or frame is None:
            print("❌ Failed to capture image from camera")
            return None
        
        # Get frame dimensions
        height, width = frame.shape[:2]
        print(f"📷 Camera image captured: {width}x{height}")
        
        # Add timestamp to image
        timestamp_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp_str, 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Add "GUARDIAN" watermark
        cv2.putText(frame, "GUARDIAN", 
                   (width - 150, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Save image - TRY MULTIPLE FORMATS
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Try PNG first
        png_filename = f"camera_{timestamp}.png"
        try:
            success = cv2.imwrite(png_filename, frame)
            if success and os.path.exists(png_filename) and os.path.getsize(png_filename) > 0:
                print(f"📷 Camera photo saved as PNG: {png_filename} ({os.path.getsize(png_filename)} bytes)")
                return png_filename
            else:
                print(f"⚠️ PNG save failed or file empty: {png_filename}")
        except Exception as e:
            print(f"⚠️ PNG save error: {e}")
        
        # Try JPEG as fallback
        jpg_filename = f"camera_{timestamp}.jpg"
        try:
            success = cv2.imwrite(jpg_filename, frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
            if success and os.path.exists(jpg_filename) and os.path.getsize(jpg_filename) > 0:
                print(f"📷 Camera photo saved as JPG: {jpg_filename} ({os.path.getsize(jpg_filename)} bytes)")
                return jpg_filename
            else:
                print(f"⚠️ JPG save failed or file empty: {jpg_filename}")
        except Exception as e:
            print(f"⚠️ JPG save error: {e}")
        
        # Try with numpy as last resort
        try:
            import numpy as np
            numpy_filename = f"camera_{timestamp}.npy"
            np.save(numpy_filename, frame)
            if os.path.exists(numpy_filename) and os.path.getsize(numpy_filename) > 0:
                print(f"📷 Camera photo saved as NPY: {numpy_filename} ({os.path.getsize(numpy_filename)} bytes)")
                # Convert back to image
                img = np.load(numpy_filename)
                final_filename = f"camera_{timestamp}_final.jpg"
                cv2.imwrite(final_filename, img)
                if os.path.exists(final_filename) and os.path.getsize(final_filename) > 0:
                    print(f"📷 Camera photo converted to JPG: {final_filename} ({os.path.getsize(final_filename)} bytes)")
                    os.remove(numpy_filename)
                    return final_filename
        except Exception as e:
            print(f"⚠️ NPY save error: {e}")
        
        print("❌ All camera save methods failed")
        return None
        
    except Exception as e:
        print(f"❌ Camera error: {e}")
        return None


def get_location() -> Optional[Dict]:
    """Get location from IP with multiple fallbacks"""
    try:
        response = requests.get('http://ip-api.com/json/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                return {
                    'city': data.get('city', 'Unknown'),
                    'region': data.get('regionName', 'Unknown'),
                    'country': data.get('country', 'Unknown'),
                    'lat': data.get('lat', 0),
                    'lon': data.get('lon', 0),
                    'isp': data.get('isp', 'Unknown'),
                    'org': data.get('org', 'Unknown'),
                    'timezone': data.get('timezone', 'Unknown')
                }
    except:
        pass
    
    try:
        response = requests.get('https://ipinfo.io/json', timeout=5)
        if response.status_code == 200:
            data = response.json()
            loc = data.get('loc', '0,0').split(',')
            return {
                'city': data.get('city', 'Unknown'),
                'region': data.get('region', 'Unknown'),
                'country': data.get('country', 'Unknown'),
                'lat': float(loc[0]) if len(loc) > 0 else 0,
                'lon': float(loc[1]) if len(loc) > 1 else 0,
                'isp': data.get('org', 'Unknown'),
                'org': data.get('org', 'Unknown'),
                'timezone': data.get('timezone', 'Unknown')
            }
    except:
        pass
    
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        return {
            'city': 'Unknown',
            'region': 'Unknown',
            'country': 'Unknown',
            'lat': 0,
            'lon': 0,
            'isp': 'Unknown',
            'org': 'Unknown',
            'timezone': 'Unknown',
            'local_ip': local_ip
        }
    except:
        return None


def get_location_text() -> str:
    """Get location as formatted text for alerts"""
    location = get_location()
    if not location:
        return "📍 Location: Could not determine"
    
    lines = []
    lines.append("📍 LOCATION DETAILS:")
    
    if location.get('city') != 'Unknown':
        lines.append(f"   City: {location['city']}")
    if location.get('region') != 'Unknown':
        lines.append(f"   Region: {location['region']}")
    if location.get('country') != 'Unknown':
        lines.append(f"   Country: {location['country']}")
    if location.get('lat', 0) != 0 and location.get('lon', 0) != 0:
        lines.append(f"   Coordinates: {location['lat']}, {location['lon']}")
        maps_url = f"https://www.google.com/maps?q={location['lat']},{location['lon']}"
        lines.append(f"   Google Maps: {maps_url}")
    if location.get('isp') != 'Unknown':
        lines.append(f"   ISP: {location['isp']}")
    if location.get('timezone') != 'Unknown':
        lines.append(f"   Timezone: {location['timezone']}")
    if location.get('local_ip'):
        lines.append(f"   Local IP: {location['local_ip']}")
    
    return "\n".join(lines)
