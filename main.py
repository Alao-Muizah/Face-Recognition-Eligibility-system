
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from register_gui import open_registration

BASE_DIR = Path(__file__).resolve().parent

# Colour theme
BG_COLOR = "#0B211B"
PANEL_COLOR = "#15372C"
BUTTON_COLOR = "#245640"
HOVER_COLOR = "#347653"
TEXT_COLOR = "#FFFFFF"
ACCENT_COLOR = "#75D6A0"

# Main dashboard
root = tk.Tk()
root.title("Exam Attendance & Verification System")
root.geometry("750x650")
root.configure(bg=BG_COLOR)
root.resizable(False, False)


def clear_content():
    """Remove the current screen from the content area."""
    for widget in content_area.winfo_children():
        widget.destroy()


def open_window(script_name):
    root.withdraw()

    script_path = BASE_DIR / script_name

    try:
        subprocess.run(
            [sys.executable, str(script_path)],
            cwd=BASE_DIR
        )
    finally:
        root.deiconify()


def open_eligibility():
    open_window("eligibility_gui.py")


def open_exam():
    open_window("exam_gui.py")


def open_attendance():
    open_window("attendance_gui.py")


def open_student_data():
    open_window("student_data.py")


def create_button(parent, text, command):
    tk.Button(
        parent,
        text=text,
        font=("Arial", 12, "bold"),
        width=30,
        height=2,
        bg=BUTTON_COLOR,
        fg=TEXT_COLOR,
        activebackground=HOVER_COLOR,
        activeforeground=TEXT_COLOR,
        relief="flat",
        cursor="hand2",
        command=command
    ).pack(pady=9)


def show_dashboard():
    """Display the main dashboard inside the content area."""
    clear_content()

    panel = tk.Frame(
        content_area,
        bg=PANEL_COLOR,
        padx=35,
        pady=25
    )
    panel.pack(pady=20)

    create_button(
        panel, "Register Students", open_registration_screen
    )

    create_button(
        panel, "Course Eligibility", open_eligibility
    )

    create_button(
        panel, "View Student Data", open_student_data
    )

    create_button(
        panel, "Start Examination", open_exam
    )

    create_button(
        panel, "Attendance Records", open_attendance
    )

    tk.Label(
        content_area,
        text="Student Registration  |  Eligibility  |  Examination  |  Attendance",
        font=("Arial", 9),
        bg=BG_COLOR,
        fg="#A8C9B5"
    ).pack(pady=10)


def open_registration_screen():
    clear_content()

    # Registration is embedded in the dashboard content area.
    open_registration(
        content_area,
        on_back=show_dashboard
    )


# Header
header = tk.Frame(root, bg=BG_COLOR)
header.pack(fill="x", pady=(35, 10))

tk.Label(
    header,
    text="EXAM ATTENDANCE SYSTEM",
    font=("Arial", 23, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR
).pack()

tk.Label(
    header,
    text="Examination Management Dashboard",
    font=("Arial", 11),
    bg=BG_COLOR,
    fg=ACCENT_COLOR
).pack(pady=8)


# Main screen area
content_area = tk.Frame(root, bg=BG_COLOR)
content_area.pack(fill="both", expand=True)

# Display dashboard initially
show_dashboard()

root.mainloop()

