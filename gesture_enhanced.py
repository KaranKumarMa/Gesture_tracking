"""
Enhanced Hand Gesture Detection
Improved support for both left and right hands with better landmark interpretation
"""

import cv2
import mediapipe as mp
import math
import numpy as np

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# ---- Utility functions ----

def dist2(a, b):
    """Euclidean distance for 3D or 2D points."""
    return math.dist(a[:2], b[:2]) if len(a) >= 2 else 0

def dist3d(a, b):
    """3D Euclidean distance."""
    return math.sqrt(sum((a[i] - b[i])**2 for i in range(3)))

def normalize_landmarks(landmarks):
    """Convert MediaPipe landmarks to normalized coordinates."""
    lm = []
    # Handle both MediaPipe landmark objects and pre-extracted lists
    if hasattr(landmarks, 'landmark'):
        # It's a MediaPipe landmark proto object
        for lm_obj in landmarks.landmark:
            lm.append([lm_obj.x, lm_obj.y, lm_obj.z])
    else:
        # It's already a list of [x, y, z] coordinates
        lm = landmarks
    return lm

def get_hand_orientation(lm):
    """Determine if hand is left or right oriented (independent of mirror flip)."""
    wrist = lm[0]
    pinky = lm[17]
    thumb = lm[4]
    
    # Hand orientation in normalized space (before pixel conversion)
    hand_vector_x = pinky[0] - thumb[0]
    
    if hand_vector_x > 0:
        return "RIGHT"
    else:
        return "LEFT"

def is_finger_extended(tip, pip, mcp, use_z=True):
    """
    Robust finger extension detection combining Y-axis and distance methods
    
    Args:
        tip: Tip landmark [x, y, z]
        pip: PIP (middle) landmark [x, y, z]  
        mcp: MCP (base) landmark [x, y, z]
        use_z: Include depth in calculation
    
    Returns:
        Boolean indicating if finger is extended
    """
    # METHOD 1: Y-axis check (tip should be above PIP for extended finger)
    # In image coordinates, Y increases downward, so tip.y < pip.y means extended
    y_extended = tip[1] < pip[1]
    
    # METHOD 2: Distance ratio check
    # Extended finger: tip is farther from MCP than PIP is
    tip_mcp_dist = dist2(tip, mcp)
    pip_mcp_dist = dist2(pip, mcp)
    dist_ratio = tip_mcp_dist / pip_mcp_dist if pip_mcp_dist > 0 else 0
    dist_extended = dist_ratio > 1.3  # Tip should be at least 1.3x farther
    
    # Z-depth check (optional)
    if use_z:
        z_ok = tip[2] >= mcp[2] - 0.2
    else:
        z_ok = True
    
    # COMBINED: Use Y-check as primary, distance as backup
    # This handles different hand orientations
    return (y_extended or dist_extended) and z_ok

def count_fingers_enhanced(lm, hand_type="RIGHT"):
    """
    Enhanced finger counting with left/right hand awareness
    
    Args:
        lm: List of 21 landmarks [x, y, z]
        hand_type: "RIGHT" or "LEFT"
    
    Returns:
        List of 5 booleans [thumb, index, middle, ring, pinky]
    """
    fingers = []
    
    # Finger joint indices
    finger_tips = [4, 8, 12, 16, 20]      # Tips
    finger_pips = [3, 7, 11, 15, 19]      # Middle joints (IP for thumb)
    finger_mcps = [2, 6, 10, 14, 18]      # Base joints
    
    # ========== THUMB DETECTION (Special - uses X-axis) ==========
    # Thumb moves laterally, not vertically like other fingers
    thumb_tip = lm[4]
    thumb_ip = lm[3]    # IP joint (equivalent to PIP)
    thumb_mcp = lm[2]   # MCP joint
    thumb_cmc = lm[1]   # CMC joint (base)
    wrist = lm[0]
    index_mcp = lm[5]
    
    # Method 1: X-axis check for MIRRORED frame
    # In mirrored view (cv2.flip):
    # - RIGHT hand appears on LEFT side of screen, thumb extends LEFT (smaller X)
    # - LEFT hand appears on RIGHT side of screen, thumb extends RIGHT (larger X)
    if hand_type == "RIGHT":
        thumb_x_extended = thumb_tip[0] < thumb_ip[0]  # Thumb extends left in mirrored view
    else:  # LEFT hand
        thumb_x_extended = thumb_tip[0] > thumb_ip[0]  # Thumb extends right in mirrored view
    
    # Method 2: Distance from index MCP (thumb should be far from index)
    thumb_index_dist = dist2(thumb_tip, index_mcp)
    thumb_cmc_index_dist = dist2(thumb_cmc, index_mcp)
    thumb_far_from_index = thumb_index_dist > thumb_cmc_index_dist * 0.6  # More lenient
    
    # Method 3: Y-axis check (thumb tip should be above/near thumb IP)
    thumb_y_check = thumb_tip[1] < thumb_ip[1] + 0.05
    
    # Thumb is extended if ANY condition passes (more robust)
    thumb_extended = thumb_x_extended or thumb_far_from_index or thumb_y_check
    fingers.append(thumb_extended)
    
    # ========== OTHER FINGERS (Index, Middle, Ring, Pinky) ==========
    # These fingers extend vertically (Y-axis based detection)
    for tip_idx, pip_idx, mcp_idx in zip(finger_tips[1:], finger_pips[1:], finger_mcps[1:]):
        is_ext = is_finger_extended(lm[tip_idx], lm[pip_idx], lm[mcp_idx])
        fingers.append(is_ext)
    
    return fingers

