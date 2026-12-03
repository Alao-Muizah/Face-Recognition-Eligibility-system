import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from src.paths import DATABASE_PATH

class AttendanceGUI:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Examination Attendance Records")
        self.root.geometry("1150x700")
        self.root.configure(bg="#0B211B")
        self.root.resizable(False, False)

        self.setup_styles()
        self.create_interface()
        self.load_courses()
        self.load_attendance()

    def setup_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#15372C",
            foreground="white",
            fieldbackground="#15372C",
            rowheight=32,
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#245640",
            foreground="white",  
            font=("Arial", 10, "bold")
        )
        
        style.map(
            "Treeview.Heading",
            background=[
                ("active", "#245640"),
                ("!active", "#245640")
            ],
            foreground=[
                ("active", "white"),
                ("!active", "white")
            ]
        )

        style.map(
            "Treeview",
            background=[("selected", "#347653")],
            foreground=[("selected", "white")]
        )

        style.configure(
            "TCombobox",
            fieldbackground="white",
            background="#245640",
            foreground="black"
        )

    def create_interface(self):

        # Header
        tk.Label(
            self.root,
            text="EXAMINATION ATTENDANCE RECORDS",
            font=("Arial", 22, "bold"),
            bg="#0B211B",
            fg="white"
        ).pack(pady=(30, 5))

        tk.Label(
            self.root,
            text="View and monitor student examination attendance",
            font=("Arial", 11),
            bg="#0B211B",
            fg="#75D6A0"
        ).pack(pady=(0, 25))

        # Filter panel
        filter_frame = tk.Frame(
            self.root,
            bg="#15372C",
            padx=25,
            pady=18
        )
        filter_frame.pack(fill="x", padx=35, pady=10)

        tk.Label(
            filter_frame,
            text="Filter by Course:",
            font=("Arial", 11, "bold"),
            bg="#15372C",
            fg="white"
        ).pack(side="left", padx=10)

        self.course_var = tk.StringVar(value="All Courses")

        self.course_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.course_var,
            state="readonly",
            width=25,
            font=("Arial", 10)
        )
        self.course_combo.pack(side="left", padx=10)

        self.course_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.load_attendance()
        )

        tk.Button(
            filter_frame,
            text="Refresh Records",
            font=("Arial", 10, "bold"),
            bg="#347653",
            fg="white",
            activebackground="#245640",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.refresh
            
        ).pack(side="left", padx=15)

        # Record count
        self.count_label = tk.Label(
            self.root,
            text="Total Attendance Records: 0",
            font=("Arial", 11, "bold"),
            bg="#0B211B",
            fg="#75D6A0" 
        )
        self.count_label.pack(anchor="w", padx=40, pady=12)

        # Attendance table
        table_frame = tk.Frame(
            self.root,
            bg="#15372C"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=5
        )

        columns = (
            "attendance_id",
            "session_id",
            "student_id",
            "full_name",
            "course_code",
            "exam_date",
            "sign_in",
            "sign_out"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "attendance_id": "Attendance ID",
            "session_id": "Session ID",
            "student_id": "Student ID",
            "full_name": "Student Name",
            "course_code": "Course Code",
            "exam_date": "Exam Date",
            "sign_in": "Sign-in Time",
            "sign_out": "Sign-out Time"
        }

        widths = {
            "attendance_id": 90,
            "session_id": 80,
            "student_id": 105,
            "full_name": 175,
            "course_code": 100,
            "exam_date": 105,
            "sign_in": 145,
            "sign_out": 145
        }

        for column in columns:
            self.tree.heading(
                column,
                text=headings[column]
            )

            self.tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(10, 0),
            pady=10
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=10,
            padx=(0, 10)
        )

        # Bottom button
        tk.Button(
            self.root,
            text="Close",
            font=("Arial", 10, "bold"),
            bg="#245640",
            fg="white",
            relief="flat",
            cursor="hand2",
            width=15,
            command=self.root.destroy
        ).pack(pady=18)

    def load_courses(self):

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:

                cursor = connection.cursor()

                cursor.execute("""
                    SELECT DISTINCT course_code
                    FROM Exam_Sessions
                    ORDER BY course_code
                """)

                courses = [
                    row[0] for row in cursor.fetchall()
                ]

            self.course_combo["values"] = [
                "All Courses"
            ] + courses

        except sqlite3.Error as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    def load_attendance(self):

        # Clear existing records
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected_course = self.course_var.get()

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:

                cursor = connection.cursor()

                query = """
                    SELECT
                        A.attendance_id,
                        A.session_id,
                        A.student_id,
                        S.full_name,
                        E.course_code,
                        E.exam_date,
                        A.sign_in_time,
                        A.sign_out_time

                    FROM Attendance A

                    JOIN Students S
                        ON A.student_id = S.student_id

                    JOIN Exam_Sessions E
                        ON A.session_id = E.session_id
                """

                if selected_course != "All Courses":

                    query += """
                        WHERE E.course_code = ?
                    """

                    cursor.execute(
                        query + """
                        ORDER BY E.exam_date DESC,
                                 A.sign_in_time DESC
                        """,
                        (selected_course,)
                    )

                else:

                    cursor.execute(
                        query + """
                        ORDER BY E.exam_date DESC,
                                 A.sign_in_time DESC
                        """
                    )

                records = cursor.fetchall()

            for record in records:
                self.tree.insert(
                    "",
                    tk.END,
                    values=record
                )

            self.count_label.config(
                text=f"Total Attendance Records: {len(records)}"
            )

        except sqlite3.Error as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    def refresh(self):

        self.load_courses()
        self.load_attendance()

    def run(self):

        self.root.mainloop()

if __name__ == "__main__":

    app = AttendanceGUI()
    app.run() 
    
    
    
    