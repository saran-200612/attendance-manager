import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

# SMTP Configuration (Uses environment variables for security)
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_EMAIL") # Set this in your environment
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD") # Set this in your environment (App Password)

def send_attendance_email(to_email: str, subject: str, body: str):
    """
    Sends an email with the attendance report.
    Note: Requires a valid SMTP server and credentials.
    """
    if not SMTP_USERNAME or not SMTP_PASSWORD or "your-email" in SMTP_USERNAME:
        print(f"Skipping email to {to_email}: SMTP credentials not configured.")
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_USERNAME
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        text = msg.as_string()
        server.sendmail(SMTP_USERNAME, to_email, text)
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

def generate_report_body(teacher_name: str, class_name: str, date: str, count: int):
    return f"""
    Hello {teacher_name},

    This is the daily attendance report for Class: {class_name} on {date}.

    Total Students Present: {count}

    Regards,
    Attendance Manager System
    """
