import cv2

def main():
    # 0 means default camera (usually your laptop webcam)
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    while True:
        # Read a frame from the webcam
        ret, frame = cap.read()

        # If frame not read correctly, break
        if not ret:
            print("Error: Failed to grab frame.")
            break

        # Show the frame in a window
        cv2.imshow("Webcam - Press Q to Quit", frame)

        # Wait 1 ms and check if 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release the webcam and close windows
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
