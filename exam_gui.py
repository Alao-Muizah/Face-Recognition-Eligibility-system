import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date
import cv2 as cv
from PIL import Image, ImageTk

from src.compare import (
    compare_face,
    eligible_sound,
    not_eligible_sound,
    face_detector
)

from src.check_eligibility import (
    get_eligible_students,
    is_eligible
)

from src.record_attendance import (
    mark_sign_in_attendance,
    mark_sign_out_attendance
)

from src.arduino_control import (
    green_light,
    red_light,
    light_off,
)

from src.paths import DATABASE_PATH


# DATABASE CONNECTION FUNCTIONS

def create_exam_session(course_code, exam_date):

    with sqlite3.connect(DATABASE_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO Exam_Sessions (course_code, exam_date)
            VALUES (?, ?)
        """, (course_code, exam_date))

        return cursor.lastrowid


def end_exam_session(session_id):

    with sqlite3.connect(DATABASE_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE Exam_Sessions
            SET end_time = CURRENT_TIMESTAMP
            WHERE session_id = ?
            AND end_time IS NULL
        """, (session_id,))


def start_exam(course_code):

    course_code = course_code.strip().upper()

    eligible_students = get_eligible_students(course_code)

    if not eligible_students:
        return None, "No eligible students found for this course."

    exam_date = date.today().strftime("%Y-%m-%d")

    session_id = create_exam_session(course_code, exam_date)

    return session_id, "Examination session started successfully."


# CHECK FACE CAPTURE STATUS

