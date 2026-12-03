import sqlite3
from src.paths import DATABASE_PATH

def insert_student(
    student_id,
    full_name,
    matric_number,
    gender,
    department,
    level
):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO Students (
                student_id,
                full_name,
                matric_number,
                gender,
                department,
                level,
                face_image_path
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                student_id,
                full_name,
                matric_number,
                gender,
                department,
                level,
                None
            )
        )

        conn.commit()
        return True, "Student added to database!"

    except sqlite3.IntegrityError as e:
        return False, f"Student record already exists or violates a database constraint: {e}"

    except Exception as e:
        return False, f"Database error: {e}"

    finally:
        conn.close()
        
        
        
        