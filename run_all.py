"""
Integrated Gesture and Emotion Detection System with Depth Sensing
Combines hand gesture recognition with facial emotion detection
Enhanced with depth camera support for improved hand segmentation
"""

import cv2
import mediapipe as mp
from fer.fer import FER
import math
import time
import numpy as np
from depth_config import (
    get_depth_camera, apply_depth_mask, visualize_depth, 
    fuse_depth_with_landmarks, DepthAnalyzer, draw_depth_info,
    create_depth_heatmap, detect_hand_distance, estimate_hand_size
)
from gesture_enhanced import analyze_hand_gesture, draw_gesture_info

# Initialize MediaPipe with HEAVY model for better accuracy
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    model_complexity=1,  # 0=Lite, 1=Full (more accurate)
    min_detection_confidence=0.6,  # Higher confidence threshold
    min_tracking_confidence=0.6
)

# Initialize emotion detector
print("Initializing emotion detector...")
emotion_detector = FER(mtcnn=False)

# Initialize depth camera (auto-detect or fallback to mock)
print("Initializing depth camera...")
depth_camera = get_depth_camera(camera_type='auto')

print("Opening webcam...")
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Performance tracking
start_time = time.time()
frame_count = 0
show_depth = False
show_3d_info = False
show_heatmap = False

# Gesture smoothing (to reduce flicker)
gesture_history = []
gesture_history_size = 3  # Keep last 3 gestures

# Initialize depth analyzer
depth_analyzer = DepthAnalyzer()

