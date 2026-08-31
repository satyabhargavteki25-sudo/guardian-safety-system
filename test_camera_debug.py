"""
Test Camera Function - Debug Version
"""

import cv2
import datetime
import time
import os

def test_camera():
    print("=" * 50)
    print("Testing Camera Function")
    print("=" * 50)
    
    # Try different camera indices
    camera_indices = [0, 1, 2]
    cap = None
    
    for idx in camera_indices:
        try:
            print(f"📷 Trying camera index {idx}...")
            cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)  # Use DirectShow on Windows
            if cap.isOpened():
                print(f"✅ Camera found at index {idx}")
                break
            else:
                cap.release()
                cap = None
        except Exception as e:
            print(f"❌ Error at index {idx}: {e}")
            if cap:
                cap.release()
            cap = None
            continue
    
    if not cap:
        print("❌ No camera found")
        return
    
    # Give camera time to warm up
    print("⏳ Warming up camera...")
    time.sleep(0.5)
    
    # Read frame with retry
    retry_count = 3
    frame = None
    for i in range(retry_count):
        print(f"📸 Attempt {i+1}/{retry_count} to capture...")
        ret, frame = cap.read()
        if ret and frame is not None:
            print(f"✅ Frame captured: {frame.shape}")
            break
        time.sleep(0.3)
    
    cap.release()
    
    if not ret or frame is None:
        print("❌ Failed to capture image from camera")
        return
    
    # Get frame dimensions
    height, width = frame.shape[:2]
    print(f"📷 Frame size: {width}x{height}")
    
    # Add timestamp to image
    timestamp_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(frame, timestamp_str, 
               (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Add "GUARDIAN" watermark
    cv2.putText(frame, "GUARDIAN", 
               (width - 150, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    # Save image
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"camera_{timestamp}.png"
    
    # Try different save methods
    try:
        success = cv2.imwrite(filename, frame)
        if success:
            print(f"✅ Camera photo saved: {filename}")
            print(f"   File size: {os.path.getsize(filename)} bytes")
        else:
            print(f"❌ Failed to save: {filename}")
            
            # Try alternative save method
            print("🔄 Trying alternative save method...")
            import numpy as np
            success2 = cv2.imwrite(filename, frame, [cv2.IMWRITE_PNG_COMPRESSION, 0])
            if success2:
                print(f"✅ Camera photo saved with alternative method: {filename}")
            else:
                print(f"❌ Alternative save also failed")
                
    except Exception as e:
        print(f"❌ Save error: {e}")
        print("💡 Trying with different format...")
        
        # Try saving as JPEG as fallback
        jpg_filename = f"camera_{timestamp}.jpg"
        try:
            success = cv2.imwrite(jpg_filename, frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
            if success:
                print(f"✅ Camera photo saved as JPEG: {jpg_filename}")
                print(f"   File size: {os.path.getsize(jpg_filename)} bytes")
            else:
                print(f"❌ Failed to save as JPEG")
        except Exception as e2:
            print(f"❌ JPEG save error: {e2}")
    
    print("\n" + "=" * 50)
    print("Test Complete")
    print("=" * 50)

if __name__ == "__main__":
    test_camera()
