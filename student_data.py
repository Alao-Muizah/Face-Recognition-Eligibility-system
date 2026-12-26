
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from src.paths import DATABASE_PATH


class StudentDataGUI:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Registered Students")
        self.root.geometry("1100x650")
        self.root.configure(bg="#0B211B")
        self.root.resizable(True, True)

        self.setup_styles()
        self.create_interface()
        self.load_students()

    # ----------------------------------
    # TABLE STYLING
    # ----------------------------------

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
            "Treeview",
            background=[("selected", "#347653")],
            foreground=[("selected", "white")]
        )

        style.map(
            "Treeview.Heading",
            background=[
                ("active", "#347653"),
                ("pressed", "#245640")
            ],
            foreground=[
                ("active", "white"),
                ("pressed", "white")
            ]
        )

    # ----------------------------------
    # MAIN INTERFACE
    # ----------------------------------

    def create_interface(self):

        # Header
        header = tk.Frame(self.root, bg="#0B211B")
        header.pack(fill="x", padx=25, pady=20)

        tk.Label(
            header,
            text="REGISTERED STUDENTS",
            font=("Arial", 21, "bold"),
            bg="#0B211B",
            fg="white"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="View and manage registered student information",
            font=("Arial", 10),
            bg="#0B211B",
            fg="#75D6A0"
        ).pack(anchor="w", pady=5)

        # Search section
        search_frame = tk.Frame(self.root, bg="#0B211B")
        search_frame.pack(fill="x", padx=25, pady=10)

        tk.Label(
            search_frame,
            text="Search:",
            font=("Arial", 10, "bold"),
            bg="#0B211B",
            fg="white"
        ).pack(side="left", padx=(0, 10))

        self.search_var = tk.StringVar()

        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Arial", 11),
            width=35,
            bg="#15372C",
            fg="white",
            insertbackground="white",
            relief="flat"
        )
        self.search_entry.pack(side="left", ipady=7)

        tk.Button(
            search_frame,
            text="Search",
            font=("Arial", 10, "bold"),
            bg="#245640",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.search_students
        ).pack(side="left", padx=8, ipadx=12, ipady=5)

        tk.Button(
            search_frame,
            text="Refresh",
            font=("Arial", 10, "bold"),
            bg="#347653",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.load_students
        ).pack(side="left", padx=5, ipadx=12, ipady=5)

        # Table container
        table_frame = tk.Frame(
            self.root,
            bg="#15372C"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        # Table columns
        columns = (
            "student_id",
            "full_name",
            "matric_number",
            "gender",
            "department",
            "level",
            "registered_courses"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        # Column headings
        headings = {
            "student_id": "Student ID",
            "full_name": "Full Name",
            "matric_number": "Matric Number",
            "gender": "Gender",
            "department": "Department",
            "level": "Level",
            "registered_courses": "Registered Courses"
        }

        # Column widths
        widths = {
            "student_id": 110,
            "full_name": 160,
            "matric_number": 140,
            "gender": 90,
            "department": 220,
            "level": 100,
            "registered_courses": 220
        }

        for column in columns:

            self.tree.heading(
                column,
                text=headings[column]
            )

            self.tree.column(
                column,
                width=widths[column],
                minwidth=80,
                anchor="center"
            )

        # Vertical scrollbar
        scrollbar_y = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        # Horizontal scrollbar
        scrollbar_x = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        self.tree.pack(
            fill="both",
            expand=True
        )

        # Bottom section
        bottom = tk.Frame(self.root, bg="#0B211B")
        bottom.pack(fill="x", padx=25, pady=(0, 15))

        self.count_label = tk.Label(
            bottom,
            text="Total Students: 0",
            font=("Arial", 10, "bold"),
            bg="#0B211B",
            fg="#75D6A0"
        )
        self.count_label.pack(side="left")

        tk.Button(
            bottom,
            text="Close",
            font=("Arial", 10, "bold"),
            bg="#713C37",
            fg="white",
            relief="flat",
            cursor="hand2",
            width=15,
            command=self.root.destroy
        ).pack(side="right", ipady=5)

    # ----------------------------------
    # FETCH STUDENTS FROM DATABASE
    # ----------------------------------

    def get_students(self):

        try:

            with sqlite3.connect(DATABASE_PATH) as connection:

                cursor = connection.cursor()

                cursor.execute("""
                    SELECT
                        s.student_id,
                        s.full_name,
                        s.matric_number,
                        s.gender,
                        s.department,
                        s.level,
                        GROUP_CONCAT(DISTINCT ce.course_code)
                    FROM Students AS s

                    LEFT JOIN Course_Eligibility AS ce
                    ON s.student_id = ce.student_id

                    GROUP BY
                        s.student_id,
                        s.full_name,
                        s.matric_number,
                        s.gender,
                        s.department,
                        s.level

                    ORDER BY s.full_name ASC
                """)

                return cursor.fetchall()

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.root
            )

            return []

    # ----------------------------------
    # LOAD STUDENT RECORDS
    # ----------------------------------

    def load_students(self):

        self.search_var.set("")

        for item in self.tree.get_children():
            self.tree.delete(item)

        students = self.get_students()

        for student in students:

            courses = (
                student[6].replace(",", ", ")
                if student[6]
                else "None"
            )

            values = (
                student[0],
                student[1],
                student[2],
                student[3],
                student[4],
                student[5],
                courses
            )

            self.tree.insert(
                "",
                tk.END,
                values=values
            )

        self.count_label.config(
            text=f"Total Students: {len(students)}"
        )

    # ----------------------------------
    # SEARCH STUDENTS
    # ----------------------------------

    def search_students(self):

        query = self.search_var.get().strip().lower()

        for item in self.tree.get_children():
            self.tree.delete(item)

        students = self.get_students()

        displayed_count = 0

        for student in students:

            searchable = [
                str(student[0]),
                str(student[1]),
                str(student[2])
            ]

            if any(query in value.lower() for value in searchable):

                courses = (
                    student[6].replace(",", ", ")
                    if student[6]
                    else "None"
                )

                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        student[0],
                        student[1],
                        student[2],
                        student[3],
                        student[4],
                        student[5],
                        courses
                    )
                )

                displayed_count += 1

        self.count_label.config(
            text=f"Students Found: {displayed_count}"
        )

    # ----------------------------------
    # RUN APPLICATION
    # ----------------------------------

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":

    app = StudentDataGUI()
    app.run()
