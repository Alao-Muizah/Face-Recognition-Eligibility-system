import sqlite3
from pathlib import Path 

from src.paths import DATABASE_PATH

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()


def get_eligible_students(course_code):

    cursor.execute("""
        SELECT
            Students.student_id,
            Students.full_name,
            Students.matric_number,
            Students.department,
            Course_Eligibility.course_code

        FROM Students

        JOIN Course_Eligibility
        ON Students.student_id =
           Course_Eligibility.student_id

        WHERE Course_Eligibility.course_code = ?
    """, (course_code,))

    eligible_students = cursor.fetchall()

    return eligible_students


def is_eligible(student_id, course_code):

    cursor.execute("""
        SELECT student_id
        FROM Course_Eligibility
        WHERE student_id = ?
        AND course_code = ?
    """, (student_id, course_code))

    result = cursor.fetchone()

    return result is not None


