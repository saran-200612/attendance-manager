from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_URL = "sqlite:///./attendance.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class Teacher(Base):
    __tablename__ = "teachers"
    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String)
    email           = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    class_assigned  = Column(String)
    is_admin        = Column(Boolean, default=False)

class Student(Base):
    __tablename__ = "students"
    id            = Column(Integer, primary_key=True, index=True)
    name          = Column(String)
    roll_number   = Column(String, unique=True, index=True)
    class_name    = Column(String)
    year          = Column(String, nullable=True)   # e.g. "1st Year", "2nd Year"
    gender        = Column(String, nullable=True)   # "Male" | "Female" | "Other"
    face_encoding = Column(Text, nullable=True)
    image_path    = Column(String, nullable=True)

class Attendance(Base):
    __tablename__ = "attendance"
    id         = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    date       = Column(String)   # YYYY-MM-DD
    time       = Column(String)   # HH:MM:SS
    status     = Column(String)   # "Present"
    class_name = Column(String)

class Config(Base):
    __tablename__ = "config"
    id    = Column(Integer, primary_key=True, index=True)
    key   = Column(String, unique=True)
    value = Column(String)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def _safe_alter(conn, sql):
    try:
        conn.execute(__import__("sqlalchemy").text(sql))
        conn.commit()
    except Exception:
        pass  # column already exists

def init_db():
    Base.metadata.create_all(bind=engine)

    # Safe migrations for columns added over time
    with engine.connect() as conn:
        _safe_alter(conn, "ALTER TABLE students ADD COLUMN image_path TEXT")
        _safe_alter(conn, "ALTER TABLE students ADD COLUMN year TEXT")
        _safe_alter(conn, "ALTER TABLE students ADD COLUMN gender TEXT")

    # Seed default admin
    db = SessionLocal()
    admin = db.query(Teacher).filter(Teacher.email == "admin@college.com").first()
    if not admin:
        from passlib.context import CryptContext
        pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
        db.add(Teacher(
            name="Centralized Head",
            email="admin@college.com",
            hashed_password=pwd.hash("admin123"),
            class_assigned="All",
            is_admin=True
        ))
        db.add(Config(key="start_time", value="09:00"))
        db.add(Config(key="end_time",   value="10:00"))
        db.commit()
    db.close()
