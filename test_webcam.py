import cv2

print("Testing webcam access...")
print(f"OpenCV version: {cv2.__version__}")

# Try different camera indices
for i in range(5):
    print(f"\nTrying camera index {i}...")
    cap = cv2.VideoCapture(i)
    
    if cap.isOpened():
        print(f"✓ Camera {i} is available!")
        
        # Try to read a frame
        ret, frame = cap.read()
        if ret:
            print(f"✓ Successfully read frame from camera {i}")
            print(f"  Frame shape: {frame.shape}")
            print(f"  Frame size: {frame.size} bytes")
        else:
            print(f"✗ Failed to read frame from camera {i}")
        
        cap.release()
        break
    else:
        print(f"✗ Camera {i} not available")

print("\nWebcam test complete!")
