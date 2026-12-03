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

def open_window(script_name):
    root.withdraw()

    script_path = BASE_DIR / script_name

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR
    )

    root.deiconify()


def open_registration_screen():
    root.withdraw()
    open_registration(root)
    root.deiconify()


def open_eligibility():
    open_window("eligibility_gui.py")


def open_exam():
    open_window("exam_gui.py")


def open_attendance():
    open_window("attendance_gui.py")


# Main dashboard
root = tk.Tk()
root.title("Exam Attendance & Verification System")
root.geometry("750x550")
root.configure(bg=BG_COLOR)
root.resizable(False, False)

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


# Dashboard panel
panel = tk.Frame(root, bg=PANEL_COLOR, padx=35, pady=30)
panel.pack(pady=25)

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


create_button(panel, "Register Students", open_registration_screen)
create_button(panel, "Course Eligibility", open_eligibility)
create_button(panel, "Start Examination", open_exam)
create_button(panel, "Attendance Records", open_attendance)


tk.Label(
    root,
    text="Student Registration  |  Eligibility  |  Examination  |  Attendance",
    font=("Arial", 9),
    bg=BG_COLOR,
    fg="#A8C9B5"
).pack(pady=10)


root.mainloop()


