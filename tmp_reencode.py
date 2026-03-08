import os
import json
import uuid
import face_recognition
import sqlite3
import numpy as np

# Paths
DB_PATH = "attendance.db"
PHOTOS_DIR = "data/photos"
ENCODINGS_JSON = "data/encodings/encodings.json"

def regenerate():
    # 1. Connect to DB to see existing students
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, roll_number, image_path FROM students WHERE image_path IS NOT NULL")
    students = cursor.fetchall()

    encodings_data = {}
    
    print(f"Found {len(students)} students with photos. Re-encoding...")

    for sid, roll, path in students:
        if not path or not os.path.exists(path):
            print(f"Skipping {roll} (photo missing at {path})")
            continue
        
        try:
            image = face_recognition.load_image_file(path)
            encs = face_recognition.face_encodings(image)
            
            if encs:
                encoding_list = encs[0].tolist()
                encodings_data[roll] = {"encoding": encoding_list}
                
                # Update DB encoding as well
                cursor.execute("UPDATE students SET face_encoding = ? WHERE id = ?", (json.dumps(encoding_list), sid))
                print(f"✅ Success for {roll}")
            else:
                print(f"❌ No face detected in photo for {roll}")
        except Exception as e:
            print(f"⚠️ Error re-encoding {roll}: {e}")

    # 2. Save JSON file for Desktop Client
    os.makedirs(os.path.dirname(ENCODINGS_JSON), exist_ok=True)
    with open(ENCODINGS_JSON, "w") as f:
        json.dump(encodings_data, f)
    
    conn.commit()
    conn.close()
    print("\nRegeneration Complete! Encodings saved.")

if __name__ == "__main__":
    regenerate()