def classify_gesture(fingers, hand_type="RIGHT"):
    """
    Classify hand gesture with left/right awareness and comprehensive patterns
    
    Args:
        fingers: List of 5 booleans [thumb, index, middle, ring, pinky]
        hand_type: "RIGHT" or "LEFT"
    
    Returns:
        (gesture_name, color_BGR, confidence)
    """
    num_extended = sum(fingers)
    thumb, index, middle, ring, pinky = fingers
    
    # Fist (no fingers extended)
    if num_extended == 0:
        return "✊ FIST", (0, 0, 255), 0.99
    
    # Single finger gestures
    if num_extended == 1:
        if thumb:
            return "👍 THUMBS UP", (0, 165, 255), 0.99
        elif index:
            return "☝ POINTING", (255, 0, 0), 0.99
        elif middle:
            return "🖕 MIDDLE", (255, 100, 150), 0.95
        elif ring:
            return "RING UP", (150, 100, 255), 0.90
        elif pinky:
            return "🤏 PINKY", (255, 200, 0), 0.90
    
    # Two finger gestures
    if num_extended == 2:
        if index and middle and not thumb and not ring and not pinky:
            return "✌ PEACE", (0, 255, 255), 0.99
        elif thumb and index and not middle and not ring and not pinky:
            return "🤌 PINCH", (127, 0, 255), 0.95
        elif thumb and pinky and not index and not middle and not ring:
            return "☎ CALL ME", (150, 150, 0), 0.95
        elif index and pinky and not thumb and not middle and not ring:
            return "🤘 ROCK", (100, 100, 255), 0.99
        else:
            return "TWO FINGERS", (200, 200, 100), 0.85
    
    # Three finger gestures
    if num_extended == 3:
        if thumb and index and middle and not ring and not pinky:
            return "🖐 3-FINGERS", (255, 127, 0), 0.95
        elif index and middle and ring and not thumb and not pinky:
            return "3️⃣ THREE", (100, 200, 100), 0.95
        elif index and middle and pinky and not thumb and not ring:
            return "🤟 SPIDERMAN", (150, 100, 200), 0.90
        else:
            return "THREE FINGERS", (200, 150, 50), 0.85
    
    # Four finger gestures
    if num_extended == 4:
        if index and middle and ring and pinky and not thumb:
            return "4️⃣ FOUR", (255, 0, 127), 0.98
        else:
            return "FOUR EXTENDED", (200, 100, 100), 0.85
    
    # All fingers extended
    if num_extended == 5:
        return "✋ OPEN PALM", (0, 255, 0), 0.99
    
    # Default for unmatched patterns
    pattern = "".join(["T" if fingers[0] else "_",
                       "I" if fingers[1] else "_",
                       "M" if fingers[2] else "_",
                       "R" if fingers[3] else "_",
                       "P" if fingers[4] else "_"])
    return f"GESTURE ({pattern})", (128, 128, 128), 0.60

