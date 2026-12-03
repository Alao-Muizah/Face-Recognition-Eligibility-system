import cv2 as cv
import os
import sys
import sqlite3
import time

from paths import DATABASE_PATH, DATASET_DIR, MODEL_DIR

# Getting student ID from command-line argument
if len(sys.argv) < 2:
    print("Error: Student ID not provided.")
    sys.exit(2)

student_id = sys.argv[1]

# Folder to save captured faces
folder = DATASET_DIR / student_id 
folder.mkdir(parents=True, exist_ok=True)

# Database connection
connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

# Loading webcam
camera = cv.VideoCapture(0)

if not camera.isOpened():
    print("Could not access webcam.")
    connection.close()
    sys.exit(1)

# Loading face detection model
face_cascade = cv.CascadeClassifier(
    cv.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

TARGET_IMAGES = 25

print("Position your face in front of the camera")
print("Press 'S' once to capture 25 images")
print("Press 'Q' to quit")

try:
    while True:

        success, frame = camera.read()

        if not success:
            print("Could not access webcam")
            break

        # Convert frame to grayscale
        gray_frame = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)

        # Detect faces
        faces = face_cascade.detectMultiScale(
            gray_frame,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(100, 100)
        )

        # Draw rectangle around detected face
        for x, y, w, h in faces:
            cv.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

        cv.imshow("Face Recognition", frame)

        key = cv.waitKey(1) & 0xFF

        if key == ord('s'):

            if len(faces) != 1:
                print("Please ensure exactly one face is visible.")
                continue

            print("\nStarting automatic face capture...")

            saved_images = 0

            while saved_images < TARGET_IMAGES:

                success, frame = camera.read()

                if not success:
                    print("Could not capture frame.")
                    break

                gray_frame = cv.cvtColor(
                    frame,
                    cv.COLOR_BGR2GRAY
                )

                faces = face_cascade.detectMultiScale(
                    gray_frame,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(100, 100)
                )

                if len(faces) == 1:

                    x, y, w, h = faces[0]

                    face = gray_frame[y:y+h, x:x+w]

                    saved_images += 1

                    image_path = folder / f"face_{saved_images}.jpg"

                    cv.imwrite(str(image_path), face)

                    print(
                        f"Captured image {saved_images}/{TARGET_IMAGES}"
                    )

                    time.sleep(0.4)

                else:
                    print("Face not detected clearly. Adjust your position.")

            if saved_images > 0:

                cursor.execute("""
                    UPDATE Students
                    SET face_image_path = ?
                    WHERE student_id = ?
                """, (str(folder), student_id))

                connection.commit()

                if cursor.rowcount == 1:
                    print("\nStudent face registration successful!")
                    print(f"Total images captured: {saved_images}")
                else:
                    print("Student ID not found in database.")

            if saved_images < TARGET_IMAGES:
                print("Capture incomplete. You can press S to try again.")

        elif key == ord('q'):
            print("Closing camera...")
            break

finally:
    camera.release()
    cv.destroyAllWindows()
    cursor.close()
    connection.close()



