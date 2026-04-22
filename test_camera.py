import cv2

print("Testing camera access...")

# Try to open camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Camera cannot be opened!")
    print("Please check:")
    print("1. Camera is connected")
    print("2. Camera is not being used by another application")
    print("3. Camera permissions are granted")
    exit(1)

print("SUCCESS: Camera opened successfully!")

# Try to read a frame
ret, frame = cap.read()
if not ret:
    print("ERROR: Cannot read from camera!")
    cap.release()
    exit(1)

print("SUCCESS: Can read frames from camera")

# Create a simple window
cv2.namedWindow('Camera Test', cv2.WINDOW_NORMAL)
cv2.imshow('Camera Test', frame)

print("Camera test window opened. Press 'q' to quit.")

# Wait for key press
while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    cv2.imshow('Camera Test', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Camera test completed successfully!")
