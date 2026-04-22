import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from collections import deque, defaultdict
import time
import json

print("=== ADVANCED GESTURE STABILITY ANALYZER ===")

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

print("Camera started - Analyzing gesture stability...")

# Advanced stability tracking
sequence = []
sequence_length = 30

# Stability metrics
prediction_history = deque(maxlen=20)
confidence_history = deque(maxlen=20)
gesture_counts = defaultdict(int)
total_predictions = 0
high_confidence_predictions = 0

# Stability analysis variables
current_streak = 0
max_streak = 0
current_gesture = None
stable_gestures = set()
unstable_transitions = 0

# Performance metrics
frame_count = 0
start_time = time.time()
fps_update_time = time.time()
fps_frame_count = 0
current_fps = 0

# Confidence analysis
confidence_ranges = {label: [] for label in labels}
stability_scores = {label: 0 for label in labels}

def calculate_stability_score(gesture, recent_predictions, recent_confidences):
    """Calculate stability score for a gesture"""
    if not recent_predictions:
        return 0
    
    # Count occurrences in recent history
    gesture_count = sum(1 for pred in recent_predictions if pred == gesture)
    total_count = len(recent_predictions)
    
    if total_count == 0:
        return 0
    
    # Frequency score (0-1)
    frequency_score = gesture_count / total_count
    
    # Average confidence for this gesture
    gesture_confidences = [conf for pred, conf in zip(recent_predictions, recent_confidences) if pred == gesture]
    avg_confidence = sum(gesture_confidences) / len(gesture_confidences) if gesture_confidences else 0
    
    # Combined stability score
    stability_score = frequency_score * avg_confidence
    return stability_score

