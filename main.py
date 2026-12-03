import subprocess
import sys
import tkinter as tk
from register_gui import open_registration
from pathlib import Path

def launch_exam_gui():
    
    BASE_DIR = Path(__file__).resolve().parent
    EXAM_GUI_SCRIPT = BASE_DIR / "exam_gui.py"
    
    root.destroy()  # Close the launcher menu
    subprocess.run([sys.executable, str(EXAM_GUI_SCRIPT)],
                   cwd=BASE_DIR)  


root = tk.Tk()
root.title("Exam Verification System")
root.geometry("450x300")

tk.Label(
    root, text="Exam Attendance & Eligibility", font=("Arial", 16, "bold")
).pack(pady=30)

tk.Button(
    root,
    text="Register New Data",
    font=("Arial", 12),
    width=25,
    height=2,
    bg="#1565c0",
    fg="white",
    command=lambda: open_registration(root),
).pack(pady=10)

print("Launching Exam GUI...")
tk.Button(
    root,
    text="Start Exam",
    font=("Arial", 12),
    width=25,
    height=2,
    bg="#2e7d32",
    fg="white",
    command=launch_exam_gui,
).pack(pady=10)

root.mainloop()

