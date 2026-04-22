import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from collections import deque
import time

print("=== GESTURE STABILITY MONITOR ===")

# Load model
print("Loading model...")
model = load_model("model.h5")
print("Model loaded successfully")

labels = ["hello", "thank_you", "sorry", "no", "yes", "help"]

# Initialize MediaPipe
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)

# Initialize camera
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Camera not opening")
    exit()

print("Camera started - Monitoring gesture stability...")

# Stability tracking variables
sequence = []
sequence_length = 30
prediction_history = deque(maxlen=10)  # Last 10 predictions
confidence_history = deque(maxlen=10)  # Last 10 confidence scores
stable_prediction = None
stable_confidence = 0
stability_counter = 0
required_stable_frames = 5  # Need 5 consecutive same predictions

# Performance metrics
frame_count = 0
start_time = time.time()
fps_counter = 0
fps_start_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    frame_count += 1
    fps_counter += 1
    
    # Calculate FPS
    if time.time() - fps_start_time >= 1.0:
        fps = fps_counter / (time.time() - fps_start_time)
        fps_counter = 0
        fps_start_time = time.time()
    else:
        fps = 0

    frame = cv2.flip(frame, 1)
    
    # Process frame for hand detection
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

    # Make prediction when we have enough frames
    current_prediction = "Show gesture..."
    current_confidence = 0
    
    if len(sequence) == sequence_length:
        try:
            input_data = np.expand_dims(sequence, axis=0)
            prediction = model.predict(input_data, verbose=0)
            predicted_label = np.argmax(prediction)
            confidence = np.max(prediction)
            
            current_prediction = labels[predicted_label]
            current_confidence = confidence
            
            # Add to history
            prediction_history.append(current_prediction)
            confidence_history.append(current_confidence)
            
            # Check for stability
            if len(prediction_history) >= required_stable_frames:
                recent_predictions = list(prediction_history)[-required_stable_frames:]
                recent_confidences = list(confidence_history)[-required_stable_frames:]
                
                # Check if all recent predictions are the same
                if all(pred == recent_predictions[0] for pred in recent_predictions):
                    avg_confidence = sum(recent_confidences) / len(recent_confidences)
                    
                    if avg_confidence > 0.5:  # Confidence threshold for stability
                        stable_prediction = recent_predictions[0]
                        stable_confidence = avg_confidence
                        stability_counter = required_stable_frames
                    else:
                        stability_counter = max(0, stability_counter - 1)
                else:
                    stability_counter = max(0, stability_counter - 1)
                    
        except Exception as e:
            current_prediction = f"Error: {str(e)[:15]}"

    # Display information on frame
    y_offset = 30
    
    # Current prediction
    text = f"Current: {current_prediction} ({current_confidence:.2f})"
    cv2.putText(frame, text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    y_offset += 30
    
    # Stable prediction
    if stable_prediction:
        stability_color = (0, 255, 0) if stability_counter >= required_stable_frames else (255, 255, 0)
        text = f"STABLE: {stable_prediction} ({stable_confidence:.2f})"
        cv2.putText(frame, text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.8, stability_color, 2)
        y_offset += 30
        
        # Stability indicator
        stability_text = f"Stability: {stability_counter}/{required_stable_frames}"
        cv2.putText(frame, stability_text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, stability_color, 2)
        y_offset += 30
    else:
        cv2.putText(frame, "STABLE: None", (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
        y_offset += 30
    
    # Prediction history
    if len(prediction_history) > 0:
        history_text = f"History: {list(prediction_history)[-5:]}"
        cv2.putText(frame, history_text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        y_offset += 25
    
    # FPS and performance
    cv2.putText(frame, f"FPS: {fps:.1f}", (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    y_offset += 25
    
    # Hand detection status
    hand_status = "Hand Detected" if len(landmarks) == 63 else "No Hand"
    hand_color = (0, 255, 0) if len(landmarks) == 63 else (0, 0, 255)
    cv2.putText(frame, hand_status, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, hand_color, 1)
    
    # Instructions
    cv2.putText(frame, "Press 'q' to quit", (20, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow("Gesture Stability Monitor", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Final statistics
total_time = time.time() - start_time
avg_fps = frame_count / total_time if total_time > 0 else 0

print(f"\n=== STABILITY MONITORING RESULTS ===")
print(f"Total frames processed: {frame_count}")
print(f"Average FPS: {avg_fps:.2f}")
print(f"Final stable prediction: {stable_prediction}")
print(f"Final stable confidence: {stable_confidence:.2f}")
print(f"Stability counter: {stability_counter}/{required_stable_frames}")

cap.release()
cv2.destroyAllWindows()
print("Stability monitoring stopped")
