import numpy as np
import os

# Create synthetic training data for all gestures
labels = {
    "hello": 0,
    "thank_you": 1,
    "sorry": 2,
    "no": 3,
    "yes": 4,
    "help": 5
}

# Create dataset folder
os.makedirs("dataset", exist_ok=True)

# Generate synthetic data for each gesture
for gesture, label in labels.items():
    folder = f"dataset/{gesture}"
    os.makedirs(folder, exist_ok=True)
    
    # Generate 5 samples per gesture
    for sample in range(5):
        # Create synthetic hand landmark data (63 features for 21 landmarks * 3 coordinates)
        sequence = []
        for frame in range(30):  # 30 frames per sequence
            # Generate random hand landmarks with some pattern based on gesture
            landmarks = []
            for i in range(21):  # 21 hand landmarks
                # Add some variation based on gesture type
                base_x = np.random.normal(0.5, 0.1)
                base_y = np.random.normal(0.5, 0.1)
                base_z = np.random.normal(0, 0.05)
                
                # Add gesture-specific patterns
                if gesture == "hello":
                    base_x += 0.1 * (i % 3)
                elif gesture == "thank_you":
                    base_y += 0.1 * (i % 2)
                elif gesture == "sorry":
                    base_z += 0.05 * (i % 4)
                elif gesture == "no":
                    base_x += 0.15 * np.sin(i * 0.5)
                elif gesture == "yes":
                    base_y += 0.15 * np.cos(i * 0.5)
                elif gesture == "help":
                    base_x += 0.2 * (i > 10)
                
                landmarks.extend([base_x, base_y, base_z])
            
            sequence.append(landmarks)
        
        # Save the sequence
        file_path = os.path.join(folder, f"{sample}.npy")
        np.save(file_path, np.array(sequence))
        print(f"Generated: {file_path}")

print("Training data generated successfully!")
