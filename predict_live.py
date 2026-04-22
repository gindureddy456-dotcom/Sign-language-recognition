import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

print("Loading model...")
model = load_model("model.h5")
print("Model loaded successfully")

labels = ["hello", "thank_you", "sorry", "no","yes","help"]

base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera not opening")
    exit()

print("📷 Camera started... Press q to quit")

sequence = []
sequence_length = 30

while True:
    ret, frame = cap.read()

    if not ret:
        continue

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = detector.detect(mp_image)

    landmarks = []

    if result.hand_landmarks:
        for hand_landmarks in result.hand_landmarks:
            for lm in hand_landmarks:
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

    cv2.putText(
        frame,
        text,
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.imshow("Sign Language Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()