import numpy as np
import os

# Create better synthetic training data for all gestures
labels = {
    "hello": 0,
    "thank_you": 1,
    "sorry": 2,
    "no": 3,
    "yes": 4,
    "help": 5
}

# Clear existing dataset
import shutil
if os.path.exists("dataset"):
    shutil.rmtree("dataset")

# Create dataset folder
os.makedirs("dataset", exist_ok=True)

def generate_hello_sequence():
    """Hello gesture: waving motion"""
    sequence = []
    for frame in range(30):
        landmarks = []
        wave_offset = np.sin(frame * 0.3) * 0.2  # Waving motion
        
        for i in range(21):
            if i < 5:  # Fingers spread out for hello
                x = 0.5 + wave_offset + (i * 0.02)
                y = 0.3 - (i * 0.01)
            else:  # Palm and wrist
                x = 0.5 + wave_offset
                y = 0.5
            z = 0.0 + np.random.normal(0, 0.02)
            landmarks.extend([x, y, z])
        sequence.append(landmarks)
    return sequence

def generate_thank_you_sequence():
    """Thank you: hand forward, slightly bent"""
    sequence = []
    for frame in range(30):
        landmarks = []
        forward_motion = min(frame * 0.01, 0.3)  # Forward motion
        
        for i in range(21):
            if i < 5:  # Fingers together
                x = 0.7 + forward_motion
                y = 0.4 + (i * 0.005)
            else:  # Palm
                x = 0.7 + forward_motion
                y = 0.5
            z = -0.1 + np.random.normal(0, 0.02)
            landmarks.extend([x, y, z])
        sequence.append(landmarks)
    return sequence

def generate_sorry_sequence():
    """Sorry: hand to chest, circular motion"""
    sequence = []
    for frame in range(30):
        landmarks = []
        circle_x = np.sin(frame * 0.2) * 0.1
        circle_y = np.cos(frame * 0.2) * 0.1
        
        for i in range(21):
            x = 0.3 + circle_x
            y = 0.7 + circle_y
            z = 0.2 + np.random.normal(0, 0.02)
            landmarks.extend([x, y, z])
        sequence.append(landmarks)
    return sequence

def generate_no_sequence():
    """No: side to side motion"""
    sequence = []
    for frame in range(30):
        landmarks = []
        side_motion = np.sin(frame * 0.4) * 0.3  # Side to side
        
        for i in range(21):
            x = 0.5 + side_motion
            y = 0.4
            z = 0.0 + np.random.normal(0, 0.02)
            landmarks.extend([x, y, z])
        sequence.append(landmarks)
    return sequence

def generate_yes_sequence():
    """Yes: up and down nodding motion"""
    sequence = []
    for frame in range(30):
        landmarks = []
        up_motion = np.sin(frame * 0.3) * 0.2  # Up and down
        
        for i in range(21):
            x = 0.5
            y = 0.4 + up_motion
            z = 0.0 + np.random.normal(0, 0.02)
            landmarks.extend([x, y, z])
        sequence.append(landmarks)
    return sequence

def generate_help_sequence():
    """Help: raised hand, palm up"""
    sequence = []
    for frame in range(30):
        landmarks = []
        raise_motion = min(frame * 0.02, 0.3)  # Raise hand
        
        for i in range(21):
            x = 0.5
            y = 0.2 - raise_motion  # Hand raised up
            z = 0.1 + np.random.normal(0, 0.02)
            landmarks.extend([x, y, z])
        sequence.append(landmarks)
    return sequence

# Gesture generators
gesture_generators = {
    "hello": generate_hello_sequence,
    "thank_you": generate_thank_you_sequence,
    "sorry": generate_sorry_sequence,
    "no": generate_no_sequence,
    "yes": generate_yes_sequence,
    "help": generate_help_sequence
}

# Generate training data for each gesture
for gesture, generator in gesture_generators.items():
    folder = f"dataset/{gesture}"
    os.makedirs(folder, exist_ok=True)
    
    # Generate 10 samples per gesture with variations
    for sample in range(10):
        sequence = generator()
        
        # Add random variations to each sample
        varied_sequence = []
        for frame_data in sequence:
            varied_frame = []
            for i, coord in enumerate(frame_data):
                # Add small random variations
                noise = np.random.normal(0, 0.01)
                varied_frame.append(coord + noise)
            varied_sequence.append(varied_frame)
        
        # Save the sequence
        file_path = os.path.join(folder, f"{sample}.npy")
        np.save(file_path, np.array(varied_sequence))
        print(f"Generated: {file_path}")

print("Better training data generated successfully!")
print(f"Total samples: {len(labels) * 10}")
