import cv2
import os
import requests
import numpy as np
import json
import time

# Attempt to import face_recognition with a helpful error
try:
    import face_recognition
    has_fr = True
except ImportError:
    has_fr = False

# Configuration
API_BASE_URL = "http://localhost:8000/api"
ENCODING_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "encodings", "encodings.json")

def load_known_faces():
    if os.path.exists(ENCODING_PATH):
        try:
            with open(ENCODING_PATH, 'r') as f:
                data = json.load(f)
                names = list(data.keys())
                encs = [np.array(d['encoding']) for d in data.values()]
                return names, encs
        except: return [], []
    return [], []

def main():
    print("--- BRIDGING CAMERA VERIFICATION ---")
    
    if not has_fr:
        print("Error: 'face_recognition' library is not fully initialized.")
        print("Falling back to standard Face Detection (No recognition).")
    
    known_names, known_encs = load_known_faces()
    print(f"Loaded {len(known_names)} recognized students.")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # Load OpenCV's built-in face detector (Haar Cascade)
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)

    print("Camera active. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret: break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)

        for (x, y, w, h) in faces:
            color = (255, 0, 0) # Default Blue
            label = "Face Detected"

            # If we have the advanced library, try to recognize
            if has_fr and len(known_encs) > 0:
                try:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    # Only encode the detected face region for speed
                    face_roi = rgb_frame[y:y+h, x:x+w]
                    # We need a slightly larger box for better encoding
                    encodings = face_recognition.face_encodings(rgb_frame, [(y, x+w, y+h, x)])
                    
                    if encodings:
                        matches = face_recognition.compare_faces(known_encs, encodings[0], tolerance=0.5)
                        if True in matches:
                            first_match_index = matches.index(True)
                            label = f"MATCH: {known_names[first_match_index]}"
                            color = (0, 255, 0) # Green for match
                        else:
                            label = "UNKNOWN"
                            color = (0, 0, 255) # Red for unknown
                except:
                    pass

            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        cv2.imshow('AG Attendance - Camera Verification', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
