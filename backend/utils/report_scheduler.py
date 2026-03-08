from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from ..database import SessionLocal, Teacher, Attendance, Config, Student
from .email_utils import send_attendance_email, generate_report_body
import time
import threading

def check_and_send_reports():
    """
    Background task to check if the attendance window has closed 
     and send reports to teachers.
    """
    sent_today = set() # To avoid duplicate emails in the same day

    while True:
        db = SessionLocal()
        try:
            now = datetime.now()
            today_str = now.strftime("%Y-%m-%d")
            current_time = now.time()

            # Get end time from config
            end_cfg = db.query(Config).filter(Config.key == "end_time").first()
            if end_cfg:
                end_t = datetime.strptime(end_cfg.value, "%H:%M").time()
                
                # If current time is past end time AND we haven't sent for today
                if current_time > end_t and today_str not in sent_today:
                    print(f"Attendance window closed at {end_cfg.value}. Sending daily reports...")
                    
                    teachers = db.query(Teacher).all()
                    for teacher in teachers:
                        if teacher.is_admin: continue # Admin gets total view via dashboard
                        
                        # Get attendance count for this teacher's class
                        count = db.query(Attendance).filter(
                            Attendance.date == today_str,
                            Attendance.class_name == teacher.class_assigned
                        ).count()
                        
                        body = generate_report_body(teacher.name, teacher.class_assigned, today_str, count)
                        subject = f"Daily Attendance Report - {teacher.class_assigned} ({today_str})"
                        
                        send_attendance_email(teacher.email, subject, body)
                    
                    sent_today.add(today_str)
                    print("Reports sent successfully.")
            
        except Exception as e:
            print(f"Error in report scheduler: {e}")
        finally:
            db.close()
        
        # Sleep for 10 minutes before checking again
        time.sleep(600)

def start_report_scheduler():
    thread = threading.Thread(target=check_and_send_reports, daemon=True)
    thread.start()
    return thread
