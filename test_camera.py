"""
Camera Test Script
"""

try:
    import cv2
    print("✅ OpenCV imported successfully")
    
    # Try all camera indices
    for idx in range(5):
        print(f"Testing camera index {idx}...")
        cap = cv2.VideoCapture(idx)
        if cap.isOpened():
            print(f"✅ Camera found at index {idx}")
            ret, frame = cap.read()
            if ret and frame is not None:
                print(f"✅ Frame captured: {frame.shape}")
                timestamp = "test_camera.png"
                cv2.imwrite(timestamp, frame)
                print(f"✅ Test image saved: {timestamp}")
            else:
                print("❌ Failed to read frame")
            cap.release()
        else:
            print(f"❌ No camera at index {idx}")
            
except ImportError:
    print("❌ OpenCV not installed")
    print("   Install with: pip install opencv-python")
except Exception as e:
    print(f"❌ Error: {e}")
