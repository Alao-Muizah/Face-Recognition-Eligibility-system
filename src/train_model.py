import cv2 as cv 
import os 
import numpy as np 
import os

from src.paths import MODEL_DIR

os.makedirs(MODEL_DIR, exist_ok=True)

def train_model(dataset_dir):
    
    faces = []
    labels = []

    label_map = {}

    current_label = 0 
    
    if len(faces) == 0:
        print("No face images found. Training cannot continue.")
        return

    for student_id in os.listdir(dataset_dir):
        student_path = os.path.join(dataset_dir, student_id)
        
        if not os.path.isdir(student_path): 
            continue 
        
        current_label += 1 
        label_map[current_label] = student_id 
        
        for image_name in os.listdir(student_path):
            image_path = os.path.join(student_path, image_name)
            image = cv.imread(image_path, cv.IMREAD_GRAYSCALE)
            
            if image is None:
                print(f"Could not read image: {image_path}")
                continue 
            
            faces.append(image)
            labels.append(current_label)
            
    labels = np.array(labels, dtype=np.int32)

    # reate the LBPH face recognizer
    recognizer = cv.face.LBPHFaceRecognizer_create(radius =1, 
                                                neighbors = 8,
                                                grid_x = 8,
                                                grid_y = 8)

    # Train recognizer 
    recognizer.train(faces, labels)
    recognizer.write(os.path.join(MODEL_DIR, "trainer.yml"))
        
    np.save(os.path.join(MODEL_DIR, "Label_map.npy"), label_map)

    print("Training completed")
    print(f"Number of face images: {len(faces)}")
    print(f"Number of students: {len(label_map)}")



        