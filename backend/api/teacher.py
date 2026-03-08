from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from ..database import get_db, Student, Attendance, Teacher
from .auth import get_current_user
import json, os, shutil, uuid

router = APIRouter()

PHOTOS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "photos")
os.makedirs(PHOTOS_DIR, exist_ok=True)


class StudentCreate(BaseModel):
    name: str
    roll_number: str
    year: Optional[str] = None
    gender: Optional[str] = None
    face_encoding: Optional[str] = None


class StudentResponse(BaseModel):
    id: int
    name: str
    roll_number: str
    class_name: str
    year: Optional[str] = None
    gender: Optional[str] = None
    has_face: bool = False

    class Config:
        from_attributes = True


@router.get("/profile")
async def get_teacher_profile(current_user: Teacher = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "class_assigned": current_user.class_assigned,
        "is_admin": current_user.is_admin,
    }


@router.get("/students")
async def get_my_students(current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.is_admin:
        students = db.query(Student).all()
    else:
        students = db.query(Student).filter(Student.class_name == current_user.class_assigned).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "roll_number": s.roll_number,
            "class_name": s.class_name,
            "year": s.year,
            "gender": s.gender,
            "has_face": bool(s.image_path and os.path.exists(s.image_path)),
        }
        for s in students
    ]


@router.get("/students/{student_id}/photo")
async def get_student_photo(student_id: int, current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if not student.image_path or not os.path.exists(student.image_path):
        raise HTTPException(status_code=404, detail="Photo not found")
    return FileResponse(student.image_path, media_type="image/jpeg")


@router.post("/students/upload")
async def upload_student(
    name: str        = Form(...),
    roll_number: str = Form(...),
    year: str        = Form(""),
    gender: str      = Form(""),
    image: UploadFile = File(...),
    current_user: Teacher = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    class_name = current_user.class_assigned if not current_user.is_admin else "Admin"

    if db.query(Student).filter(Student.roll_number == roll_number).first():
        raise HTTPException(status_code=400, detail="Roll number already exists")

    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image")

    ext      = os.path.splitext(image.filename or "face.jpg")[1] or ".jpg"
    filename = f"{roll_number}_{uuid.uuid4().hex[:8]}{ext}"
    photo_path = os.path.join(PHOTOS_DIR, filename)

    with open(photo_path, "wb") as f:
        shutil.copyfileobj(image.file, f)

    face_encoding_str = None
    try:
        import face_recognition, numpy as np
        img = face_recognition.load_image_file(photo_path)
        encodings = face_recognition.face_encodings(img)
        if encodings:
            face_encoding_str = json.dumps(encodings[0].tolist())
            _update_encodings_file(roll_number, encodings[0].tolist())
    except Exception:
        pass

    new_student = Student(
        name=name,
        roll_number=roll_number,
        class_name=class_name,
        year=year or None,
        gender=gender or None,
        face_encoding=face_encoding_str,
        image_path=photo_path,
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "id": new_student.id,
        "name": new_student.name,
        "roll_number": new_student.roll_number,
        "class_name": new_student.class_name,
        "year": new_student.year,
        "gender": new_student.gender,
        "has_face": True,
        "face_encoded": face_encoding_str is not None,
    }


@router.post("/students", response_model=StudentResponse)
async def create_student(student: StudentCreate, current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    class_name = current_user.class_assigned if not current_user.is_admin else "Admin"
    if db.query(Student).filter(Student.roll_number == student.roll_number).first():
        raise HTTPException(status_code=400, detail="Roll number already exists")
    new_student = Student(
        name=student.name,
        roll_number=student.roll_number,
        class_name=class_name,
        year=student.year,
        gender=student.gender,
        face_encoding=student.face_encoding,
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


@router.get("/attendance", response_model=List[dict])
async def get_class_attendance(current_user: Teacher = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.is_admin:
        records = db.query(Attendance).all()
    else:
        records = db.query(Attendance).filter(Attendance.class_name == current_user.class_assigned).all()

    results = []
    for r in records:
        student = db.query(Student).filter(Student.id == r.student_id).first()
        results.append({
            "id": r.id,
            "student_name": student.name if student else "Unknown",
            "roll_number":  student.roll_number if student else "N/A",
            "year":   student.year   if student else None,
            "gender": student.gender if student else None,
            "date":   r.date,
            "time":   r.time,
            "status": r.status,
            "class_name": r.class_name,
        })
    return results


def _update_encodings_file(roll_number: str, encoding: list):
    enc_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "encodings", "encodings.json")
    os.makedirs(os.path.dirname(enc_path), exist_ok=True)
    data = {}
    if os.path.exists(enc_path):
        with open(enc_path, "r") as f:
            try:
                data = json.load(f)
            except Exception:
                data = {}
    data[roll_number] = {"encoding": encoding}
    with open(enc_path, "w") as f:
        json.dump(data, f)
