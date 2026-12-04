import cv2 as cv 
import numpy as np 
import winsound 
from datetime import datetime
import sqlite3
from pathlib import Path 

from src.paths import DATABASE_PATH, MODEL_PATH, MODEL_DIR

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()


# winsound.Beep(Requency in Hertz, duration in milliseconds) 
def eligible_sound():
  winsound.Beep(1000, 1000) 

def not_eligible_sound():
    winsound.Beep(400, 1000)
 
# Load trained LBPH model
recognizer = cv.face.LBPHFaceRecognizer_create()

# Load the OpenCV model
recognizer.read(str(MODEL_DIR / "trainer.yml"))

# Load the label mapping
label_map = np.load(
    str(MODEL_DIR / "Label_map.npy"),
    allow_pickle=True
).item()
# load face detection classifier
face_detector = cv.CascadeClassifier(cv.data.haarcascades + "haarcascade_frontalface_default.xml")

# open the laptop webcam

def compare_face(frame):

    if frame is None:
        return None, None

    # Convert frame to grayscale
    gray = cv.cvtColor(
        frame,
        cv.COLOR_BGR2GRAY
    )

    # Detect faces
    detected_faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100)
    )

    if len(detected_faces) == 0:
        return None, None

    # Process the first detected face
    x, y, w, h = detected_faces[0]

    face = gray[y:y+h, x:x+w]

    # Resize to training image dimensions
    face = cv.resize(face, (255, 255))

    # Compare with trained model
    label, confidence = recognizer.predict(face)

    student_id = label_map.get(label, "Unknown")

    THRESHOLD = 50

    if confidence < THRESHOLD:
        return student_id, confidence

    return "Unknown", confidence
    # print(f"Predicted label: {label}")
    # print(f"Confidence distance: {confidence:.2f}")
    # print(f"Student id: {student_id}")

    # Release webcam resources
    camera.release()
    cv.destroyAllWindows()

    # Fetching students info 
    
    THRESHOLD = 50

    if confidence is None:
        return None, None

    if confidence < THRESHOLD:
        return student_id, confidence

    return "Unknown", confidence

    
    
    
    