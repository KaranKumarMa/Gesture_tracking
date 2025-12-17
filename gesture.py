import cv2
import mediapipe as mp
import math

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# ---- Utility functions ----

def dist2(a, b):
    """Euclidean distance for 3D or 2D points."""
    return math.dist(a, b)


def get_landmarks(landmarks, w, h):
    """Convert normalized MediaPipe coords to pixel coords for UI + keep z depth."""
    lm = {}
    for i, lm_obj in enumerate(landmarks.landmark):
        lm[i] = (int(lm_obj.x * w), int(lm_obj.y * h), lm_obj.z)
    return lm


def is_thumb_up(lm):
    """
    Smart thumb detection supporting:
    - sideways thumb up
    - forward-facing thumb
    - rotated hand
    """
    wrist = lm[0]
    thumb_mcp = lm[2]
    thumb_tip = lm[4]

    # Distance based logic (relative)
    d_tip_wrist = dist2(thumb_tip, wrist)
    d_mcp_wrist = dist2(thumb_mcp, wrist)

    # If thumb tip is much farther away from wrist → extended
    if d_tip_wrist > d_mcp_wrist * 1.3:
        return True

    # Use Z depth: if thumb tip is much closer to camera → pointing forward/up
    z_diff = thumb_tip[2] - thumb_mcp[2]
    if z_diff < -0.07:  # tweak based on camera
        return True

    return False


def count_fingers(lm):
    """
    Improved finger detection using hand proportions.
    Detects if each finger is extended or folded.
    """
    fingers = []

    # Thumb: compare tip position with MCP joint
    thumb_tip = lm[4]
    thumb_mcp = lm[2]
    thumb_pip = lm[3]
    
    # Thumb is extended if tip is further from wrist than MCP
    thumb_extended = abs(thumb_tip[0] - lm[0][0]) > abs(thumb_mcp[0] - lm[0][0])
    fingers.append(thumb_extended)

    # Other four fingers: index, middle, ring, pinky
    # TIP, PIP, MCP landmarks for each finger
    finger_tips = [8, 12, 16, 20]      # Index, Middle, Ring, Pinky tips
    finger_pips = [6, 10, 14, 18]      # Index, Middle, Ring, Pinky PIP
    finger_mcps = [5, 9, 13, 17]       # Index, Middle, Ring, Pinky MCP

    for tip_idx, pip_idx, mcp_idx in zip(finger_tips, finger_pips, finger_mcps):
        tip = lm[tip_idx]
        pip = lm[pip_idx]
        mcp = lm[mcp_idx]
        
        # Check if fingertip Y is above PIP Y (extended)
        # Also check depth for better accuracy
        tip_above_pip = tip[1] < pip[1]
        
        # Check if tip is further from mcp than pip is
        tip_distance = dist2(tip, mcp)
        pip_distance = dist2(pip, mcp)
        tip_extended = tip_distance > pip_distance
        
        # Finger is extended if both conditions are true
        is_extended = tip_above_pip and tip_extended
        fingers.append(is_extended)

    return fingers



def classify(fingers):
    """Convert finger states to gesture text."""
    up = sum(fingers)

    thumb, index, middle, ring, pinky = fingers

    # Define gestures by finger combination
    if up == 0:
        return "FIST", (255, 0, 0)  # Blue

    if up == 1:
        if thumb:
            return "THUMBS UP", (0, 165, 255)  # Orange
        elif index:
            return "POINTING", (0, 255, 0)  # Green

    if up == 2:
        if index and middle:
            return "PEACE", (0, 255, 255)  # Yellow
        elif thumb and index:
            return "PINCH", (255, 0, 255)  # Magenta

    if up == 3:
        if index and middle and ring:
            return "THREE FINGERS", (255, 128, 0)  # Light Blue

    if up == 4:
        if not thumb:
            return "FOUR FINGERS", (0, 255, 128)  # Spring Green

    if up == 5:
        return "OPEN PALM", (0, 255, 0)  # Green

    return f"GESTURE ({up})", (0, 0, 255)  # Red for unknown


# ---- Main Loop ----

def main():
    import time
    
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("Gesture Detection Started!")
    print("Supported Gestures:")
    print("  - FIST (all fingers closed)")
    print("  - THUMBS UP (only thumb up)")
    print("  - POINTING (only index finger up)")
    print("  - PEACE (index + middle up)")
    print("  - OPEN PALM (all fingers up)")
    print("  - FOUR FINGERS (4 fingers up, no thumb)")
    print("\nPress Q to exit\n")

    with mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7) as hands:
        frame_count = 0
        start_time = time.time()
        
        while True:
            success, frame = cap.read()
            if not success:
                continue

            frame_count += 1
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            # Display FPS
            fps = frame_count / (time.time() - start_time)
            cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            gesture_text = "No hand detected"
            text_color = (0, 0, 255)  # Red

            if results.multi_hand_landmarks:
                for hand in results.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

                    lm = get_landmarks(hand, w, h)
                    fingers = count_fingers(lm)
                    gesture_text, text_color = classify(fingers)
                    
                    # Debug output
                    finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
                    finger_status = " | ".join([f"{name}: {'↑' if ext else '↓'}" 
                                               for name, ext in zip(finger_names, fingers)])
                    print(f"[{gesture_text}] {finger_status}")

            # Display gesture text with background
            cv2.rectangle(frame, (5, 50), (400, 100), text_color, -1)
            cv2.putText(frame, gesture_text, (15, 85),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)

            cv2.imshow("Gesture Detection", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == ord('Q'):
                print(f"\nTotal frames processed: {frame_count}")
                print("Exiting...")
                break
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