# Enhanced gesture detection initialized

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    
    frame_count += 1
    depth_frame = None
    depth_color_frame = None
    
    # Get depth data if using depth camera (separate from RGB webcam)
    if depth_camera.is_available and hasattr(depth_camera, 'get_frames'):
        try:
            depth_rgb, depth_data = depth_camera.get_frames()
            if depth_data is not None:
                depth_frame = depth_data
                depth_color_frame = visualize_depth(depth_data)
                # Apply depth masking for better hand segmentation
                frame_masked = apply_depth_mask(frame, depth_data, min_depth=200, max_depth=1500)
                if frame_masked is not None:
                    frame = frame_masked
        except Exception as e:
            print(f"[DEPTH] Error processing depth frame: {e}")
    
    # Flip frame for mirror effect
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    
    # Process hands
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)
    
    # Draw hand landmarks and detect gestures
    gesture_info = []
    if results.multi_hand_landmarks:
        for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            # Get hand label (LEFT or RIGHT) and confidence score
            hand_label = "RIGHT"  # Default
            hand_confidence = 0.0
            if results.multi_handedness and idx < len(results.multi_handedness):
                classification = results.multi_handedness[idx].classification[0]
                hand_label = classification.label
                hand_confidence = classification.score
            
            # Draw skeleton with custom style
            mp_drawing.draw_landmarks(
                frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=3),
                mp_drawing.DrawingSpec(color=(255, 255, 255), thickness=2)
            )
            
            # Extract landmarks
            lm = [[lm.x, lm.y, lm.z] for lm in hand_landmarks.landmark]
            
            # Enhance landmarks with depth if available
            depth_confidence = 1.0
            depth_stats = None
            hand_distance = None
            hand_size = None
            
            if depth_frame is not None:
                try:
                    lm_enhanced = fuse_depth_with_landmarks(lm, depth_frame, w, h)
                    depth_confidence = np.mean([l[3] for l in lm_enhanced]) if lm_enhanced else 1.0
                    
                    # Analyze hand depth
                    depth_stats = depth_analyzer.analyze_hand_depth(depth_frame, lm, w, h)
                    
                    # Estimate hand distance and size
                    hand_distance, distance_reliability = detect_hand_distance(depth_frame, lm, w, h)
                    hand_size = estimate_hand_size(depth_frame, lm, w, h, hand_distance)
                except Exception as e:
                    pass
            
            # Analyze gesture with enhanced detection (includes left/right hand support)
            analysis = analyze_hand_gesture(lm, w, h, hand_label)
            gesture = analysis['gesture']
            color = analysis['color']
            confidence = analysis['confidence']
            gesture_info.append((gesture, color))
            
            # Draw gesture info with COMPACT PROFESSIONAL visualization
            hand_x = int(lm[0][0] * w)
            hand_y = int(lm[0][1] * h)
            
            # Smart positioning to avoid overlap
            # Prefer top-right, fall back to bottom-right if needed
            gesture_display_y = max(30, hand_y - 60) if hand_y > h // 2 else min(h - 100, hand_y + 80)
            gesture_display_x = max(10, min(hand_x - 80, w - 280))
            
            # Draw professional gesture display box (SMALLER)
            gesture_label = f"{gesture} {confidence*100:.0f}% [{hand_label}]"
            (text_width, text_height), baseline = cv2.getTextSize(gesture_label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 1)
            
            # Main gesture box dimensions (COMPACT)
            box_padding = 8
            box_x1 = gesture_display_x - box_padding
            box_y1 = gesture_display_y - text_height - box_padding - 5
            box_x2 = gesture_display_x + text_width + box_padding
            box_y2 = gesture_display_y + baseline + box_padding
            
            # Draw dark background for text
            cv2.rectangle(frame, (box_x1, box_y1), (box_x2, box_y2), (10, 10, 10), -1)
            # Draw thin colored border
            cv2.rectangle(frame, (box_x1, box_y1), (box_x2, box_y2), color, 2)
            # Draw inner subtle border
            cv2.rectangle(frame, (box_x1 + 2, box_y1 + 2), (box_x2 - 2, box_y2 - 2), (70, 70, 70), 1)
            
            # Draw gesture text with bright white (SMALLER FONT)
            cv2.putText(frame, gesture_label, (gesture_display_x, gesture_display_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)
            
            # Draw finger status indicators (BELOW AND SPACED OUT)
            finger_names = ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
            fingers = analysis['fingers']
            num_fingers = sum(fingers)
            finger_indicators = " ".join([f"{n[0]}:{'1' if f else '0'}" for n, f in zip(finger_names, fingers)])
            
            (finger_width, finger_height), _ = cv2.getTextSize(finger_indicators, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
            
            # Finger status box (below gesture, with spacing)
            finger_box_padding = 6
            finger_y1 = gesture_display_y + text_height + 15
            finger_x1 = gesture_display_x - finger_box_padding
            finger_x2 = gesture_display_x + finger_width + finger_box_padding
            finger_y2 = finger_y1 + finger_height + finger_box_padding + 4
            
            # Ensure finger box doesn't go off-screen
            if finger_y2 < h - 10:
                # Draw finger status background
                cv2.rectangle(frame, (finger_x1, finger_y1), (finger_x2, finger_y2), (15, 25, 15), -1)
                cv2.rectangle(frame, (finger_x1, finger_y1), (finger_x2, finger_y2), (100, 220, 100), 2)
                cv2.rectangle(frame, (finger_x1 + 2, finger_y1 + 2), (finger_x2 - 2, finger_y2 - 2), (60, 120, 60), 1)
                
                # Draw finger text with green color (SMALLER)
                cv2.putText(frame, finger_indicators, (gesture_display_x, finger_y1 + finger_height + 2), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (120, 255, 120), 1)
            
            # Draw FINGER COUNT prominently
            count_text = f"Fingers: {num_fingers}/5"
            count_y = finger_y2 + 25
            cv2.putText(frame, count_text, (gesture_display_x, count_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            # Draw 3D info if enabled
            if show_3d_info and depth_stats:
                info_y = gesture_display_y + 80
                if hand_distance:
                    cv2.putText(frame, f"Distance: {hand_distance:.0f}mm", 
                               (hand_x, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
                    info_y += 25
                if hand_size and hand_size[0]:
                    cv2.putText(frame, f"Size: {hand_size[0]:.0f}x{hand_size[1]:.0f}px", 
                               (hand_x, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
    else:
        # No hands detected - show prominent message
        cv2.putText(frame, "Show your hands to the camera!", (10, 80), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.putText(frame, "Both LEFT and RIGHT hands supported", (10, 120), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 1)
    
    # Show hand count at top of screen
    num_hands = len(results.multi_hand_landmarks) if results.multi_hand_landmarks else 0
    cv2.putText(frame, f"Hands Detected: {num_hands}/2", (10, 30), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0) if num_hands > 0 else (0, 0, 255), 2)
    
    # Detect emotions
    emotions = emotion_detector.detect_emotions(frame)
    
    if emotions:
        for face in emotions:
            (x, y, w_box, h_box) = face["box"]
            emotion_scores = face["emotions"]
            
            # Get top emotion
            top_emotion = max(emotion_scores, key=emotion_scores.get)
            confidence = emotion_scores[top_emotion]
            
            # Color mapping for emotions
            emotion_colors = {
                'happy': (0, 255, 0),      # Green
                'sad': (0, 0, 255),        # Red
                'angry': (0, 100, 255),    # Orange
                'surprise': (255, 255, 0), # Cyan
                'fear': (128, 0, 128),     # Purple
                'disgust': (255, 0, 0),    # Blue
                'neutral': (200, 200, 200) # Gray
            }
            
            color = emotion_colors.get(top_emotion, (200, 200, 200))
            
            # Draw bounding box
            cv2.rectangle(frame, (x, y), (x + w_box, y + h_box), color, 2)
            
            # Get top 3 emotions
            sorted_emotions = sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)[:3]
            emotion_text = f"{top_emotion.upper()} {confidence*100:.0f}%"
            
            # Draw emotion label
            cv2.putText(frame, emotion_text, (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            
            # Print to terminal
            emotion_line = f"[{top_emotion.upper()}] " + " | ".join(
                [f"{e[0]}: {e[1]*100:.1f}%" for e in sorted_emotions]
            )
            print(emotion_line)
    else:
        cv2.putText(frame, "No faces detected", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    
    # Calculate and display FPS
    elapsed = time.time() - start_time
    fps = frame_count / elapsed if elapsed > 0 else 0
    cv2.putText(frame, f"FPS: {fps:.1f}", (w - 150, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Display depth quality info
    if depth_frame is not None:
        quality, quality_status = depth_analyzer.get_depth_quality(depth_frame)
        cv2.putText(frame, f"Depth: {quality_status} ({quality:.0f}%)", (w - 300, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0) if quality > 60 else (0, 165, 255), 2)
    
    # Display gesture info on screen
    if gesture_info:
        gesture_text = " | ".join([f"{g[0]}" for g in gesture_info])
        cv2.putText(frame, gesture_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    
    # Display depth status
    depth_status = "Depth: ON" if depth_camera.is_available else "Depth: OFF"
    depth_color = (0, 255, 0) if depth_camera.is_available else (0, 165, 255)
    cv2.putText(frame, depth_status, (w - 200, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, depth_color, 2)
    
    # Show frame
    display_frame = frame.copy()
    
    # Show enhanced heatmap if enabled
    if show_heatmap and depth_frame is not None:
        heatmap = create_depth_heatmap(depth_frame, cv2.COLORMAP_TURBO)
        display_frame = np.hstack([display_frame, heatmap])
    elif show_depth and depth_color_frame is not None:
        # Create side-by-side display
        display_frame = np.hstack([display_frame, depth_color_frame])
    
    cv2.imshow("Gesture & Emotion Detection + Depth Analysis", display_frame)
    
    # Exit on Q/ESC, toggle modes with D/3/H
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q') or key == 27:
        break
    elif key == ord('d'):
        show_depth = not show_depth
        show_heatmap = False  # Turn off heatmap when toggling depth
        print(f"Depth visualization: {'ON' if show_depth else 'OFF'}")
    elif key == ord('3'):
        show_3d_info = not show_3d_info
        print(f"3D info (distance & size): {'ON' if show_3d_info else 'OFF'}")
    elif key == ord('h'):
        show_heatmap = not show_heatmap
        show_depth = False  # Turn off regular depth when toggling heatmap
        print(f"Enhanced heatmap: {'ON' if show_heatmap else 'OFF'}")

# Cleanup
total_elapsed = time.time() - start_time
avg_fps = frame_count / total_elapsed if total_elapsed > 0 else 0
print(f"\nTotal frames processed: {frame_count}")
print(f"Total time: {total_elapsed:.2f} seconds")
print(f"Average FPS: {avg_fps:.1f}")
print(f"Depth camera used: {'Intel RealSense' if depth_camera.is_available else 'Mock/Fallback'}")
cap.release()
depth_camera.close()
cv2.destroyAllWindows()
