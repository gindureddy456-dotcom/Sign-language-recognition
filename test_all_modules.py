import sys
import os

print("=== COMPREHENSIVE MODULE TESTING ===")

# Test 1: Basic Python imports
print("\n1. Testing basic imports...")
try:
    import numpy as np
    print("   numpy: OK")
except Exception as e:
    print(f"   numpy: ERROR - {e}")

try:
    import cv2
    print("   cv2: OK")
except Exception as e:
    print(f"   cv2: ERROR - {e}")

try:
    import tensorflow as tf
    print("   tensorflow: OK")
except Exception as e:
    print(f"   tensorflow: ERROR - {e}")

try:
    import flask
    print("   flask: OK")
except Exception as e:
    print(f"   flask: ERROR - {e}")

try:
    import werkzeug.security
    print("   werkzeug: OK")
except Exception as e:
    print(f"   werkzeug: ERROR - {e}")

# Test 2: MediaPipe specific
print("\n2. Testing MediaPipe...")
try:
    import mediapipe as mp
    print("   mediapipe: OK")
    
    # Test different API approaches
    try:
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        print("   mediapipe.solutions.hands: OK")
    except AttributeError as e:
        print(f"   mediapipe.solutions.hands: ERROR - {e}")
        
        # Try task-based API
        try:
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
            print("   mediapipe.tasks.vision: OK")
        except Exception as e2:
            print(f"   mediapipe.tasks.vision: ERROR - {e2}")
            
except Exception as e:
    print(f"   mediapipe: ERROR - {e}")

# Test 3: Model loading
print("\n3. Testing model loading...")
try:
    from tensorflow.keras.models import load_model
    if os.path.exists("model.h5"):
        model = load_model("model.h5")
        print("   model.h5: OK")
    else:
        print("   model.h5: NOT FOUND")
except Exception as e:
    print(f"   model loading: ERROR - {e}")

# Test 4: Dataset
print("\n4. Testing dataset...")
if os.path.exists("dataset"):
    gestures = os.listdir("dataset")
    print(f"   dataset found with {len(gestures)} gestures: {gestures}")
    
    for gesture in gestures:
        gesture_path = os.path.join("dataset", gesture)
        if os.path.isdir(gesture_path):
            samples = [f for f in os.listdir(gesture_path) if f.endswith(".npy")]
            print(f"   {gesture}: {len(samples)} samples")
else:
    print("   dataset: NOT FOUND")

# Test 5: Camera
print("\n5. Testing camera...")
try:
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret and frame is not None:
            print("   camera: OK")
        else:
            print("   camera: ERROR - Cannot read frames")
        cap.release()
    else:
        print("   camera: ERROR - Cannot open")
except Exception as e:
    print(f"   camera: ERROR - {e}")

# Test 6: Hand landmark file
print("\n6. Testing hand landmark file...")
if os.path.exists("hand_landmarker.task"):
    print("   hand_landmarker.task: OK")
else:
    print("   hand_landmarker.task: NOT FOUND")

print("\n=== MODULE TESTING COMPLETE ===")
print("\nSUMMARY:")
print("If any module shows ERROR, we need to fix it before proceeding.")
print("If all modules show OK, the system should work properly.")
