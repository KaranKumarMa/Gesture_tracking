import cv2
import mediapipe as mp
from gesture_enhanced import count_fingers_enhanced, classify_gesture, dist2, normalize_landmarks, get_hand_orientation
import time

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
print("GESTURE DETECTION DEBUG - REAL HAND VALUES")
print("="*80)
print("Press Q to quit")
print("="*80 + "\n")

frame_count = 0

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
        
        # Show finger values
        frame_count += 1
        if frame_count % 5 == 0:  # Print every 5 frames to avoid spam
            print(f"\n--- Frame {frame_count} ---")
            print(f"Hand Type: {hand_type}")
            
            # Thumb (indices: 0=wrist, 1=CMC, 2=MCP, 3=IP, 4=Tip)
            print(f"\nTHUMB (4=Tip, 3=IP, 2=MCP):")
            tip = lm[4]
            ip = lm[3]
            mcp = lm[2]
            cmc = lm[1]
            print(f"  Tip: {tip}")
            print(f"  IP:  {ip}")
            print(f"  MCP: {mcp}")
            print(f"  CMC: {cmc}")
            
            # Index (8=Tip, 7=PIP, 6=MCP)
            print(f"\nINDEX (8=Tip, 7=PIP, 6=MCP):")
            tip = lm[8]
            pip = lm[7]
            mcp = lm[6]
            print(f"  Tip: {tip}")
            print(f"  PIP: {pip}")
            print(f"  MCP: {mcp}")
            tip_mcp_dist = dist2(tip, mcp)
            pip_mcp_dist = dist2(pip, mcp)
            ratio = tip_mcp_dist / pip_mcp_dist if pip_mcp_dist > 0 else 0
            print(f"  Tip-MCP dist: {tip_mcp_dist:.4f}")
            print(f"  PIP-MCP dist: {pip_mcp_dist:.4f}")
            print(f"  Ratio (tip/pip): {ratio:.4f}")
            print(f"  Extended? (ratio >= 0.6): {ratio >= 0.6}")
            
            # Middle
            print(f"\nMIDDLE (12=Tip, 11=PIP, 10=MCP):")
            tip = lm[12]
            pip = lm[11]
            mcp = lm[10]
            print(f"  Tip: {tip}")
            print(f"  PIP: {pip}")
            print(f"  MCP: {mcp}")
            tip_mcp_dist = dist2(tip, mcp)
            pip_mcp_dist = dist2(pip, mcp)
            ratio = tip_mcp_dist / pip_mcp_dist if pip_mcp_dist > 0 else 0
            print(f"  Tip-MCP dist: {tip_mcp_dist:.4f}")
            print(f"  PIP-MCP dist: {pip_mcp_dist:.4f}")
            print(f"  Ratio (tip/pip): {ratio:.4f}")
            print(f"  Extended? (ratio >= 0.6): {ratio >= 0.6}")
            
            print(f"\nFinger States: {finger_states}")
            print(f"Gesture: {gesture} (conf: {confidence:.2f})")
        
        # Draw gesture text
        cv2.putText(frame, f"{gesture}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 0), 2)
        cv2.putText(frame, f"Conf: {confidence:.2f}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 1)
    else:
        cv2.putText(frame, "No hand detected", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    
    # Display frame
    cv2.imshow("Debug Detection", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("\nDebug closed.")
