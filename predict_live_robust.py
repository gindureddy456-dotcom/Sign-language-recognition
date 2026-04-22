import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model
import time

print("🔹 Loading model...")
model = load_model("model.h5")
print("✅ Model loaded successfully")

labels = ["hello", "thank_you", "sorry", "no", "yes", "help"]

# Initialize MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Try different camera backends
def initialize_camera():
    print("📷 Attempting to initialize camera...")
    
    # Try different camera indices and backends
    camera_configs = [
        (0, cv2.CAP_DSHOW),    # DirectShow
        (0, cv2.CAP_MSMF),     # Media Foundation
        (1, cv2.CAP_DSHOW),    # Try camera index 1
        (0, cv2.CAP_ANY),       # Any backend
    ]
    
    for cam_idx, backend in camera_configs:
        print(f"Trying camera {cam_idx} with backend {backend}...")
        cap = cv2.VideoCapture(cam_idx, backend)
        
        # Give camera time to initialize
        time.sleep(1)
        
        if cap.isOpened():
            # Try to read a few frames to ensure it's working
            for i in range(3):
                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"✅ Camera {cam_idx} with backend {backend} working!")
                    return cap
                time.sleep(0.1)
            
            cap.release()
        else:
            cap.release()
    
    return None

cap = initialize_camera()

if cap is None:
    print("❌ Could not initialize any camera!")
    print("Possible solutions:")
    print("1. Check camera connection")
    print("2. Close other camera applications")
    print("3. Restart computer")
    print("4. Check camera drivers")
    exit(1)

print("🎥 Starting gesture recognition... Press 'q' to quit")
print("💡 If camera window doesn't appear, check if it's behind other windows")

sequence = []
sequence_length = 30
frame_count = 0

while True:
    ret, frame = cap.read()
    
    if not ret or frame is None:
        print(f"⚠️ Frame read error at frame {frame_count}")
        time.sleep(0.1)
        continue
    
    frame_count += 1
    frame = cv2.flip(frame, 1)
    
    # Convert to RGB for MediaPipe
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    landmarks = []
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])
    
    if len(landmarks) == 63:
        sequence.append(landmarks)
    else:
        sequence.append([0] * 63)

    sequence = sequence[-sequence_length:]

    text = "Show gesture..."

    if len(sequence) == sequence_length:
        try:
            input_data = np.expand_dims(sequence, axis=0)
            prediction = model.predict(input_data, verbose=0)
            predicted_label = np.argmax(prediction)
            confidence = np.max(prediction)

            if confidence > 0.3:
                text = f"{labels[predicted_label]} ({confidence:.2f})"
            else:
                text = f"Low conf: {labels[predicted_label]} ({confidence:.2f})"
        except Exception as e:
            text = f"Prediction error: {str(e)[:20]}"

    # Display text on frame
    cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    # Show instructions and frame count
    cv2.putText(frame, f"Frame: {frame_count}", (20, frame.shape[0] - 50), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, "Press 'q' to quit", (20, frame.shape[0] - 20), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    try:
        cv2.imshow("Sign Language Recognition", frame)
    except Exception as e:
        print(f"⚠️ Display error: {e}")
        break

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('r'):  # Add refresh option
        print("🔄 Refreshing camera...")
        cap.release()
        time.sleep(1)
        cap = initialize_camera()
        if cap is None:
            print("❌ Camera refresh failed!")
            break

cap.release()
cv2.destroyAllWindows()
print("✅ Gesture recognition stopped")
