# 📊 Attendance Manager

A full-stack **Attendance Management System** designed to simplify student attendance tracking, teacher operations, administrative management, and attendance reporting.

The application provides a centralized platform for managing attendance records through a web-based interface, with a **FastAPI backend**, **SQLite database**, and frontend applications for interacting with the system.

---

## 🚀 Project Overview

Traditional attendance management can involve manual registers, spreadsheets, and repetitive calculations.

**Attendance Manager** aims to digitize this process by providing a centralized system where administrators and teachers can manage students, attendance records, and reports efficiently.

The system is designed around role-based functionality and REST APIs, allowing the frontend to communicate with the backend for authentication, attendance operations, teacher operations, and administrative functions.

---

## 🎯 Objectives

The main objectives of this project are:

* Digitize the student attendance process.
* Reduce manual attendance-record management.
* Provide a centralized attendance database.
* Allow teachers to manage attendance efficiently.
* Provide administrative controls.
* Maintain attendance records securely.
* Generate attendance-related reports.
* Automate scheduled report processing.
* Provide a modern web interface for attendance management.

---

## ✨ Key Features

### 🔐 Authentication

The application provides authentication functionality through a dedicated authentication API.

Features include:

* User login
* Authentication handling
* Protected API operations
* Role-based access structure

Authentication APIs are organized under:

```text
/api/auth
```

---

### 👨‍💼 Admin Management

Administrators can perform administrative operations through a dedicated API module.

The admin APIs are organized under:

```text
/api/admin
```

This provides a separate layer for administrative functionality.

---

### 👨‍🏫 Teacher Management

Teacher-related functionality is handled through a dedicated API module.

The teacher APIs are organized under:

```text
/api/teacher
```

This allows teacher-specific operations to remain separated from authentication and general attendance operations.

---

### 📝 Attendance Management

The core functionality of the application is attendance management.

Attendance APIs are organized under:

```text
/api/attendance
```

The system is designed to support operations for maintaining and retrieving attendance records through the backend API.

---

### 📧 Automated Reports

The backend starts a report scheduler during application startup.

The scheduler is implemented separately under:

```text
backend/utils/report_scheduler.py
```

The project also contains email-related utilities:

```text
backend/utils/email_utils.py
```

This provides the foundation for automated attendance-report generation and email delivery.

---

### 💾 Database Management

The backend contains a dedicated database module:

```text
backend/database.py
```

The repository also includes:

```text
attendance.db
```

which is used as the local SQLite database for the project.

---

## 🏗️ System Architecture

The project follows a client-server architecture.

```text
                         ┌─────────────────────┐
                         │       User          │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │      Frontend       │
                         │  Web Application    │
                         └──────────┬──────────┘
                                    │
                              HTTP / REST
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │      FastAPI        │
                         │      Backend        │
                         └──────────┬──────────┘
                                    │
             ┌──────────────────────┼──────────────────────┐
             │                      │                      │
             ▼                      ▼                      ▼
      ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
      │    Auth     │       │    Admin    │       │   Teacher   │
      │    API      │       │    API      │       │    API      │
      └─────────────┘       └─────────────┘       └─────────────┘
                                    │
                                    ▼
                            ┌─────────────┐
                            │ Attendance  │
                            │    API      │
                            └──────┬──────┘
                                   │
                                   ▼
                            ┌─────────────┐
                            │   SQLite    │
                            │  Database   │
                            └─────────────┘
```

---

## 🔄 Application Flow

A typical request follows this flow:

```text
User
  ↓
Frontend
  ↓
HTTP Request
  ↓
FastAPI
  ↓
API Router
  ↓
Business / Database Logic
  ↓
SQLite Database
  ↓
API Response
  ↓
Frontend
```

For example, an attendance operation follows:

```text
Teacher
   ↓
Attendance UI
   ↓
/api/attendance
   ↓
FastAPI Attendance Router
   ↓
Database Operations
   ↓
Attendance Record
   ↓
Response
   ↓
Frontend
```

---

## 🛠️ Technology Stack

### Backend

| Technology       | Purpose                        |
| ---------------- | ------------------------------ |
| Python           | Backend programming language   |
| FastAPI          | REST API framework             |
| SQLite           | Local relational database      |
| Uvicorn          | ASGI server                    |
| CORS Middleware  | Frontend-backend communication |
| Python Utilities | Reporting and email automation |

The main FastAPI application is defined in `backend/main.py`. It creates the FastAPI application, configures CORS, initializes the database, starts the report scheduler, registers the API routers, and serves the frontend.

### Frontend

The repository contains multiple frontend implementations, including:

```text
attendance-frontend/
frontend/
client/
```

The `attendance-frontend` directory is a React/Vite application with `src`, `public`, `package.json`, `vite.config.js`, and ESLint configuration.

The `frontend` directory contains a lightweight web interface consisting of:

```text
app.js
index.html
style.css
teacher.html
```

The `client` directory contains Python-based camera/client utilities, including:

```text
face_recognition_client.py
launch_camera.py
verify_camera.py
```

### Database

```text
SQLite
```

Database file:

```text
attendance.db
```

---

## 📁 Project Structure

```text
attendance-manager/
│
├── backend/
│   │
│   ├── api/
│   │   ├── admin.py
│   │   ├── attendance.py
│   │   ├── auth.py
│   │   └── teacher.py
│   │
│   ├── utils/
│   │   ├── email_utils.py
│   │   └── report_scheduler.py
│   │
│   ├── database.py
│   └── main.py
│
├── attendance-frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   └── index.html
│
├── frontend/
│   ├── app.js
│   ├── index.html
│   ├── style.css
│   └── teacher.html
│
├── client/
│   ├── face_recognition_client.py
│   ├── launch_camera.py
│   └── verify_camera.py
│
├── data/
│
├── attendance.db
│
├── debug_imports.py
├── tmp_reencode.py
├── tmp_update_config.py
└── server.log
```

