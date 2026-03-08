from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import List
from ..database import get_db, Teacher, Config, Attendance
from .auth import get_current_user
from passlib.context import CryptContext
import subprocess
import os
import sys
import psutil

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Global camera process management
camera_process = None

class TeacherCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    class_assigned: str

class TeacherResponse(BaseModel):
    id: int
    name: str
    email: str
    class_assigned: str
    is_admin: bool

    class Config:
        from_attributes = True

class ConfigUpdate(BaseModel):
    start_time: str # HH:MM
    end_time: str   # HH:MM

@router.get("/teachers", response_model=List[TeacherResponse])
async def get_teachers(current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    return db.query(Teacher).all()

@router.post("/teachers", response_model=TeacherResponse)
async def create_teacher(teacher: TeacherCreate, current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    existing_user = db.query(Teacher).filter(Teacher.email == teacher.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_teacher = Teacher(
        name=teacher.name,
        email=teacher.email,
        hashed_password=pwd_context.hash(teacher.password),
        class_assigned=teacher.class_assigned,
        is_admin=False
    )
    db.add(new_teacher)
    db.commit()
    db.refresh(new_teacher)
    return new_teacher

@router.get("/config")
async def get_system_config(current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    start = db.query(Config).filter(Config.key == "start_time").first()
    end = db.query(Config).filter(Config.key == "end_time").first()
    return {"start_time": start.value if start else "09:00", "end_time": end.value if end else "10:00"}

@router.post("/config")
async def update_system_config(config: ConfigUpdate, current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    start = db.query(Config).filter(Config.key == "start_time").first()
    if not start:
        start = Config(key="start_time", value=config.start_time)
        db.add(start)
    else:
        start.value = config.start_time
        
    end = db.query(Config).filter(Config.key == "end_time").first()
    if not end:
        end = Config(key="end_time", value=config.end_time)
        db.add(end)
    else:
        end.value = config.end_time
    
    db.commit()
    return {"message": "Config updated successfully"}

@router.get("/attendance/total")
async def get_total_attendance(current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return db.query(Attendance).all()

@router.post("/camera/start")
async def start_camera(current_user: Teacher = Depends(get_current_user)):
    global camera_process
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Robust check: search for any existing process running our script
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmd = proc.info.get('cmdline')
            if cmd and any('launch_camera.py' in s for s in cmd):
                return {"message": "Camera system is already running (external process found)", "status": "running"}
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if camera_process and camera_process.poll() is None:
        return {"message": "Camera is already running", "status": "running"}
    
    script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "client", "launch_camera.py"))
    
    if not os.path.exists(script_path):
        return {"message": f"Script not found at {script_path}", "status": "error"}

    try:
        # Start camera in new process with --yes flag
        # We use 'py' specifically for Windows stability if sys.executable is problematic
        executable = sys.executable if sys.executable else "py"
        camera_process = subprocess.Popen([executable, script_path, "--yes"], 
                                          creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0,
                                          cwd=os.path.dirname(os.path.dirname(os.path.dirname(script_path))))
        return {"message": "Camera system launched successfully", "status": "success"}
    except Exception as e:
        return {"message": f"Launch failed: {str(e)}", "status": "error"}

@router.post("/camera/stop")
async def stop_camera(current_user: Teacher = Depends(get_current_user)):
    global camera_process
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Kill any process running launch_camera.py
    killed = False
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmd = proc.info.get('cmdline')
            if cmd and any('launch_camera.py' in s for s in cmd):
                proc.kill()
                killed = True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if camera_process:
        try:
            if os.name == 'nt':
                subprocess.call(['taskkill', '/F', '/T', '/PID', str(camera_process.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                camera_process.terminate()
        except:
            pass
        camera_process = None
        killed = True

    if killed:
        return {"message": "Camera system stopped", "status": "success"}
    else:
        return {"message": "Camera is not running", "status": "stopped"}

@router.get("/camera/status")
async def get_camera_status(current_user: Teacher = Depends(get_current_user)):
    global camera_process
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    is_running = False
    if camera_process and camera_process.poll() is None:
        is_running = True
    else:
        # Fallback to system check
        for proc in psutil.process_iter(['pid', 'cmdline']):
            try:
                cmd = proc.info.get('cmdline')
                if cmd and any('launch_camera.py' in s for s in cmd):
                    is_running = True
                    break
            except:
                continue
                
    return {"running": is_running}
