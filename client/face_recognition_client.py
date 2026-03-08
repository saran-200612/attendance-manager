import cv2
import face_recognition
import os
import requests
import numpy as np
import json
import time

# Configuration
API_BASE_URL = os.getenv("API_URL", "http://localhost:8000/api")
ENCODING_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "encodings", "encodings.json")
DEBOUNCE_SECONDS = 30 # Avoid marking same student too frequently

def load_encodings():
    """Loads student face encodings from a JSON file."""
    if os.path.exists(ENCODING_PATH):
        with open(ENCODING_PATH, 'r') as f:
            return json.load(f)
    return {}

def mark_attendance(roll_number):
    """Sends a request to the backend to mark attendance."""
    try:
        response = requests.post(f"{API_BASE_URL}/attendance/mark", json={"roll_number": roll_number})
        return response.json()
    except Exception as e:
        return {"message": f"Connection error: {e}", "status": "error"}

def main():
    # Load known encodings
    known_data = load_encodings()
    known_encodings = []
    known_roll_numbers = []
    
    for roll, data in known_data.items():
        known_encodings.append(np.array(data['encoding']))
        known_roll_numbers.append(roll)

    # Initialize webcam
    video_capture = cv2.VideoCapture(0)
    
    print("Attendance System Started. Press 'q' to quit.")

    last_mark_time = {} # To avoid rapid repeat marking in the same session

    while True:
        ret, frame = video_capture.read()
        if not ret: break

        # Face Recognition processing
        try:
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

            for face_encoding, face_location in zip(face_encodings, face_locations):
                matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
                roll_number = "Unknown"
                color = (0, 0, 255) # Red for unknown

                if True in matches:
                    first_match_index = matches.index(True)
                    roll_number = known_roll_numbers[first_match_index]
                    color = (0, 255, 0) # Green for recognized
                    
                    if roll_number not in last_mark_time or (time.time() - last_mark_time[roll_number] > DEBOUNCE_SECONDS):
                        result = mark_attendance(roll_number)
                        print(f"[{time.strftime('%H:%M:%S')}] {roll_number}: {result.get('message')}")
                        last_mark_time[roll_number] = time.time()

                # Draw Visuals
                top, right, bottom, left = [v * 4 for v in face_location]
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                cv2.putText(frame, roll_number, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)
        except Exception as e:
            cv2.putText(frame, "Processing Error", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

        cv2.imshow('AG Attendance Recognition System', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