def has_face_images(student_id):

    with sqlite3.connect(DATABASE_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT face_image_path
            FROM Students
            WHERE student_id = ?
        """, (student_id,))

        result = cursor.fetchone()

    if not result or not result[0]:
        return False

    from pathlib import Path

    folder = Path(result[0])

    if not folder.exists():
        return False

    images = list(folder.glob("face_*.jpg"))

    return len(images) >= 25


# PROCESS STUDENT

def process_student(session_id, course_code, action, frame):

    student_id, confidence = compare_face(frame)

    if student_id is None:
        return {
            "status": "no_face",
            "message": "No face detected."
        }

    if student_id == "Unknown":
        red_light()
        not_eligible_sound()
        light_off()

        return {
            "status": "unknown",
            "message": "Face could not be recognized."
        }

    # Prevent students without completed face capture
    if not has_face_images(student_id):

        red_light()
        not_eligible_sound()
        light_off()

        return {
            "status": "not_captured",
            "student_id": student_id,
            "message": "Student has not completed face registration."
        }

    if not is_eligible(student_id, course_code):

        red_light()
        not_eligible_sound()
        light_off()

        return {
            "status": "not_eligible",
            "student_id": student_id,
            "message": "Student is not eligible for this course."
        }

    if action == "Sign In":

        recorded = mark_sign_in_attendance(
            session_id,
            student_id
        )

    elif action == "Sign Out":

        recorded = mark_sign_out_attendance(
            session_id,
            student_id
        )

    else:
        return {
            "status": "Failed",
            "message": "Invalid attendance action."
        }

    if recorded:

        green_light()
        eligible_sound()
        light_off()

        return {
            "status": "Success",
            "student_id": student_id,
            "session_id": session_id,
            "message": "Attendance recorded successfully."
        }

    red_light()
    light_off()

    return {
        "status": "Failed",
        "student_id": student_id,
        "message": "Attendance could not be recorded."
    }


# EXAMINATION GUI

class ExamAttendanceGUI:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Examination Attendance System")
        self.root.geometry("1100x920")
        self.root.configure(bg="#0B211B")
        
        self.session_id = None
        self.course_code = None

        self.current_frame = None
        self.camera_running = False
        self.closing = False

        self.setup_styles()
        self.create_interface()

        # OPEN CAMERA
        self.camera = cv.VideoCapture(0, cv.CAP_DSHOW)

        if self.camera.isOpened():

            print("Camera opened successfully.")

            self.camera.set(cv.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv.CAP_PROP_FRAME_HEIGHT, 480)

            self.camera_running = True
            self.update_camera()

        else:

            self.camera_label.config(
                text="Unable to access camera."
            )

            messagebox.showerror(
                "Camera Error",
                "Unable to open webcam."
            )

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_camera
        )

    # TABLE STYLING

    def setup_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#F0F5F1",
            foreground="#263B32",
            rowheight=32,
            fieldbackground="#F0F5F1",
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#174A37",
            foreground="white",
            font=("Arial", 10, "bold")
        )

        style.map(
            "Treeview",
            background=[("selected", "#A8CDB6")],
            foreground=[("selected", "#102D24")]
        )

    # MAIN INTERFACE

    def create_interface(self):

        header = tk.Frame(
            self.root,
            bg="#0B211B"
        )
        header.pack(fill="x", padx=25, pady=20)

        tk.Label(
            header,
            text="EXAMINATION ATTENDANCE SYSTEM",
            font=("Arial", 20, "bold"),
            bg="#0B211B",
            fg="white"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="FACE RECOGNITION AND LIVE ATTENDANCE MONITOR",
            font=("Arial", 9),
            bg="#0B211B",
            fg="#A9C8B7"
        ).pack(anchor="w", pady=5)

        # COURSE DETAILS

        course_frame = tk.Frame(
            self.root,
            bg="#15372C",
            padx=20,
            pady=15
        )
        course_frame.pack(fill="x", padx=25, pady=5)

        tk.Label(
            course_frame,
            text="COURSE CODE",
            bg="#15372C",
            fg="white",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        self.course_entry = tk.Entry(
            course_frame,
            font=("Arial", 11),
            width=18
        )
        self.course_entry.pack(side="left", padx=15)

        self.start_button = tk.Button(
            course_frame,
            text="START EXAMINATION",
            bg="#226343",
            fg="white",
            relief="flat",
            padx=15,
            pady=8,
            command=self.start_examination
        )
        self.start_button.pack(side="left")

        # TWO SIDE PANELS

        content = tk.Frame(
            self.root,
            bg="#0B211B"
        )
        content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        self.create_scanning_panel(content)
        self.create_attendance_panel(content)

        # STATUS BAR

        self.status_label = tk.Label(
            self.root,
            text="Examination not started.",
            bg="#204B39",
            fg="white",
            font=("Arial", 10),
            anchor="w",
            padx=15,
            pady=12
        )
        self.status_label.pack(fill="x", side="bottom")

        tk.Button(
            self.root,
            text="Close",
            font=("Arial", 10, "bold"),
            bg="#713C37",
            fg="white",
            relief="flat",
            cursor="hand2",
            width=20,
            command=self.close_camera
        ).pack(pady=18)

    # LEFT PANEL

    def create_scanning_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg="#15372C",
            padx=18,
            pady=18
        )
        panel.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        tk.Label(
            panel,
            text="FACE SCANNING",
            font=("Arial", 14, "bold"),
            bg="#15372C",
            fg="white"
        ).pack(anchor="w", pady=(0, 15))

        self.camera_area = tk.Frame(
            panel,
            bg="#0B211B",
            height=230
        )
        self.camera_area.pack(fill="x")
        self.camera_area.pack_propagate(False)

        self.camera_label = tk.Label(
            self.camera_area,
            bg="#0B211B",
            text="Starting camera...",
            fg="white"
        )
        self.camera_label.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            panel,
            text="RECOGNITION RESULT",
            font=("Arial", 11, "bold"),
            bg="#15372C",
            fg="white"
        ).pack(anchor="w", pady=(20, 10))

        self.result_label = tk.Label(
            panel,
            text="Waiting to examine face...",
            font=("Arial", 11),
            bg="#204B39",
            fg="white",
            justify="left",
            anchor="w",
            padx=12,
            pady=15
        )
        self.result_label.pack(fill="x")

        # ACTION BUTTONS

        buttons = tk.Frame(
            panel,
            bg="#15372C"
        )
        buttons.pack(fill="x", pady=20)

        self.signin_button = tk.Button(
            buttons,
            text="SIGN IN",
            bg="#226343",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            pady=12,
            state="disabled",
            command=lambda: self.scan_student("Sign In")
        )
        self.signin_button.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 5)
        )

        self.signout_button = tk.Button(
            buttons,
            text="SIGN OUT",
            bg="#294A3B",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            pady=12,
            state="disabled",
            command=lambda: self.scan_student("Sign Out")
        )
        self.signout_button.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(5, 0)
        )

    # RIGHT PANEL

    def create_attendance_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg="#15372C",
            padx=18,
            pady=18
        )
        panel.pack(
            side="right",
            fill="both",
            expand=True,
            padx=(10, 0)
        )

        tk.Label(
            panel,
            text="LIVE ATTENDANCE",
            font=("Arial", 14, "bold"),
            bg="#15372C",
            fg="white"
        ).pack(anchor="w", pady=(0, 10))

        self.count_label = tk.Label(
            panel,
            text="Total records: 0",
            bg="#204B39",
            fg="#D5EBDD",
            font=("Arial", 10, "bold"),
            anchor="w",
            padx=10,
            pady=10
        )
        self.count_label.pack(fill="x", pady=(0, 15))

        columns = (
            "student_id",
            "sign_in",
            "sign_out"
        )

        self.attendance_table = ttk.Treeview(
            panel,
            columns=columns,
            show="headings"
        )

        self.attendance_table.heading(
            "student_id",
            text="STUDENT ID"
        )

        self.attendance_table.heading(
            "sign_in",
            text="SIGN-IN TIME"
        )

        self.attendance_table.heading(
            "sign_out",
            text="SIGN-OUT TIME"
        )

        self.attendance_table.column(
            "student_id",
            width=130
        )

        self.attendance_table.column(
            "sign_in",
            width=115
        )

        self.attendance_table.column(
            "sign_out",
            width=115
        )

        scrollbar = ttk.Scrollbar(
            panel,
            orient="vertical",
            command=self.attendance_table.yview
        )

        self.attendance_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.attendance_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.end_button = tk.Button(
            panel,
            text="END EXAMINATION",
            bg="#713C37",
            fg="white",
            relief="flat",
            pady=10,
            state="disabled",
            command=self.finish_examination
        )
        self.end_button.pack(
            fill="x",
            pady=(15, 0)
        )

    # LIVE CAMERA

    def update_camera(self):

        if not self.camera_running or self.closing:
            return

        if self.camera.isOpened():

            successful, frame = self.camera.read()

            if successful:

                self.current_frame = frame.copy()

                gray = cv.cvtColor(
                    frame,
                    cv.COLOR_BGR2GRAY
                )

                detected_faces = face_detector.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(100, 100)
                )

                for (x, y, w, h) in detected_faces:

                    cv.rectangle(
                        frame,
                        (x, y),
                        (x + w, y + h),
                        (0, 255, 0),
                        2
                    )

                frame = cv.cvtColor(
                    frame,
                    cv.COLOR_BGR2RGB
                )

                image = Image.fromarray(frame)

                width = max(
                    1,
                    self.camera_area.winfo_width()
                )

                height = max(
                    1,
                    self.camera_area.winfo_height()
                )

                image.thumbnail((width, height))

                photo = ImageTk.PhotoImage(
                    image=image
                )

                self.camera_label.config(
                    image=photo,
                    text=""
                )

                self.camera_label.image = photo

        self.root.after(
            30,
            self.update_camera
        )

    # CLOSE CAMERA

    def close_camera(self):

        if self.closing:
            return

        self.closing = True
        self.camera_running = False

        if self.camera.isOpened():
            self.camera.release()

        self.root.destroy()

    # START EXAMINATION

    def start_examination(self):

        course = self.course_entry.get().strip().upper()

        if not course:

            messagebox.showwarning(
                "Missing Course Code",
                "Please enter a course code."
            )
            return

        session_id, message = start_exam(course)

        if session_id is None:

            messagebox.showerror(
                "Unable to Start",
                message
            )
            return

        self.session_id = session_id
        self.course_code = course

        self.course_entry.config(
            state="disabled"
        )

        self.start_button.config(
            state="disabled"
        )

        self.signin_button.config(
            state="normal"
        )

        self.signout_button.config(
            state="normal"
        )

        self.end_button.config(
            state="normal"
        )

        self.status_label.config(
            text=f"Examination active: {course}"
        )

        self.refresh_attendance()

    # SCAN STUDENT

    def scan_student(self, action):

        if self.session_id is None:
            return

        if self.current_frame is None:
            messagebox.showwarning(
                "Camera",
                "No camera frame is currently available."
            )
            return

        self.signin_button.config(state="disabled")
        self.signout_button.config(state="disabled")

        self.status_label.config(
            text=f"Scanning student for {action}..."
        )

        self.root.update_idletasks()

        try:

            frame = self.current_frame.copy()

            result = process_student(
                self.session_id,
                self.course_code,
                action,
                frame
            )

            self.result_label.config(
                text=result["message"]
            )

            self.status_label.config(
                text=result["message"]
            )

            if result["status"] == "Success":
                self.refresh_attendance()

        except Exception as error:

            messagebox.showerror(
                "Scanning Error",
                str(error)
            )

        finally:

            if self.session_id is not None:

                self.signin_button.config(
                    state="normal"
                )

                self.signout_button.config(
                    state="normal"
                )

    # RETRIEVE ATTENDANCE

    def refresh_attendance(self):

        if self.session_id is None:
            return

        with sqlite3.connect(DATABASE_PATH) as connection:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    student_id,
                    sign_in_time,
                    sign_out_time
                FROM Attendance
                WHERE session_id = ?
                ORDER BY sign_in_time DESC
            """, (self.session_id,))

            records = cursor.fetchall()

        for item in self.attendance_table.get_children():
            self.attendance_table.delete(item)

        for record in records:

            self.attendance_table.insert(
                "",
                "end",
                values=(
                    record[0],
                    record[1] or "—",
                    record[2] or "Pending"
                )
            )

        self.count_label.config(
            text=f"Total records: {len(records)}"
        )

        self.root.after(
            1500,
            self.refresh_attendance
        )

    # END EXAMINATION

    def finish_examination(self):

        if self.session_id is None:
            return

        if not messagebox.askyesno(
            "End Examination",
            "Are you sure you want to end this examination?"
        ):
            return

        end_exam_session(self.session_id)

        self.session_id = None
        self.course_code = None

        self.course_entry.config(
            state="normal"
        )

        self.start_button.config(
            state="normal"
        )

        self.signin_button.config(
            state="disabled"
        )

        self.signout_button.config(
            state="disabled"
        )

        self.end_button.config(
            state="disabled"
        )

        self.status_label.config(
            text="Examination ended."
        )

        self.result_label.config(
            text="Examination session completed."
        )

    # RUN APPLICATION

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":

    app = ExamAttendanceGUI()
    app.run()


