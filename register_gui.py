
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import cv2 as cv
import time

from PIL import Image, ImageTk

from database.insert_data import insert_student
from src.school_data import DEPARTMENT_DURATIONS, get_levels
from src.paths import DATABASE_PATH, DATASET_DIR
from src.compare import face_detector
from src.train_model import train_model

# DASHBOARD_SIZE = "750x650"
# REGISTRATION_SIZE = "1100x1050"

class RegistrationGUI:

    def __init__(self, parent=None, on_back=None):

        self.standalone = parent is None

        # Main application window
        
        if self.standalone:
            self.root = tk.Tk()
        else:
            self.root = parent.winfo_toplevel()

        self.root.title("Student Registration")
        self.root.configure(bg="#0B211B")
        self.root.resizable(True, True)

        # Get available screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Use 90% of screen dimensions
        window_width = int(screen_width * 0.90)
        window_height = int(screen_height * 0.85)

        # Centre the window
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        # self.root.geometry(
        #     f"{window_width}x{window_height}+{x}+{y}"
        # )
        
        self.root.geometry("950x650")
        self.root.resizable(True, True)
        
        self.on_back = on_back
        # Registration page embedded in parent
        # self.page = tk.Frame(
        #     parent if parent is not None else self.root,
        #     bg="#0B211B"
        # )

        # self.page.pack(fill="both", expand=True)
        
        # Main registration container
        self.page = tk.Frame(
            parent if parent is not None else self.root,
            bg="#0B211B"
        )
        self.page.pack(fill="both", expand=True)

        # Scrollable canvas
        self.canvas = tk.Canvas(
            self.page,
            bg="#0B211B",
            highlightthickness=0
        )

        self.scrollbar = ttk.Scrollbar(
            self.page,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(
            yscrollcommand=self.scrollbar.set
        )

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Frame containing all registration widgets
        self.scrollable_frame = tk.Frame(
            self.canvas,
            bg="#0B211B"
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )

        # Update scroll region when content changes
        self.scrollable_frame.bind(
            "<Configure>",
            lambda event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        # Make content fit the available window width
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfig(
                self.canvas_window,
                width=event.width
            )
        )

        # Mouse-wheel scrolling (Windows)
        self.canvas.bind_all(
            "<MouseWheel>",
            self.scroll_page
        )

        # Student information
        self.student_id = None
        self.student_saved = False

        # Camera variables
        self.camera = None
        self.camera_running = False
        self.capture_active = False
        self.current_frame = None

        self.target_images = 25
        self.saved_images = 0
        self.last_capture_time = 0
        self.capture_interval = 0.4

        self.setup_interface()

        # Open camera
        self.open_camera()

        # Only standalone registration owns the window close event
        if self.standalone:
            self.root.protocol(
                "WM_DELETE_WINDOW",
                self.close_window
            )
            
    def scroll_page(self, event):
        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )
    
     
    # ======= MAIN INTERFACE ============== #

    def setup_interface(self):

        # header = tk.Frame(
        #     self.page,
        #     bg="#0B211B"
        # )
        header = tk.Frame(
            self.scrollable_frame,
            bg="#0B211B"
        )
        header.pack(fill="x", padx=25, pady=15)

        tk.Label(
            header,
            text="STUDENT REGISTRATION",
            font=("Arial", 20, "bold"),
            bg="#0B211B",
            fg="white"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="REGISTER STUDENT DETAILS AND CAPTURE FACE IMAGES",
            font=("Arial", 9),
            bg="#0B211B",
            fg="#A9C8B7"
        ).pack(anchor="w", pady=5)

        content = tk.Frame(
            self.scrollable_frame,
            bg="#0B211B"
        )
        
        content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=5
        )

        self.create_student_form(content)
        self.create_camera_panel(content)
        
        self.status_label = tk.Label(
        self.scrollable_frame,
        text="Enter student details to begin.",
        bg="#204B39",
        fg="white",
        font=("Arial", 10),
        anchor="w",
        padx=15,
        pady=10
    )
            
        self.status_label.pack(
            fill="x",
            side="bottom"
        )

    # ============== STUDENT FORM ==============

    def create_student_form(self, parent):

        panel = tk.Frame(
            parent,
            bg="#15372C",
            padx=20,
            pady=15
        )

        panel.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        tk.Label(
            panel,
            text="STUDENT INFORMATION",
            font=("Arial", 13, "bold"),
            bg="#15372C",
            fg="white"
        ).pack(anchor="w", pady=(0, 12))

        self.entries = {}

        self.add_entry(panel, "Student ID", "student_id")
        self.add_entry(panel, "Full Name", "full_name")
        self.add_entry(panel, "Matric Number", "matric_number")

        self.add_combobox(
            panel,
            "Gender",
            "gender",
            ["Male", "Female"]
        )

        departments = sorted(DEPARTMENT_DURATIONS.keys())

        self.add_combobox(
            panel,
            "Department",
            "department",
            departments
        )

        self.add_combobox(
            panel,
            "Level",
            "level",
            []
        )

        self.entries["department"].bind(
            "<<ComboboxSelected>>",
            self.update_levels
        )

        # Save student button
        self.save_button = tk.Button(
            panel,
            text="SAVE STUDENT",
            font=("Arial", 10, "bold"),
            bg="#226343",
            fg="white",
            activebackground="#2E8054",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            pady=10,
            command=self.save_student
        )

        self.save_button.pack(
            fill="x",
            pady=(20, 8)
        )

        # Capture button
        self.capture_button = tk.Button(
            panel,
            text="START FACE CAPTURE",
            font=("Arial", 10, "bold"),
            bg="#245640",
            fg="white",
            activebackground="#2E8054",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            pady=10,
            state="disabled",
            command=self.start_capture
        )

        self.capture_button.pack(fill="x")

        # Capture status
        self.capture_status = tk.Label(
            panel,
            text="Image Status: Not Captured",
            font=("Arial", 10, "bold"),
            bg="#15372C",
            fg="#E6C46A"
        )

        self.capture_status.pack(
            anchor="w",
            pady=(15, 5)
        )

        self.counter_label = tk.Label(
            panel,
            text="Images Captured: 0/25",
            font=("Arial", 10),
            bg="#15372C",
            fg="white"
        )

        self.counter_label.pack(anchor="w")

        # Back to dashboard
        tk.Button(
            panel,
            text="BACK TO DASHBOARD",
            font=("Arial", 10, "bold"),
            bg="#713C37",
            fg="white",
            relief="flat",
            cursor="hand2",
            pady=10,
            # command=self.root.destroy            
            command=self.close_window
            
        ).pack(
            fill="x",
            side="bottom",
            pady=(15, 0)
        )

    # ============== FORM FIELD HELPERS ==============

    def add_entry(self, parent, label, key):

        tk.Label(
            parent,
            text=label,
            bg="#15372C",
            fg="white",
            font=("Arial", 10)
        ).pack(anchor="w", pady=(7, 3))

        entry = tk.Entry(
            parent,
            font=("Arial", 11),
            bg="#F0F5F1",
            fg="#263B32",
            relief="flat",
            width=35
        )

        entry.pack(
            fill="x",
            ipady=6
        )

        self.entries[key] = entry

    def add_combobox(self, parent, label, key, values):

        tk.Label(
            parent,
            text=label,
            bg="#15372C",
            fg="white",
            font=("Arial", 10)
        ).pack(anchor="w", pady=(7, 3))

        combo = ttk.Combobox(
            parent,
            values=values,
            state="readonly",
            font=("Arial", 10)
        )

        combo.pack(
            fill="x",
            ipady=3
        )

        self.entries[key] = combo

    # ============== UPDATE LEVELS ==============

    def update_levels(self, event=None):

        department = self.entries["department"].get()

        levels = get_levels(department)

        self.entries["level"]["values"] = levels
        self.entries["level"].set("")

    # ============== SAVE STUDENT DETAILS ==============

    def save_student(self):

        student_id = self.entries["student_id"].get().strip()
        full_name = self.entries["full_name"].get().strip()
        matric_number = self.entries["matric_number"].get().strip()
        gender = self.entries["gender"].get()
        department = self.entries["department"].get()
        level = self.entries["level"].get()

        if not all([
            student_id,
            full_name,
            matric_number,
            gender,
            department,
            level
        ]):

            messagebox.showwarning(
                "Missing Information",
                "Please complete all student registration fields.",
                parent=self.root
            )
            return

        try:

            success, message = insert_student(
                student_id,
                full_name,
                matric_number,
                gender,
                department,
                level
            )

            if not success:

                messagebox.showerror(
                    "Registration Error",
                    message,
                    parent=self.root
                )
                return

            self.student_id = student_id
            self.student_saved = True

            # Disable editing after saving
            for key, widget in self.entries.items():
                widget.config(state="disabled")

            self.save_button.config(
                state="disabled",
                text="STUDENT SAVED"
            )

            self.capture_button.config(
                state="normal"
            )

            self.status_label.config(
                text=f"Student {student_id} saved. Ready for face capture."
            )

            messagebox.showinfo(
                "Student Saved",
                "Student details saved successfully.\n\n"
                "You can now start face capture.",
                parent=self.root
            )

        except Exception as error:

            messagebox.showerror(
                "Registration Error",
                str(error),
                parent=self.root
            )

    # ============== CAMERA PANEL ==============

    def create_camera_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg="#15372C",
            padx=15,
            pady=15
        )

        panel.pack(
            side="right",
            fill="both",
            expand=True,
            padx=(10, 0)
        )

        tk.Label(
            panel,
            text="LIVE FACE CAMERA",
            font=("Arial", 13, "bold"),
            bg="#15372C",
            fg="white"
        ).pack(anchor="w", pady=(0, 12))

        self.camera_area = tk.Frame(
            panel,
            bg="#0B211B",
            height=400
        )

        self.camera_area.pack(
            fill="both",
            expand=True
        )

        self.camera_area.pack_propagate(False)

        self.camera_label = tk.Label(
            self.camera_area,
            text="Starting camera...",
            bg="#0B211B",
            fg="white"
        )

        self.camera_label.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            panel,
            text="Position your face clearly in front of the camera.",
            font=("Arial", 9),
            bg="#15372C",
            fg="#A9C8B7"
        ).pack(pady=10)

    # ============== OPEN CAMERA ==============

    def open_camera(self):

        self.camera = cv.VideoCapture(
            0,
            cv.CAP_DSHOW
        )

        if not self.camera.isOpened():

            self.camera_label.config(
                text="Unable to access webcam."
            )

            self.status_label.config(
                text="Camera unavailable."
            )

            messagebox.showerror(
                "Camera Error",
                "Unable to open webcam.",
                parent=self.root
            )

            return

        self.camera.set(cv.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv.CAP_PROP_FRAME_HEIGHT, 480)

        self.camera_running = True

        self.update_camera()

    # ============== LIVE CAMERA UPDATE ==============

    def update_camera(self):

        if not self.camera_running:
            return

        if self.camera and self.camera.isOpened():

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

                if self.capture_active:

                    self.capture_face_image(
                        gray,
                        detected_faces
                    )

                frame = cv.cvtColor(
                    frame,
                    cv.COLOR_BGR2RGB
                )

                image = Image.fromarray(frame)

                width = max(1, self.camera_area.winfo_width())
                height = max(1, self.camera_area.winfo_height())

                image.thumbnail((width, height))

                photo = ImageTk.PhotoImage(image=image)

                self.camera_label.config(
                    image=photo,
                    text=""
                )

                self.camera_label.image = photo

        if self.camera_running:
            self.root.after(30, self.update_camera)

    # ============== START FACE CAPTURE ==============

    def start_capture(self):

        if not self.student_saved:

            messagebox.showwarning(
                "Student Not Saved",
                "Save the student details before capturing faces.",
                parent=self.root
            )
            return

        if not self.camera or not self.camera.isOpened():

            messagebox.showerror(
                "Camera Error",
                "The webcam is not available.",
                parent=self.root
            )
            return

        if self.capture_active:
            return

        folder = DATASET_DIR / self.student_id

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

        # Clear images from a previous incomplete attempt
        for old_image in folder.glob("face_*.jpg"):
            old_image.unlink()

        self.saved_images = 0
        self.last_capture_time = 0

        self.counter_label.config(
            text=f"Images Captured: 0/{self.target_images}"
        )

        self.capture_status.config(
            text="Image Status: Capturing...",
            fg="#E6C46A"
        )

        self.status_label.config(
            text="Face capture started. Keep your face in view."
        )

        self.capture_active = True

        self.capture_button.config(
            state="disabled",
            text="CAPTURING..."
        )

    # ============== CAPTURE FACE IMAGE ==============

    def capture_face_image(self, gray_frame, detected_faces):

        if len(detected_faces) != 1:

            self.status_label.config(
                text="Please ensure exactly one face is visible."
            )
            return

        current_time = time.monotonic()

        if current_time - self.last_capture_time < self.capture_interval:
            return

        x, y, w, h = detected_faces[0]

        face = gray_frame[y:y+h, x:x+w]

        folder = DATASET_DIR / self.student_id

        image_path = folder / f"face_{self.saved_images + 1}.jpg"

        if cv.imwrite(str(image_path), face):

            self.saved_images += 1
            self.last_capture_time = current_time

            self.counter_label.config(
                text=f"Images Captured: {self.saved_images}/{self.target_images}"
            )

            self.status_label.config(
                text=f"Capturing face images: {self.saved_images}/{self.target_images}"
            )

        if self.saved_images >= self.target_images:
            self.complete_capture()

    # ============== COMPLETE FACE CAPTURE ==============

    def complete_capture(self):

        self.capture_active = False

        folder = DATASET_DIR / self.student_id

        try:

            with sqlite3.connect(DATABASE_PATH) as connection:

                cursor = connection.cursor()

                cursor.execute("""
                    UPDATE Students
                    SET face_image_path = ?
                    WHERE student_id = ?
                """, (str(folder), self.student_id))

                if cursor.rowcount != 1:
                    raise Exception(
                        "Student record could not be updated."
                    )

            # Retrain the recognition model
            training_result = train_model()

            if training_result is False:
                raise Exception(
                    "Face images were saved, but model training failed."
                )

            self.capture_status.config(
                text="Image Status: Captured",
                fg="#75D6A0"
            )

            self.status_label.config(
                text="Registration and face capture completed successfully."
            )

            self.capture_button.config(
                text="CAPTURE COMPLETE",
                state="disabled"
            )

            messagebox.showinfo(
                "Registration Complete",
                "All 25 face images have been captured successfully.\n\n"
                "The recognition model has been updated.",
                parent=self.root
            )

            # Reset for the next student without restarting the camera
            self.root.after(
                500,
                self.reset_registration_form
            )

        except Exception as error:

            self.capture_status.config(
                text="Image Status: Training/Registration Error",
                fg="#E6C46A"
            )

            self.capture_button.config(
                text="RETRY / CHECK MODEL",
                state="disabled"
            )

            self.status_label.config(
                text="Capture completed, but final processing needs attention."
            )

            messagebox.showerror(
                "Capture Error",
                str(error),
                parent=self.root
            )

    # ============== RESET FORM FOR NEXT STUDENT ==============

    def reset_registration_form(self):

        if not self.page.winfo_exists():
            return

        # Clear all fields and restore their original states
        for key, widget in self.entries.items():

            if isinstance(widget, ttk.Combobox):

                widget.config(state="readonly")
                widget.set("")

            else:

                widget.config(state="normal")
                widget.delete(0, tk.END)

        # Clear the level options
        self.entries["level"]["values"] = []

        # Reset student information
        self.student_id = None
        self.student_saved = False

        # Reset capture variables
        self.saved_images = 0
        self.capture_active = False
        self.last_capture_time = 0

        # Reset buttons
        self.save_button.config(
            state="normal",
            text="SAVE STUDENT"
        )

        self.capture_button.config(
            state="disabled",
            text="START FACE CAPTURE"
        )

        # Reset labels
        self.capture_status.config(
            text="Image Status: Not Captured",
            fg="#E6C46A"
        )

        self.counter_label.config(
            text="Images Captured: 0/25"
        )

        self.status_label.config(
            text="Enter details to register the next student."
        )

    # ============== RETURN TO DASHBOARD / CLOSE ==============

    def close_window(self):

        self.camera_running = False
        self.capture_active = False

        if self.camera and self.camera.isOpened():
            self.camera.release()

        if self.standalone:
            self.root.destroy()

        else:
            self.page.destroy()

            if self.on_back:
                self.on_back()


# ============== OPEN REGISTRATION ==============

def open_registration(parent, on_back=None):

    return RegistrationGUI(
        parent=parent,
        on_back=on_back
    )


if __name__ == "__main__":

    app = RegistrationGUI()
    app.root.mainloop()
