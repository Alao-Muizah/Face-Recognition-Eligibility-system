import cv2 as cv
import sys
import sqlite3
import time

from .paths import DATABASE_PATH, DATASET_DIR


def capture_faces(student_id):

    folder = DATASET_DIR / student_id
    folder.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()
    
    # Openeing the webcam
    camera = cv.VideoCapture(0)

    if not camera.isOpened():
        print("Could not access webcam.")
        connection.close()
        return False
    
    # Loading the face detection model
    face_cascade = cv.CascadeClassifier(
        cv.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    TARGET_IMAGES = 25 # Capturing 25 images for each student to ensure the model has enough data to learn from  
    capture_complete = False
    
    # Tryying to read the webcam and capture faces
    try:
        print("Position your face in front of the camera")
        print("Press 'S' to capture 25 images")
        print("Press 'Q' to quit")

        while True:

            success, frame = camera.read()

            if not success:
                print("Could not access webcam.")
                break

            gray_frame = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)

            faces = face_cascade.detectMultiScale(
                gray_frame,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(100, 100)
            )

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

                        image_path = folder / f"face_{saved_images + 1}.jpg"

                        if cv.imwrite(str(image_path), face):
                            saved_images += 1
                            print(
                                f"Captured image {saved_images}/{TARGET_IMAGES}"
                            )

                        time.sleep(0.4)

                    else:
                        print("Face not detected clearly. Adjust your position.")

                if saved_images == TARGET_IMAGES:

                    cursor.execute("""
                        UPDATE Students
                        SET face_image_path = ?
                        WHERE student_id = ?
                    """, (str(folder), student_id))

                    connection.commit()

                    if cursor.rowcount == 1:
                        print("\nStudent face registration successful!")
                        capture_complete = True
                    else:
                        print("Student ID not found in database.")

                else:
                    print("Capture incomplete. Press S to try again.")

            elif key == ord('q'):
                print("Closing camera...")
                break

    finally:
        camera.release()
        cv.destroyAllWindows()
        cursor.close()
        connection.close()

    return capture_complete


if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Error: Student ID not provided.")
        sys.exit(2)

    student_id = sys.argv[1]

    success = capture_faces(student_id)

    if not success:
        sys.exit(1)
        


