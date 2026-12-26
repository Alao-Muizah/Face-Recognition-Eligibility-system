import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from src.paths import DATABASE_PATH

from tkinter import filedialog, messagebox
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

class AttendanceGUI:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Examination Attendance Records")
        
        self.root.geometry("1000x1650")
        self.root.configure(bg="#0B211B")
        self.root.resizable(True, True)

        self.create_scrollable_page()

        self.setup_styles()
        self.create_interface()
        self.load_courses()
        self.load_attendance()
        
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
            self.scrollable_frame,
            text="EXAMINATION ATTENDANCE RECORDS",
            font=("Arial", 22, "bold"),
            bg="#0B211B",
            fg="white"
        ).pack(pady=(30, 5))

        tk.Label(
            self.scrollable_frame,
            text="View and monitor student examination attendance",
            font=("Arial", 11),
            bg="#0B211B",
            fg="#75D6A0"
        ).pack(pady=(0, 25))

        # Filter panel
        filter_frame = tk.Frame(
            self.scrollable_frame,
            bg="#15372C",
            padx=25,
            pady=18
        )
        filter_frame.pack(fill="x", padx=20, pady=10)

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
        
        tk.Button(
            filter_frame,
            text="Download Attendance",
            font=("Arial", 10, "bold"),
            bg="#347653",
            fg="white",
            activebackground="#245640",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            width=23,
            command=self.download_attendance
        ).pack(side="left", padx=15)
        
        # Record count
        self.count_label = tk.Label(
            self.scrollable_frame,
            text="Total Attendance Records: 0",
            font=("Arial", 11, "bold"),
            bg="#0B211B",
            fg="#75D6A0" 
        )
        self.count_label.pack(anchor="w", padx=40, pady=12)

        # Attendance table
        table_frame = tk.Frame(
            self.scrollable_frame,
            bg="#15372C"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=5
        )

        columns = (
            "attendance_id",
            "session_id",
            "student_id",
            "full_name",
            "matric_number",
            "department",
            "level",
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
        
        self.horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview
        )
        
        self.horizontal_scrollbar.pack(
            side="bottom",
            fill="x"
        )
        
        self.tree.configure(
                xscrollcommand=self.horizontal_scrollbar.set
            )
        
        # Pack Treeview and scrollbar
        self.tree.pack(
            side="top",
            fill="both",
            expand=True
        )

        headings = {
            "attendance_id": "Attendance ID",
            "session_id": "Session ID",
            "student_id": "Student ID",
            "full_name": "Student Name",
            "matric_number": "Matric Number",
            "department": "Department",
            "level": "Level",
            "course_code": "Course Code",
            "exam_date": "Exam Date",
            "sign_in": "Sign-in Time",
            "sign_out": "Sign-out Time"
        }

        widths = {
            "attendance_id": 120,
            "session_id": 180,
            "student_id": 105,
            "full_name": 175,
            "matric_number": 150,
            "department": 220,
            "level": 100,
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
                anchor="center", stretch=False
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
                        S.matric_number,
                        S.department,
                        S.level,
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
            
    
    def download_attendance(self):

        # Check whether there are records to export
        records = self.tree.get_children()

        if not records:
            messagebox.showwarning(
                "No Records",
                "There are no attendance records to download."
            )
            return

        # Ask user where to save the Excel file
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
            title="Save Attendance Records",
            initialfile="Attendance_Records.xlsx"
        )

        if not file_path:
            return

        try:
            # Create Excel workbook
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "Attendance Records"

            # Get column headings from Treeview
            columns = self.tree["columns"]

            headers = [
                self.tree.heading(column)["text"]
                for column in columns
            ]

            sheet.append(headers)

            # Style headings
            for cell in sheet[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(
                    start_color="15372C",
                    end_color="15372C",
                    fill_type="solid"
                )
                cell.alignment = Alignment(horizontal="center")

            # Export currently displayed records
            for item in records:
                values = self.tree.item(item, "values")
                sheet.append(values)

            # Automatically adjust column widths
            for column_cells in sheet.columns:
                max_length = max(
                    len(str(cell.value or ""))
                    for cell in column_cells
                )

                column_letter = get_column_letter(
                    column_cells[0].column
                )

                sheet.column_dimensions[column_letter].width = (
                    max_length + 4
                )

            # Freeze header row
            sheet.freeze_panes = "A2"

            # Save workbook
            workbook.save(file_path)

            messagebox.showinfo(
                "Download Successful",
                f"Attendance records exported successfully!\n\n{file_path}"
            )

        except Exception as e:
            messagebox.showerror(
                "Export Error",
                f"Unable to export attendance records:\n{e}"
            )

    def refresh(self):

        self.load_courses()
        self.load_attendance()

    def run(self):

        self.root.mainloop()

if __name__ == "__main__":

    app = AttendanceGUI()
    app.run() 
    
    