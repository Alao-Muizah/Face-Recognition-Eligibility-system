import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from database.insert_data import insert_student
from src.school_data import  DEPARTMENT_DURATIONS, get_levels


from pathlib import Path 

BASE_DIR = Path(__file__).resolve().parent 

# Capture and Train scripts
def open_registration(parent):
    reg_win = tk.Toplevel(parent)
    reg_win.title("Register New Student")
    reg_win.geometry("430x600")
    reg_win.grab_set()

    tk.Label(
        reg_win,
        text="Student Registration",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    fields = {}

    # Student ID
    tk.Label(reg_win, text="Student ID:").pack(anchor="w", padx=40)

    student_id_entry = tk.Entry(reg_win, width=35)
    student_id_entry.pack(pady=5)
    fields["Student ID"] = student_id_entry

    # Full Name
    tk.Label(reg_win, text="Full Name:").pack(anchor="w", padx=40)

    name_entry = tk.Entry(reg_win, width=35)
    name_entry.pack(pady=5)
    fields["Full Name"] = name_entry

    # Matric Number
    tk.Label(reg_win, text="Matric Number:").pack(anchor="w", padx=40)

    matric_entry = tk.Entry(reg_win, width=35)
    matric_entry.pack(pady=5)
    fields["Matric Number"] = matric_entry

    # Gender dropdown
    tk.Label(reg_win, text="Gender:").pack(anchor="w", padx=40)

    gender_combo = ttk.Combobox(
        reg_win,
        values=["Male", "Female"],
        state="readonly",
        width=32
    )
    gender_combo.pack(pady=5)
    fields["Gender"] = gender_combo

    # Department dropdown
    
    departments = sorted(DEPARTMENT_DURATIONS.keys())

    tk.Label(reg_win, text="Department:").pack(anchor="w", padx=40)

    department_combo = ttk.Combobox(
        reg_win,
        values=departments,
        state="readonly",
        width=32
    )
    department_combo.pack(pady=5)

    fields["Department"] = department_combo

    # Level dropdown
    tk.Label(reg_win, text="Level:").pack(anchor="w", padx=40)

    level_combo = ttk.Combobox(
        reg_win,
        state="readonly",
        width=32
    )
    level_combo.pack(pady=5)
    fields["Level"] = level_combo

    # Determine the available levels for each department
    department_durations = {}

    

    # Update levels when department changes
    def update_levels(event=None):
        selected_department = department_combo.get()
        levels = get_levels(selected_department)

        level_combo["values"] = levels
        level_combo.set("")

    department_combo.bind(
        "<<ComboboxSelected>>",
        update_levels
    )

    # Register student
    def handle_register():
        s_id = student_id_entry.get().strip()
        full_name = name_entry.get().strip()
        matric_number = matric_entry.get().strip()
        gender = gender_combo.get()
        department = department_combo.get()
        level = level_combo.get()

        if not all([
            s_id,
            full_name,
            matric_number,
            gender,
            department,
            level
        ]):
            messagebox.showwarning(
                "Missing Data",
                "Please complete all registration fields."
            )
            return

        # Save student details
        success, msg = insert_student(
            s_id,
            full_name,
            matric_number,
            gender,
            department,
            level
        )

        if not success:
            messagebox.showerror("Registration Error", msg)
            return
        
        
        
        try:
            messagebox.showinfo(
                "Face Capture",
                "Camera will open to capture 25 face images."
            )

            # Step 1: Capture face images
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "src.capture_face",
                    s_id
                ],
                capture_output=True,
                text=True,
                cwd=str(BASE_DIR)
            )

            print("CAPTURE RETURN CODE:", result.returncode)
            print("CAPTURE OUTPUT:", result.stdout)
            print("CAPTURE ERROR:", result.stderr)

            # Stop if capture was unsuccessful
            if result.returncode != 0:
                messagebox.showerror(
                    "Capture Failed",
                    result.stderr or result.stdout
                )
                return

            # Step 2: Train the recognition model
            from src.train_model import train_model

            if not train_model():
                messagebox.showerror(
                    "Training Failed",
                    "Face capture succeeded, but model training failed."
                )
                return

            # Step 3: Confirm registration
            messagebox.showinfo(
                "Complete",
                "Student registered and face recognition model trained successfully!"
            )

            reg_win.destroy()

        except Exception as e:
            messagebox.showerror(
                "Registration Error",
                str(e)
            )

    tk.Button(
        reg_win,
        text="Save & Capture Face",
        command=handle_register,
        bg="#2e7d32",
        fg="white",
        width=25,
        pady=6
    ).pack(pady=20)