def get_stability_level(score):
    """Get stability level based on score"""
    if score >= 0.8:
        return "VERY STABLE", (0, 255, 0)
    elif score >= 0.6:
        return "STABLE", (0, 255, 255)
    elif score >= 0.4:
        return "MODERATE", (255, 255, 0)
    elif score >= 0.2:
        return "UNSTABLE", (255, 165, 0)
    else:
        return "VERY UNSTABLE", (255, 0, 0)

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    frame_count += 1
    fps_frame_count += 1
    
    # Update FPS
    current_time = time.time()
    if current_time - fps_update_time >= 1.0:
        current_fps = fps_frame_count / (current_time - fps_update_time)
        fps_frame_count = 0
        fps_update_time = current_time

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

    # Make prediction
    current_prediction = "No gesture"
    current_confidence = 0
    
    if len(sequence) == sequence_length:
        try:
            input_data = np.expand_dims(sequence, axis=0)
            prediction = model.predict(input_data, verbose=0)
            predicted_label = np.argmax(prediction)
            confidence = np.max(prediction)
            
            current_prediction = labels[predicted_label]
            current_confidence = confidence
            
            # Update tracking variables
            prediction_history.append(current_prediction)
            confidence_history.append(current_confidence)
            gesture_counts[current_prediction] += 1
            total_predictions += 1
            
            if confidence > 0.5:
                high_confidence_predictions += 1
            
            # Track streaks
            if current_gesture == current_prediction:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                if current_gesture is not None:
                    unstable_transitions += 1
                current_gesture = current_prediction
                current_streak = 1
            
            # Update confidence ranges
            confidence_ranges[current_prediction].append(confidence)
            
            # Calculate stability scores for all gestures
            recent_predictions = list(prediction_history)
            recent_confidences = list(confidence_history)
            
            for gesture in labels:
                score = calculate_stability_score(gesture, recent_predictions, recent_confidences)
                stability_scores[gesture] = score
                
                if score >= 0.7:
                    stable_gestures.add(gesture)
            
        except Exception as e:
            current_prediction = f"Error: {str(e)[:10]}"

    # Display comprehensive stability information
    y_offset = 30
    
    # Current prediction with confidence
    text = f"Current: {current_prediction} ({current_confidence:.2f})"
    cv2.putText(frame, text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    y_offset += 30
    
    # Current streak
    if current_gesture:
        streak_text = f"Streak: {current_streak} ({current_gesture})"
        cv2.putText(frame, streak_text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        y_offset += 25
    
    # Overall stability metrics
    if total_predictions > 0:
        confidence_rate = high_confidence_predictions / total_predictions
        stability_rate = len(stable_gestures) / len(labels)
        
        metrics_text = f"High Conf: {confidence_rate:.1%} | Stable Gestures: {stability_rate:.1%}"
        cv2.putText(frame, metrics_text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        y_offset += 25
    
    # Top 3 most stable gestures
    sorted_gestures = sorted(stability_scores.items(), key=lambda x: x[1], reverse=True)[:3]
    cv2.putText(frame, "Top Stable Gestures:", (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
    y_offset += 20
    
    for i, (gesture, score) in enumerate(sorted_gestures):
        if score > 0:
            level, color = get_stability_level(score)
            text = f"{i+1}. {gesture}: {score:.2f} ({level})"
            cv2.putText(frame, text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
            y_offset += 18
    
    y_offset += 10
    
    # Performance metrics
    cv2.putText(frame, f"FPS: {current_fps:.1f} | Frames: {frame_count}", (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    y_offset += 20
    
    # Hand detection status
    hand_status = "Hand Detected" if len(landmarks) == 63 else "No Hand"
    hand_color = (0, 255, 0) if len(landmarks) == 63 else (0, 0, 255)
    cv2.putText(frame, hand_status, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, hand_color, 1)
    y_offset += 20
    
    # Recent prediction history
    if len(prediction_history) >= 5:
        recent_preds = list(prediction_history)[-5:]
        history_text = f"Recent: {' -> '.join(recent_preds)}"
        cv2.putText(frame, history_text, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
    
    # Instructions
    cv2.putText(frame, "Press 'q' to quit | 's' to save report", (20, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow("Gesture Stability Analyzer", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('s'):
        # Save stability report
        report = {
            "analysis_time": time.time(),
            "total_frames": frame_count,
            "total_predictions": total_predictions,
            "high_confidence_rate": high_confidence_predictions / total_predictions if total_predictions > 0 else 0,
            "max_streak": max_streak,
            "unstable_transitions": unstable_transitions,
            "stable_gestures": list(stable_gestures),
            "gesture_counts": dict(gesture_counts),
            "stability_scores": {k: float(v) for k, v in stability_scores.items()},
            "confidence_ranges": {k: [float(x) for x in v] for k, v in confidence_ranges.items() if v}
        }
        
        with open("stability_report.json", "w") as f:
            json.dump(report, f, indent=2)
        print("Stability report saved to stability_report.json")

# Final analysis
total_time = time.time() - start_time
avg_fps = frame_count / total_time if total_time > 0 else 0

print(f"\n=== GESTURE STABILITY ANALYSIS RESULTS ===")
print(f"Total frames processed: {frame_count}")
print(f"Average FPS: {avg_fps:.2f}")
print(f"Total predictions made: {total_predictions}")
print(f"High confidence rate: {high_confidence_predictions/total_predictions:.1%}" if total_predictions > 0 else "No predictions")
print(f"Maximum gesture streak: {max_streak}")
print(f"Unstable transitions: {unstable_transitions}")
print(f"Stable gestures: {stable_gestures}")

print(f"\n=== GESTURE STABILITY SCORES ===")
for gesture, score in sorted(stability_scores.items(), key=lambda x: x[1], reverse=True):
    level, _ = get_stability_level(score)
    print(f"{gesture}: {score:.3f} ({level})")

print(f"\n=== GESTURE FREQUENCY ===")
for gesture, count in sorted(gesture_counts.items(), key=lambda x: x[1], reverse=True):
    percentage = count / total_predictions * 100 if total_predictions > 0 else 0
    print(f"{gesture}: {count} ({percentage:.1f}%)")

cap.release()
cv2.destroyAllWindows()
print("Stability analysis completed")