def analyze_hand_gesture(hand_landmarks, w, h, hand_label=None):
    """
    Complete hand gesture analysis
    
    Args:
        hand_landmarks: MediaPipe hand landmarks
        w, h: Frame dimensions
        hand_label: "Left" or "Right" (from MediaPipe)
    
    Returns:
        {
            'gesture': gesture_name,
            'color': BGR color tuple,
            'confidence': float,
            'fingers': [5 booleans],
            'hand_type': "LEFT" or "RIGHT",
            'landmarks_pixel': pixel coordinates,
            'landmarks_normalized': normalized coordinates
        }
    """
    # Get normalized landmarks
    lm = normalize_landmarks(hand_landmarks)
    
    # Determine hand type
    if hand_label:
        # Use MediaPipe's label (mirror-aware)
        hand_type = hand_label
    else:
        # Detect from landmarks
        hand_type = get_hand_orientation(lm)
    
    # Count extended fingers
    fingers = count_fingers_enhanced(lm, hand_type)
    
    # Classify gesture
    gesture, color, confidence = classify_gesture(fingers, hand_type)
    
    # Convert to pixel coordinates
    lm_pixel = []
    for lm_item in lm:
        lm_pixel.append([int(lm_item[0] * w), int(lm_item[1] * h), lm_item[2]])
    
    return {
        'gesture': gesture,
        'color': color,
        'confidence': confidence,
        'fingers': fingers,
        'hand_type': hand_type,
        'landmarks_pixel': lm_pixel,
        'landmarks_normalized': lm,
        'finger_names': ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
    }

def draw_gesture_info(frame, analysis, position=None):
    """
    Draw detailed gesture information on frame
    
    Args:
        frame: Image to draw on
        analysis: Gesture analysis dictionary
        position: (x, y) tuple or None for auto (landmark-based)
    """
    if position is None:
        # Use wrist position
        wrist_x, wrist_y = analysis['landmarks_pixel'][0][:2]
        position = (wrist_x - 50, wrist_y - 40)
    
    x, y = position
    
    # Main gesture text
    gesture_text = analysis['gesture']
    color = analysis['color']
    confidence = analysis['confidence']
    
    cv2.putText(frame, gesture_text, (x, y),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)
    
    # Confidence and hand type
    info_text = f"{analysis['hand_type']} ({confidence*100:.0f}%)"
    cv2.putText(frame, info_text, (x, y + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 1)
    
    # Finger status
    fingers = analysis['fingers']
    finger_names = analysis['finger_names']
    status_text = " ".join([f"{finger_names[i][0]}:{'↑' if fingers[i] else '↓'}" 
                            for i in range(5)])
    cv2.putText(frame, status_text, (x, y + 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    # Draw skeleton with joints
    draw_hand_skeleton(frame, analysis['landmarks_pixel'])

def draw_hand_skeleton(frame, lm_pixel, thickness=2):
    """
    Draw hand skeleton with enhanced visualization
    
    Args:
        frame: Image to draw on
        lm_pixel: List of pixel coordinates
        thickness: Line thickness
    """
    # Hand connections (MediaPipe standard)
    connections = [
        (0, 1), (1, 2), (2, 3), (3, 4),      # Thumb
        (0, 5), (5, 6), (6, 7), (7, 8),      # Index
        (0, 9), (9, 10), (10, 11), (11, 12), # Middle
        (0, 13), (13, 14), (14, 15), (15, 16), # Ring
        (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
        (5, 9), (9, 13), (13, 17)            # Palm connections
    ]
    
    # Draw connections
    for start, end in connections:
        if start < len(lm_pixel) and end < len(lm_pixel):
            pt1 = tuple(lm_pixel[start][:2])
            pt2 = tuple(lm_pixel[end][:2])
            cv2.line(frame, pt1, pt2, (100, 100, 100), thickness)
    
    # Draw joints
    for i, lm in enumerate(lm_pixel):
        x, y = lm[:2]
        
        # Color code by finger
        if i == 0:
            color = (255, 0, 0)  # Wrist - blue
        elif i in [4, 8, 12, 16, 20]:
            color = (0, 255, 0)  # Tips - green
        else:
            color = (200, 200, 200)  # Others - gray
        
        cv2.circle(frame, (x, y), 5, color, -1)
        cv2.circle(frame, (x, y), 5, (0, 0, 0), 1)

if __name__ == "__main__":
    # Test
    print("Enhanced gesture detection module loaded successfully!")
    print("Supports: Both left and right hands with 15+ gestures")
