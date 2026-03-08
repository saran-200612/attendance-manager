"""
AG Attendance Recognition System
---------------------------------
Run this script ONLY when you want to START the live face-recognition attendance session.
It is completely independent of the browser-based student enrollment.

Usage:  py client/launch_camera.py  (from project root)
Press Q in the camera window to quit.
"""
import cv2
import os
import json
import time
import sys
import requests
import numpy as np

# ── Try importing face_recognition (heavy dep) ──
try:
    import face_recognition
    HAS_FR = True
except ImportError:
    HAS_FR = False
    print("[!] 'face_recognition' library not found.")
    print("    Install it with:  pip install face_recognition")
    print("    Falling back to basic face detection (no recognition).")
    print()

# ── Configuration ──
API_BASE   = "http://localhost:8000/api"
ENC_PATH   = os.path.join(os.path.dirname(__file__), "..", "data", "encodings", "encodings.json")
DEBOUNCE_S = 60   # seconds between re-marking the same student

# ── Colours ──
COL_UNKNOWN = (60,  60, 220)   # Red-ish (BGR)
COL_KNOWN   = (60, 220,  60)   # Green  (BGR)
COL_GLOW    = (0,  230, 230)   # Cyan   (BGR)
COL_OVERLAY = (10,  10,  30)   # Near-black


def load_known_faces():
    if not os.path.exists(ENC_PATH):
        print(f"[!] Encodings file not found: {ENC_PATH}")
        print("    Enroll students via the Teacher Portal first.")
        return [], []
    try:
        with open(ENC_PATH, "r") as f:
            data = json.load(f)
        rolls = list(data.keys())
        encs  = [np.array(d["encoding"]) for d in data.values()]
        return rolls, encs
    except Exception as e:
        print(f"[!] Failed to parse encodings: {e}")
        return [], []


def mark_attendance(roll_number: str) -> dict:
    try:
        r = requests.post(f"{API_BASE}/attendance/mark",
                          json={"roll_number": roll_number}, timeout=5)
        return r.json()
    except Exception as e:
        return {"message": f"Network error: {e}", "status": "error"}


def draw_corner_box(frame, x1, y1, x2, y2, colour, thickness=2, corner_len=18):
    """Draw a stylised corner-bracket box around a face."""
    cv2.line(frame, (x1, y1), (x1 + corner_len, y1), colour, thickness + 1)
    cv2.line(frame, (x1, y1), (x1, y1 + corner_len), colour, thickness + 1)
    cv2.line(frame, (x2, y1), (x2 - corner_len, y1), colour, thickness + 1)
    cv2.line(frame, (x2, y1), (x2, y1 + corner_len), colour, thickness + 1)
    cv2.line(frame, (x1, y2), (x1 + corner_len, y2), colour, thickness + 1)
    cv2.line(frame, (x1, y2), (x1, y2 - corner_len), colour, thickness + 1)
    cv2.line(frame, (x2, y2), (x2 - corner_len, y2), colour, thickness + 1)
    cv2.line(frame, (x2, y2), (x2, y2 - corner_len), colour, thickness + 1)
    # thin full rect
    cv2.rectangle(frame, (x1, y1), (x2, y2), colour, 1)


def draw_label(frame, text, x, y, colour):
    """Render a pill-shaped label above the face box."""
    font      = cv2.FONT_HERSHEY_SIMPLEX
    scale     = 0.52
    thick     = 1
    pad       = 6
    (tw, th), baseline = cv2.getTextSize(text, font, scale, thick)
    # Background pill
    cv2.rectangle(frame,
                  (x - pad, y - th - pad * 2),
                  (x + tw + pad, y + baseline),
                  colour, cv2.FILLED)
    # Text
    cv2.putText(frame, text, (x, y - pad), font, scale, (255, 255, 255), thick, cv2.LINE_AA)


def overlay_hud(frame, enrolled_count: int, recognised_today: set):
    """Top-left heads-up display."""
    h, w = frame.shape[:2]
    # translucent dark strip
    strip = frame[0:52, 0:w].copy()
    cv2.rectangle(frame, (0, 0), (w, 52), (0, 0, 0), cv2.FILLED)
    cv2.addWeighted(strip, 0.3, frame[0:52, 0:w], 0.7, 0, frame[0:52, 0:w])

    ts   = time.strftime("%H:%M:%S")
    date = time.strftime("%Y-%m-%d")
    cv2.putText(frame, f"AG Attendance  |  {date}  {ts}",
                (12, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (180, 200, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, f"Enrolled: {enrolled_count}   Marked today: {len(recognised_today)}   [Q] Quit",
                (12, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (120, 140, 180), 1, cv2.LINE_AA)


def main():
    print("╔══════════════════════════════════════════╗")
    print("║   AG Attendance — Recognition Session    ║")
    print("╚══════════════════════════════════════════╝")
    print()

    # Safety confirmation — prevents accidental launch during enrollment
    skip_prompt = "--yes" in sys.argv
    if not skip_prompt:
        try:
            ans = input("Start attendance session now? Backend must be running. [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            ans = "n"
        if ans != "y":
            print("Cancelled.")
            sys.exit(0)
    else:
        print("[>] Skipping confirmation prompt (--yes).")

    known_rolls, known_encs = load_known_faces()
    print(f"[✓] Loaded {len(known_rolls)} enrolled students.")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[!] Cannot open webcam. Check that no other app is using it.")
        sys.exit(1)

    # Use Haar cascade as fallback detector
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    haar = cv2.CascadeClassifier(cascade_path)

    print("[✓] Camera started. Press Q in the window to quit.\n")

    last_mark_time   : dict = {}
    recognised_today : set  = set()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[!] Frame read failed. Reconnecting...")
            time.sleep(0.5)
            continue

        frame = cv2.flip(frame, 1)

        # ── Face detection & recognition ──
        if HAS_FR and known_encs:
            small  = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_sm = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            locs   = face_recognition.face_locations(rgb_sm)
            encs   = face_recognition.face_encodings(rgb_sm, locs)

            for (top, right, bottom, left), face_enc in zip(locs, encs):
                t, r, b, l = top * 4, right * 4, bottom * 4, left * 4
                label  = "Unknown"
                colour = COL_UNKNOWN

                matches = face_recognition.compare_faces(known_encs, face_enc, tolerance=0.5)
                if True in matches:
                    idx         = matches.index(True)
                    roll        = known_rolls[idx]
                    label       = f"ID: {roll}"
                    colour      = COL_KNOWN

                    now = time.time()
                    if roll not in last_mark_time or (now - last_mark_time[roll] > DEBOUNCE_S):
                        result = mark_attendance(roll)
                        status = result.get("status", "")
                        msg    = result.get("message", "")
                        print(f"  [{time.strftime('%H:%M:%S')}] {roll}: {msg}")
                        if status == "success":
                            recognised_today.add(roll)
                        last_mark_time[roll] = now

                draw_corner_box(frame, l, t, r, b, colour)
                draw_label(frame, label, l, t, colour)

        else:
            # Basic Haar detect only (no recognition)
            gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = haar.detectMultiScale(gray, 1.1, 4, minSize=(60, 60))
            for (x, y, w, h) in faces:
                draw_corner_box(frame, x, y, x + w, y + h, COL_GLOW)
                draw_label(frame, "Face Detected", x, y, COL_GLOW)

        overlay_hud(frame, len(known_rolls), recognised_today)
        cv2.imshow("AG Attendance — Recognition Session", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"\n[✓] Session ended. Marked today: {recognised_today}")


if __name__ == "__main__":
    main()
