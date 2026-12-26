
import cv2 as cv
import numpy as np
import winsound

from src.paths import MODEL_DIR


# Sound functions
def eligible_sound():
    winsound.Beep(1000, 1000)


def not_eligible_sound():
    winsound.Beep(400, 1000)


# Face detection classifier
face_detector = cv.CascadeClassifier(
    cv.data.haarcascades + "haarcascade_frontalface_default.xml"
)


# Model variables
recognizer = None
label_map = None


def load_model():
    """
    Load the trained model only when face comparison is needed.
    """

    global recognizer, label_map

    if recognizer is not None and label_map is not None:
        return True

    model_file = MODEL_DIR / "trainer.yml"
    label_file = MODEL_DIR / "Label_map.npy"

    # Check whether training has been completed
    if not model_file.exists() or not label_file.exists():
        return False

    # Create and load the LBPH recognizer
    recognizer = cv.face.LBPHFaceRecognizer_create()
    recognizer.read(str(model_file))

    # Load label mapping
    label_map = np.load(
        str(label_file),
        allow_pickle=True
    ).item()

    return True


def compare_face(frame):

    if frame is None:
        return None, None

    # Load model when comparison is first requested
    if not load_model():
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

