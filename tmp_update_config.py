from backend.database import SessionLocal, Config

def open_window():
    db = SessionLocal()
    try:
        # Set start time to 06:00 and end time to 23:00 to ensure it's open now (06:03)
        start = db.query(Config).filter(Config.key == "start_time").first()
        end = db.query(Config).filter(Config.key == "end_time").first()
        
        if start: start.value = "06:00"
        if end: end.value = "23:00"
        
        db.commit()
        print("Attendance window updated successfully: 06:00 - 23:00")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    open_window()
