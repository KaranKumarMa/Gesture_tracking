import cv2
import mediapipe as mp
from gesture_enhanced import count_fingers_enhanced, classify_gesture, dist2, normalize_landmarks, get_hand_orientation

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

print("\n" + "="*80)
print("GESTURE DETECTION DEBUG - CAPTURE FIST (All Fingers Folded)")
print("="*80)
print("Make a FIST gesture and press SPACE to capture values")
print("Press Q to quit")
print("="*80 + "\n")

capture_mode = False
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    
    # Detect hands
    results = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    
    if results.multi_hand_landmarks and results.multi_handedness:
        hand_landmarks = results.multi_hand_landmarks[0]
        handedness = results.multi_handedness[0]
        
        # Get landmarks
        lm = normalize_landmarks(hand_landmarks)
        hand_type = get_hand_orientation(lm)
        finger_states = count_fingers_enhanced(lm, hand_type)
        gesture, color, confidence = classify_gesture(finger_states)
        
        # Display on frame
        mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        
        # Show gesture text
        cv2.putText(frame, f"{gesture}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 0), 2)
        cv2.putText(frame, f"Finger States: {finger_states}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        if capture_mode:
            print(f"\n--- CAPTURED DATA ---")
            print(f"Gesture: {gesture} (conf: {confidence:.2f})")
            print(f"Finger States: {finger_states}")
            
            # Show all 5 fingers
            fingers_info = [
                ("THUMB", [4, 3, 2]),
                ("INDEX", [8, 7, 6]),
                ("MIDDLE", [12, 11, 10]),
                ("RING", [16, 15, 14]),
                ("PINKY", [20, 19, 18])
            ]
            
            for finger_name, (tip_idx, pip_idx, mcp_idx) in fingers_info:
                tip = lm[tip_idx]
                pip = lm[pip_idx]
                mcp = lm[mcp_idx]
                
                tip_mcp_dist = dist2(tip, mcp)
                pip_mcp_dist = dist2(pip, mcp)
                ratio = tip_mcp_dist / pip_mcp_dist if pip_mcp_dist > 0 else 0
                
                print(f"\n{finger_name}:")
                print(f"  Tip-MCP dist: {tip_mcp_dist:.4f}")
                print(f"  PIP-MCP dist: {pip_mcp_dist:.4f}")
                print(f"  Ratio: {ratio:.4f}")
                print(f"  Is Extended? (ratio >= 0.6): {ratio >= 0.6}")
            
            capture_mode = False
    else:
        cv2.putText(frame, "No hand detected", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    
    cv2.imshow("Debug Detection", frame)
    
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord(' '):
        capture_mode = True

cap.release()
cv2.destroyAllWindows()
print("\nDebug closed.")
