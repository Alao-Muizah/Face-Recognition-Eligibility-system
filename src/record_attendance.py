import sqlite3
from pathlib import Path
from datetime import datetime

from src.paths import DATABASE_PATH

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()


def mark_sign_in_attendance(session_id, student_id):

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT OR IGNORE INTO Attendance              
        (session_id, student_id, sign_in_time)                
        VALUES (?, ?, ?)                              
    """, (session_id, student_id, current_time))                

    connection.commit()

    if cursor.rowcount == 1:
        print(f"Sign-in recorded for {student_id}")
        return True

    print(f"Sign-in already recorded for {student_id}")
    return False


def mark_sign_out_attendance(session_id, student_id):

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        UPDATE Attendance
        SET sign_out_time = ?
        WHERE session_id = ?
        AND student_id = ?
        AND sign_out_time IS NULL
    """, (current_time, session_id, student_id))

    connection.commit()

    if cursor.rowcount == 1:
        print(f"Sign-out recorded for {student_id}")
        return True

    print(f"No outstanding sign-in record found for {student_id}")
    return False

