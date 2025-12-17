"""
Quick test to verify gesture detection works with the camera
"""
import cv2
import mediapipe as mp
import numpy as np
from gesture_enhanced import analyze_hand_gesture

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

print("Opening webcam... (Show different hand gestures)")
print("Press 'q' to quit")
print("=" * 60)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

gesture_count = {}
frame_num = 0

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_num += 1
        h, w, c = frame.shape
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        results = hands.process(frame_rgb)
        
        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                hand_label = handedness.classification[0].label
                lm = [[lm.x, lm.y, lm.z] for lm in hand_landmarks.landmark]
                
                # Analyze gesture
                analysis = analyze_hand_gesture(lm, w, h, hand_label)
                gesture = analysis['gesture']
                confidence = analysis['confidence']
                fingers = analysis['fingers']
                
                # Track gestures
                if gesture not in gesture_count:
                    gesture_count[gesture] = 0
                gesture_count[gesture] += 1
                
                # Print detected gesture
                finger_status = "".join(["●" if f else "○" for f in fingers])
                print(f"[Frame {frame_num:4d}] {gesture:25s} | Conf: {confidence:.2f} | Fingers: {finger_status} | Hand: {hand_label}")
        else:
            if frame_num % 30 == 0:
                print(f"[Frame {frame_num:4d}] NO HANDS DETECTED")
        
        # Display frame with key text
        cv2.putText(frame, "Press 'q' to quit", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Gesture Detection Test", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\nTest interrupted")

finally:
    cap.release()
    cv2.destroyAllWindows()
    
    print()
    print("=" * 60)
    print("GESTURE DETECTION SUMMARY:")
    print("=" * 60)
    for gesture, count in sorted(gesture_count.items(), key=lambda x: x[1], reverse=True):
        print(f"{gesture:25s}: {count:4d} detections")
    print(f"Total frames processed: {frame_num}")