The repository currently contains these main directories and supporting files.

---

## 🔌 API Structure

The FastAPI application registers four main API modules:

```text
/api/auth
/api/admin
/api/teacher
/api/attendance
```

These are registered in the main application as separate routers with corresponding tags.

### Authentication

```text
/api/auth
```

Handles authentication-related operations.

### Administration

```text
/api/admin
```

Handles administrator-specific operations.

### Teacher

```text
/api/teacher
```

Handles teacher-related operations.

### Attendance

```text
/api/attendance
```

Handles attendance-related operations.

---

## ⚙️ Backend Setup

### 1. Clone the Repository

```bash
git clone https://github.com/saran-200612/attendance-manager.git
```

Navigate into the project:

```bash
cd attendance-manager
```

---

### 2. Create a Python Virtual Environment

Windows:

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

---

### 3. Install Backend Dependencies

Install the required Python packages used by the project.

For example:

```bash
pip install fastapi uvicorn
```

If the project has a dependency file, install from it:

```bash
pip install -r requirements.txt
```

---

### 4. Start the FastAPI Server

From the project root:

```bash
uvicorn backend.main:app --reload
```

The API will normally be available at:

```text
http://127.0.0.1:8000
```

FastAPI automatically provides interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

---

## 🖥️ Frontend Setup

The `attendance-frontend` application is structured as a React/Vite project.

Navigate to the frontend:

```bash
cd attendance-frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Vite will display the local development URL in the terminal.

---

## 🗃️ Database

The project uses SQLite for local data storage.

Database file:

```text
attendance.db
```

The database initialization is triggered when the FastAPI application starts. The startup process calls:

```text
init_db()
```

before starting the report scheduler.

This allows the application to prepare its database automatically during startup.

---

## 📧 Report Automation

One of the useful components of the project is the report automation layer.

```text
backend/utils/
│
├── email_utils.py
└── report_scheduler.py
```

The FastAPI startup process initializes the report scheduler:

```text
Application Startup
        ↓
Database Initialization
        ↓
Report Scheduler
        ↓
Scheduled Report Processing
```

This architecture can be extended to automatically generate and distribute attendance reports.

---

## 📷 Camera / Face Recognition Client

The repository also contains client-side Python utilities related to camera and face-recognition operations:

```text
client/
│
├── face_recognition_client.py
├── launch_camera.py
└── verify_camera.py
```

These components provide a foundation for integrating camera-based identity verification or automated attendance workflows.

---

## 🔐 CORS Configuration

The FastAPI backend currently uses CORS middleware to allow frontend communication.

The current configuration allows all origins:

```python
allow_origins=["*"]
```

This is convenient during development, but for production deployment it should be restricted to the actual frontend domain.

For example:

```python
allow_origins=[
    "https://your-frontend-domain.com"
]
```

---

## 📊 Main Modules

### 1. Authentication Module

Responsible for:

* Login
* Authentication
* User verification
* Protected operations

### 2. Admin Module

Responsible for administrative operations and system management.

### 3. Teacher Module

Responsible for teacher-specific operations.

### 4. Attendance Module

Responsible for:

* Attendance recording
* Attendance retrieval
* Attendance management
* Attendance-related operations

### 5. Reporting Module

Responsible for:

* Scheduled report processing
* Email utilities
* Automated attendance reporting

### 6. Camera Client

Provides utilities for camera-based verification and potential automated attendance workflows.

---

## 🧠 Design Approach

The project separates the backend into logical modules:

```text
API Layer
   ↓
Authentication / Admin / Teacher / Attendance
   ↓
Database Layer
   ↓
SQLite
```

Utility operations are separated into:

```text
utils/
```

This makes the project easier to maintain and provides a clear separation between:

* API endpoints
* Database operations
* Reporting
* Email functionality
* Client-side camera functionality

---

## 🔮 Future Enhancements

The project can be extended with:

* JWT authentication
* Role-based access control
* Student management dashboard
* Teacher dashboard
* Attendance percentage calculation
* Shortage/eligibility detection
* Monthly attendance reports
* PDF report generation
* Excel export
* Email notifications
* Face-recognition-based attendance
* QR-code attendance
* Cloud database integration
* PostgreSQL/MySQL support
* Docker deployment
* CI/CD pipeline
* API documentation with OpenAPI
* Automated testing
* Production-level CORS configuration
* Centralized logging and monitoring

---

## 📚 Learning Outcomes

This project provided practical experience with:

* Python
* FastAPI
* REST API development
* SQLite
* Database integration
* React
* Vite
* Frontend-backend communication
* CORS
* API routing
* Authentication architecture
* Automated report scheduling
* Email integration
* Camera-based client utilities
* Full-stack application development

---

## 👨‍💻 Developer

**Saran N**

B.Tech – Artificial Intelligence and Data Science

GitHub:

https://github.com/saran-200612

---

## 🔗 Repository

Source Code:

https://github.com/saran-200612/attendance-manager

---

## 📌 Project Status

**Active Development / Portfolio Project**

The project contains multiple frontend and client components and can be further consolidated and enhanced for production deployment.

---

## 📄 License

This project was developed for educational, academic, and portfolio purposes.
