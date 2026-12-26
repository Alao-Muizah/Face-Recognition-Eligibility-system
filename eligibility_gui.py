import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from src.paths import DATABASE_PATH


class EligibilityGUI:

    def __init__(self, parent=None):

        self.root = tk.Toplevel(parent) if parent else tk.Tk()
        self.root.title("Course Eligibility Management")
        
        self.root.geometry("950x650")
        self.root.configure(bg="#0B211B")
        self.root.resizable(True, True)

        self.create_scrollable_page()

        self.setup_styles()
        self.create_interface()
        self.load_students()
        self.load_eligibility()
        
    def create_scrollable_page(self):

        self.page_container = tk.Frame(
            self.root,
            bg="#0B211B"
        )
        self.page_container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            self.page_container,
            bg="#0B211B",
            highlightthickness=0
        )

        self.page_scrollbar = ttk.Scrollbar(
            self.page_container,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(
            yscrollcommand=self.page_scrollbar.set
        )

        self.page_scrollbar.pack(
            side="right",
            fill="y"
        )

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.scrollable_frame = tk.Frame(
            self.canvas,
            bg="#0B211B"
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )

        self.scrollable_frame.bind(
            "<Configure>",
            lambda event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfig(
                self.canvas_window,
                width=event.width
            )
        )

        self.canvas.bind_all(
            "<MouseWheel>",
            self.scroll_page
        )


    def scroll_page(self, event):

        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )
    
    def setup_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#15372C",
            foreground="white",
            fieldbackground="#15372C",
            rowheight=30,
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

    def create_interface(self):

        # Header
        tk.Label(
            self.scrollable_frame,
            text="COURSE ELIGIBILITY MANAGEMENT",
            font=("Arial", 21, "bold"),
            bg="#0B211B",
            fg="white"
        ).pack(pady=(25, 5))

        tk.Label(
            self.scrollable_frame,
            text="Assign and manage students' examination eligibility",
            font=("Arial", 10),
            bg="#0B211B",
            fg="#75D6A0"
        ).pack(pady=(0, 20))

        # Form panel
        form = tk.Frame(
            self.scrollable_frame,
            bg="#15372C",
            padx=25,
            pady=20
        )
        form.pack(fill="x", padx=35, pady=10)

        tk.Label(
            form,
            text="Select Student",
            font=("Arial", 11, "bold"),
            bg="#15372C",
            fg="white"
        ).grid(row=0, column=0, sticky="w", pady=8)

        self.student_var = tk.StringVar()

        self.student_combo = ttk.Combobox(
            form,
            textvariable=self.student_var,
            width=45,
            state="readonly",
            font=("Arial", 10)
        )
        self.student_combo.grid(
            row=0, column=1, padx=15, pady=8
        )

        tk.Label(
            form,
            text="Course Code",
            font=("Arial", 11, "bold"),
            bg="#15372C",
            fg="white"
        ).grid(row=1, column=0, sticky="w", pady=8)

        self.course_entry = tk.Entry(
            form,
            font=("Arial", 11),
            width=48
        )
        self.course_entry.grid(
            row=1, column=1, padx=15, pady=8
        )

        tk.Button(
            form,
            text="Assign Eligibility",
            font=("Arial", 10, "bold"),
            bg="#347653",
            fg="white",
            activebackground="#245640",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.assign_eligibility
        ).grid(row=2, column=1, sticky="e", pady=15)

        # Eligibility records
        tk.Label(
            self.scrollable_frame,
            text="ELIGIBILITY RECORDS",
            font=("Arial", 14, "bold"),
            bg="#0B211B",
            fg="white"
        ).pack(pady=(20, 10))

        table_frame = tk.Frame(self.scrollable_frame, bg="#15372C")
        table_frame.pack(fill="both", expand=True, padx=35, pady=5)

        columns = ("student_id", "full_name", "course_code")

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        self.tree.heading("student_id", text="Student ID")
        self.tree.heading("full_name", text="Student Name")
        self.tree.heading("course_code", text="Course Code")

        self.tree.column("student_id", width=180)
        self.tree.column("full_name", width=350)
        self.tree.column("course_code", width=180)

        table_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=table_scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(10, 0),
            pady=10
        )

        table_scrollbar.pack(
            side="right",
            fill="y",
            padx=(0, 10),
            pady=10
        )
        # Bottom buttons
        buttons = tk.Frame(self.scrollable_frame, bg="#0B211B")
        buttons.pack(pady=15)

        tk.Button(
            buttons,
            text="Delete Selected",
            font=("Arial", 10, "bold"),
            bg="#8B3030",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.delete_eligibility
        ).pack(side="left", padx=10)

        tk.Button(
            buttons,
            text="Refresh",
            font=("Arial", 10, "bold"),
            bg="#245640",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.refresh
        ).pack(side="left", padx=10)
        
        tk.Button(
                    self.scrollable_frame,
                    text="Close",
                    font=("Arial", 10, "bold"),
                    bg="#713C37",
                    fg="white",
                    relief="flat",
                    cursor="hand2",
                    width=15,
                    command=self.root.destroy
                ).pack(pady=18)

    def load_students(self):

        try:
            connection = sqlite3.connect(DATABASE_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT student_id, full_name
                FROM Students
                ORDER BY full_name
            """)

            students = cursor.fetchall()
            connection.close()

            self.student_map = {}

            options = []

            for student_id, full_name in students:

                display = f"{student_id} - {full_name}"

                options.append(display)
                self.student_map[display] = student_id

            self.student_combo["values"] = options

        except sqlite3.Error as e:
            messagebox.showerror(
                "Database Error",
                str(e)
            )

    def assign_eligibility(self):

        selected_student = self.student_var.get()
        course_code = self.course_entry.get().strip().upper()

        if not selected_student or not course_code:
            messagebox.showwarning(
                "Missing Information",
                "Please select a student and enter a course code."
            )
            return

        student_id = self.student_map[selected_student]

        try:
            connection = sqlite3.connect(DATABASE_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO Course_Eligibility
                (student_id, course_code)
                VALUES (?, ?)
            """, (student_id, course_code))

            connection.commit()
            connection.close()

            messagebox.showinfo(
                "Success",
                "Student eligibility assigned successfully."
            )

            self.course_entry.delete(0, tk.END)
            self.load_eligibility()

        except sqlite3.IntegrityError:
            messagebox.showwarning(
                "Duplicate Record",
                "This student has already been assigned to this course."
            )

        except sqlite3.Error as e:
            messagebox.showerror(
                "Database Error",
                str(e)
            )

    def load_eligibility(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            connection = sqlite3.connect(DATABASE_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    CE.student_id,
                    S.full_name,
                    CE.course_code
                FROM Course_Eligibility CE
                JOIN Students S
                    ON CE.student_id = S.student_id
                ORDER BY S.full_name, CE.course_code
            """)

            records = cursor.fetchall()
            connection.close()

            for record in records:
                self.tree.insert("", tk.END, values=record)

        except sqlite3.Error as e:
            messagebox.showerror(
                "Database Error",
                str(e)
            )

    def delete_eligibility(self):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select an eligibility record."
            )
            return

        values = self.tree.item(selected[0], "values")
        student_id = values[0]
        course_code = values[2]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Remove {course_code} eligibility for {student_id}?"
        )

        if not confirm:
            return

        try:
            connection = sqlite3.connect(DATABASE_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM Course_Eligibility
                WHERE student_id = ?
                AND course_code = ?
            """, (student_id, course_code))

            connection.commit()
            connection.close()

            self.load_eligibility()

            messagebox.showinfo(
                "Success",
                "Eligibility record deleted successfully."
            )

        except sqlite3.Error as e:
            messagebox.showerror(
                "Database Error",
                str(e)
            )

    def refresh(self):

        self.load_students()
        self.load_eligibility()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = EligibilityGUI()
    app.run()
