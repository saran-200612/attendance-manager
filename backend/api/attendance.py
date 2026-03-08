from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime, time
from ..database import get_db, Student, Attendance, Config, Teacher
from .auth import get_current_user

router = APIRouter()

class AttendanceMark(BaseModel):
    roll_number: str

@router.post("/mark")
async def mark_attendance(data: AttendanceMark, db: Session = Depends(get_db)):
    # 1. Get current time
    now = datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time_str = now.strftime("%H:%M:%S")
    current_time_obj = now.time()

    # 2. Check system window
    start_cfg = db.query(Config).filter(Config.key == "start_time").first()
    end_cfg = db.query(Config).filter(Config.key == "end_time").first()
    
    if start_cfg and end_cfg:
        start_t = datetime.strptime(start_cfg.value, "%H:%M").time()
        end_t = datetime.strptime(end_cfg.value, "%H:%M").time()
        
        if not (start_t <= current_time_obj <= end_t):
            raise HTTPException(status_code=403, detail="System is closed for attendance")
    
    # 3. Find student
    student = db.query(Student).filter(Student.roll_number == data.roll_number).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # 4. Check for duplicate entry for today
    existing = db.query(Attendance).filter(
        Attendance.student_id == student.id,
        Attendance.date == current_date
    ).first()
    
    if existing:
        return {"message": "Attendance already marked", "status": "exists", "student_name": student.name}
    
    # 5. Mark attendance
    new_attendance = Attendance(
        student_id=student.id,
        date=current_date,
        time=current_time_str,
        status="Present",
        class_name=student.class_name
    )
    db.add(new_attendance)
    db.commit()
    
    return {"message": "Attendance marked successfully", "status": "success", "student_name": student.name}

@router.get("/report/daily")
async def get_daily_report(current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    # This can be used to trigger the email logic or just view the report
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    
    if current_user.is_admin:
        records = db.query(Attendance).filter(Attendance.date == today).all()
    else:
        records = db.query(Attendance).filter(
            Attendance.date == today, 
            Attendance.class_name == current_user.class_assigned
        ).all()
        
    return {"date": today, "count": len(records)}
