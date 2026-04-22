import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model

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

print("📷 Starting camera...")
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not opening")
    print("Please check:")
    print("1. Camera is connected and not in use by another app")
    print("2. Camera drivers are properly installed")
    print("3. Camera permissions are granted")
    exit()

print("✅ Camera opened successfully!")

sequence = []
sequence_length = 30

print("🎥 Starting gesture recognition... Press 'q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Cannot read frame from camera")
        continue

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
        input_data = np.expand_dims(sequence, axis=0)
        prediction = model.predict(input_data, verbose=0)
        predicted_label = np.argmax(prediction)
        confidence = np.max(prediction)

        if confidence > 0.3:
            text = f"{labels[predicted_label]} ({confidence:.2f})"
        else:
            text = f"Low conf: {labels[predicted_label]} ({confidence:.2f})"

    # Display text on frame
    cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    # Show instructions
    cv2.putText(frame, "Press 'q' to quit", (20, frame.shape[0] - 20), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow("Sign Language Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("✅ Gesture recognition stopped")
