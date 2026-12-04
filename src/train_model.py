import cv2 as cv
import os
import numpy as np
import sys

from .paths import MODEL_DIR, DATASET_DIR

os.makedirs(MODEL_DIR, exist_ok=True)


def train_model():
    
    # defining lists to hold the face images and their corresponding labels 
    
    faces = []
    labels = [] 
    label_map = {}
    current_label = 0

    for student_id in os.listdir(DATASET_DIR):

        student_path = os.path.join(DATASET_DIR, student_id)

        if not os.path.isdir(student_path):
            continue

        current_label += 1
        label_map[current_label] = student_id

        for image_name in os.listdir(student_path):

            image_path = os.path.join(student_path, image_name)

            image = cv.imread(image_path, cv.IMREAD_GRAYSCALE)

            if image is None:
                continue

            faces.append(image)
            labels.append(current_label)

    if not faces:
        print("No face images found. Training cannot continue.")
        return False

    labels = np.array(labels, dtype=np.int32)

    recognizer = cv.face.LBPHFaceRecognizer_create(
        radius=1,
        neighbors=8,
        grid_x=8,
        grid_y=8
    )

    recognizer.train(faces, labels)

    recognizer.write(str(MODEL_DIR / "trainer.yml"))

    np.save(str(MODEL_DIR / "Label_map.npy"), label_map)

    print("Training completed successfully.")
    print(f"Number of face images: {len(faces)}")
    print(f"Number of students: {len(label_map)}")

    return True


if __name__ == "__main__":
    success = train_model()

    if not success:
        sys.exit(1)