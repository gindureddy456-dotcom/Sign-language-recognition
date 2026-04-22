import cv2
import mediapipe as mp
import numpy as np
import os
# ----------------------------
# Mediapipe Hand Setup
# ----------------------------
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)
# ----------------------------
# Camera Start
# ----------------------------
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not opening")
    exit()
# ----------------------------
# Change gesture name here
# ----------------------------
gesture = "hello"   # change this each time

sequence_length = 30
# ----------------------------
# Auto create folder
# ----------------------------
folder = f"dataset/{gesture}"
os.makedirs(folder, exist_ok=True)
# Continue sample numbering
existing_files = [f for f in os.listdir(folder) if f.endswith(".npy")]
sample_count = len(existing_files)
print("📷 Camera started")
print("Press 's' to record")
print("Press 'q' to quit")
while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Failed to read frame")
        continue
    frame = cv2.flip(frame, 1)
    # Display instructions
    cv2.putText(
        frame,
        f"Gesture: {gesture}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )
    cv2.putText(
        frame,
        "Press S to Record",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2
    )
    cv2.imshow("Collect Sequences", frame)
    key = cv2.waitKey(1) & 0xFF
    # ----------------------------
    # Record sequence
    # ----------------------------
    if key == ord('s'):
        print(f"🎥 Recording sample {sample_count}...")
        sequence = []

        while len(sequence) < sequence_length:
            ret, frame = cap.read()

            if not ret:
                continue

            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            results = detector.detect(mp_image)

            landmarks = []

            if results.hand_landmarks:
                for hand_landmarks in results.hand_landmarks:
                    for lm in hand_landmarks:
                        landmarks.extend([lm.x, lm.y, lm.z])
                    # 63 features required
            if len(landmarks) == 63:
                sequence.append(landmarks)
            else:
                sequence.append([0] * 63)

            # show recording progress
            cv2.putText(
                frame,
                f"Recording: {len(sequence)}/30",
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )
            cv2.imshow("Collect Sequences", frame)
            cv2.waitKey(1)
        # Save sample
        file_path = os.path.join(folder, f"{sample_count}.npy")
        np.save(file_path, np.array(sequence))
        print(f"✅ Saved: {file_path}")
        sample_count += 1
    # ----------------------------
    # Quit
    # ----------------------------
    elif key == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()
print("✅ Data collection finished")
