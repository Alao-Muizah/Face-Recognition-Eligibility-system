# Examination Verification and Attendance Management System

A Python-based desktop application designed to automate student identity verification and examination attendance management using facial recognition.

The system combines computer vision, database management, and Arduino hardware integration to provide a platform for registering students, managing course eligibility, verifying students during examinations, and recording attendance.

The application features a graphical user interface (GUI) developed with Tkinter.

## Features

### 1. Student Registration
- Register students with their personal and academic information.
- Capture facial images using a webcam.
- Store captured facial images in individual student folders.
- Automatically update the facial recognition model after successful registration and image capture.

### 2. Facial Recognition
- Uses OpenCV's Local Binary Patterns Histograms (LBPH) algorithm.
- Detects and recognizes registered students.
- Compares captured facial images against the trained recognition model.
- Maintains a label map connecting numerical recognition labels to student IDs.
- Loads the trained model when facial comparison is required.

### 3. Course Eligibility Management
- Assign students to courses they are eligible to take.
- Check student eligibility before examination verification.
- Manage existing course eligibility records.

### 4. Examination Management
- Create examination sessions for specific courses and dates.
- Verify student identities during examinations.
- Restrict attendance verification to eligible students.

### 5. Attendance Management
- Record student sign-in and sign-out times.
- Associate attendance records with examination sessions.
- View and manage examination attendance records.
- Can also download examination attendance records

### 6. Arduino Hardware Integration
- Communicates with an Arduino board through serial communication.
- Supports hardware feedback during the examination verification process.
- Integrates external components such as LEDs for verification feedback.

### 7. Graphical User Interface
- Desktop interface developed with Tkinter.
- Central application dashboard.
- Separate interfaces for student registration, examination verification, eligibility management, and attendance records.
- Consistent dark-green user interface design.

### 8. Local Data Storage
- Uses SQLite for database management.
- Automatically creates the application's database and storage directories.
- Stores facial datasets and trained recognition models locally.
- Does not require a previously trained recognition model to open the application dashboard.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Tkinter | Graphical user interface |
| OpenCV | Face detection and recognition |
| LBPH | Facial recognition algorithm |
| NumPy | Numerical operations and label mapping |
| SQLite | Database management |
| PySerial | Arduino serial communication |
| Arduino | Hardware integration and feedback |

---

## Project Structure

```text
Face-Recognition-Eligibility-System/
│
├── database/
│   ├── __init__.py
│   └── insert_data.py
│
├── src/
│   ├── __init__.py
│   ├── arduino_control.py
│   ├── capture_face.py
│   ├── check_eligibility.py
│   ├── compare.py
│   ├── paths.py
│   ├── record_attendance.py
│   ├── school_data.py
│   └── train_model.py
│
├── attendance_gui.py
├── dashboard.py
├── eligibility_gui.py
├── exam_gui.py
├── main.py
├── register_gui.py
├── student_data.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

### File and Folder Descriptions

| File/Folder | Description |
|---|---|
| `database/` | Contains database-related scripts and resources. |
| `src/` | Contains the core application logic and supporting modules. |
| `arduino_control.py` | Handles communication with the Arduino board. |
| `capture_face.py` | Captures and stores student facial images. |
| `check_eligibility.py` | Checks whether students are eligible for specific courses. |
| `compare.py` | Handles facial detection and recognition comparison. |
| `paths.py` | Defines application storage paths. |
| `record_attendance.py` | Handles examination attendance recording. |
| `school_data.py` | Handles school-related data used by the application. |
| `train_model.py` | Trains and saves the LBPH facial recognition model. |
| `attendance_gui.py` | Provides the attendance records interface. |
| `eligibility_gui.py` | Provides the course eligibility management interface. |
| `exam_gui.py` | Provides the examination verification interface. |
| `main.py` | Application entry point, sontains main dashboard interface |
| `register_gui.py` | Provides the student registration interface. |
| `student_data.py` | Provides the registered student records interface. |
| `requirements.txt` | Lists the Python dependencies. |
| `.gitignore` | Specifies files and directories excluded from Git tracking. |

---

## System Workflow

The system follows these major processes:

1. **Application Initialization:** The application creates the required storage directories and database when necessary. 
2. **Student Registration:** The administrator enters the student's details into the application.
3. **Facial Image Capture:** The system captures facial images using a webcam.
4. **Model Training:** After successful facial image registration, the system trains or updates the LBPH recognition model using the available registered student datasets.
5. **Course Eligibility:** Students are assigned to the courses they are eligible to take.
6. **Examination Session:** An examination session is created for a selected course.
7. **Student Verification:** The system detects and identifies students using facial recognition.
8. **Eligibility Check:** The system checks whether the identified student is eligible for the examination.
9. **Attendance Recording:** Verified and eligible students have their attendance recorded.
10. **Attendance Review:** Administrators can view the recorded examination attendance and can also download it.

---

## Installation and Setup

### Prerequisites

Before installing the application, ensure you have:

- Python 3.10 or later (Python 3.12 recommended).
- Git installed.
- A working webcam. 
- An Arduino board and compatible USB connection for hardware integration.

### 1. Clone the Repository

```bash
git clone <https://github.com/Alao-Muizah/Face-Recognition-Eligibility-system.git>
```

Navigate into the project directory:

```bash
cd Face-Recognition-Eligibility-system
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

The project uses `opencv-contrib-python` because the LBPH face recognizer is included in OpenCV's contrib modules.

Avoid installing multiple conflicting OpenCV Python distributions in the same environment.

### 4. Connect the Arduino

For hardware integration:

- Connect the Arduino board to the computer using a USB cable.
- Upload the corresponding Arduino sketch to the board.
- Configure the correct serial port and baud rate in the Arduino control module.

The serial port configuration may need to be adjusted depending on the computer.

### 5. Run the Application

From the project root directory, execute:

```bash
python main.py
```

The application dashboard should open, providing access to the available modules.

The database and required storage directories are initialized automatically. The trained facial recognition model is generated after successful facial image registration and training.

---

## Application Data Storage

The application stores its generated data in the user's local Windows AppData directory.

```text
%LOCALAPPDATA%\ExamAttendance\
```

The directory is automatically created when required.

Its structure is:

```text
ExamAttendance/
│
├── exam_database.db
│
├── dataset/
│   └── <student_id>/
│       ├── face_1.jpg
│       ├── face_2.jpg
│       └── ...
│
└── models/
    ├── trainer.yml
    └── Label_map.npy
```

### Description

- **exam_database.db:** Stores student information, course eligibility, examination sessions, and attendance records.
- **dataset/:** Stores captured facial images for registered students.
- **trainer.yml:** Contains the trained LBPH face recognition model.
- **Label_map.npy:** Stores the mapping between numerical recognition labels and student IDs.

The `trainer.yml` and `Label_map.npy` files are generated during model training. They are not required simply to launch the dashboard.

These files are generated locally and are not included in the GitHub repository.

---

## Dependencies

The main external Python packages used include:

```text
opencv-contrib-python
numpy
pyserial
Pillow
openpyxl
```

Install them using:

```bash
pip install -r requirements.txt
```

Python standard-library modules such as `sqlite3`, `tkinter`, `os`, `sys`, and `pathlib` do not require separate installation.

---

