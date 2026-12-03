import sqlite3
from pathlib import Path

APP_DATA_DIR = Path.home() / "AppData" / "Local" / "ExamAttendance"
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = APP_DATA_DIR / "exam_database.db"

DATASET_DIR = APP_DATA_DIR / "dataset"
MODEL_DIR = APP_DATA_DIR / "models"

MODEL_DIR = APP_DATA_DIR / "models"
MODEL_PATH = MODEL_DIR / "trainer.yml"

DATASET_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

if not DATABASE_PATH.exists():
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()
    
    # Enable foreign key relationships 
    connection.execute("PRAGMA foreign_keys = ON")
    
    # Eligibled students 
    cursor.execute("""
                CREATE TABLE IF NOT EXISTS Students(
                    student_id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL, 
                    matric_number TEXT UNIQUE NOT NULL, 
                    gender TEXT NOT NULL,
                    department TEXT NOT NULL,
                    level TEXT NOT NULL,
                    face_image_path TEXT)""")

    # Course eligibilty table 
    cursor.execute("""
                CREATE TABLE IF NOT EXISTS Course_Eligibility(
                student_id TEXT NOT NULL,
                course_code TEXT NOT NULL, 
                PRIMARY KEY (student_id, course_code),
                FOREIGN KEY (student_id) REFERENCES Students(student_id))""")

    # Exam sessions 

    cursor.execute("""
                CREATE TABLE IF NOT EXISTS Exam_Sessions (
                    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    course_code TEXT NOT NULL,
                    exam_date DATE NOT NULL,
                    start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    end_time DATETIME)""")

    # Attendance 
    cursor.execute("""
                CREATE TABLE IF NOT EXISTS Attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                student_id TEXT NOT NULL, 
                sign_in_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                sign_out_time DATETIME,
                
                UNIQUE(session_id, student_id),
                
                FOREIGN KEY (session_id)
                REFERENCES Exam_Sessions(session_id),
                
                FOREIGN KEY (student_id)
                REFERENCES Students(student_id))""")
    connection.commit()
    connection.close()


print("Database and tables created succesfully")

print("Working database:", DATABASE_PATH)
print("Database exists:", DATABASE_PATH.exists())
