import cv2
from fer.fer import FER
import time

def main():
    print("Initializing emotion detector...")
    detector = FER(mtcnn=False)  # Faster without MTCNN
    
    print("Opening webcam...")
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return
    
    print("Webcam opened successfully!")
    print("Emotions: Happy, Sad, Angry, Surprise, Fear, Disgust, Neutral")
    print("Press Q to exit\n")
    
    frame_count = 0
    start_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]

        # Display FPS
        fps = frame_count / (time.time() - start_time)
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # FER needs RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Detect emotions
        results = detector.detect_emotions(rgb_frame)
        
        if not results:
            cv2.putText(frame, "No face detected", (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        for r in results:
            (x, y, w_box, h_box) = r["box"]
            emotions = r["emotions"]

            # Top 3 emotions
            top_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)[:3]
            top_expression = top_emotions[0][0]
            score = top_emotions[0][1]
            
            # Determine color based on emotion
            emotion_colors = {
                'happy': (0, 255, 0),      # Green
                'sad': (0, 0, 255),        # Red
                'angry': (0, 100, 255),    # Orange
                'surprise': (255, 255, 0), # Cyan
                'fear': (128, 0, 128),     # Purple
                'disgust': (255, 0, 0),    # Blue
                'neutral': (200, 200, 200) # Gray
            }
            
            box_color = emotion_colors.get(top_expression, (0, 255, 0))

            # Draw bounding box & label
            cv2.rectangle(frame, (x, y), (x + w_box, y + h_box), box_color, 2)
            
            # Main emotion with confidence
            cv2.putText(frame, f"{top_expression} {score:.2%}", (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, box_color, 2)
            
            # Display all emotions as text
            y_offset = y + h_box + 25
            cv2.putText(frame, "Emotions:", (x, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            for i, (emotion, score) in enumerate(top_emotions):
                y_offset += 20
                cv2.putText(frame, f"{emotion}: {score:.1%}", (x, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # Print to terminal
            emotion_str = " | ".join([f"{e}: {s:.1%}" for e, s in top_emotions])
            print(f"[{top_expression.upper()}] {emotion_str}")

        cv2.imshow("Emotion Recognition - Press Q to quit", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            print(f"\nTotal frames processed: {frame_count}")
            print("Exiting...")
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
