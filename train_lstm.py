import numpy as np
import os
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Input
from tensorflow.keras.utils import to_categorical

labels = {
    "hello": 0,
    "thank_you": 1,
    "sorry": 2,
    "no": 3,
    "yes":4,
    "help": 5
}

X = []
y = []

# ----------------------------
# Load dataset
# ----------------------------
for gesture, label in labels.items():
    folder = f"dataset/{gesture}"

    if not os.path.exists(folder):
        print(f"⚠ Folder not found: {folder}")
        continue

    for file in os.listdir(folder):
        if file.endswith(".npy"):
            data = np.load(os.path.join(folder, file))
            X.append(data)
            y.append(label)

# ----------------------------
# Convert to numpy arrays
# ----------------------------
X = np.array(X)
y = np.array(y)

print("Before one-hot:", y.shape)

# VERY IMPORTANT
y = to_categorical(y, num_classes=6)#here

print("After one-hot:", y.shape)
print("Dataset shape:", X.shape)

# ----------------------------
# Model
# ----------------------------
model = Sequential([
    Input(shape=(30, 63)),
    LSTM(64, return_sequences=True),
    LSTM(64),
    Dense(32, activation='relu'),
    Dense(6, activation='softmax')#here
])

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# ----------------------------
# Train
# ----------------------------
model.fit(X, y, epochs=50, batch_size=8)

model.save("model.h5")

print("✅ Model trained successfully!")