import face_recognition
import cv2
import os
from PIL import Image
import numpy as np

known_face_encodings = []
known_face_names = []

def load_known_faces():
    """Load all known faces from the 'known_faces' folder."""
    global known_face_encodings, known_face_names
    path = "known_faces"
    if not os.path.exists(path):
        os.makedirs(path)

    known_face_encodings = []
    known_face_names = []

    for filename in os.listdir(path):
        if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
            print(f"[INFO] Skipping unsupported file: {filename}")
            continue

        image_path = os.path.join(path, filename)
        try:
            with Image.open(image_path) as pil_image:
                rgb_image = pil_image.convert("RGB")
            image = np.array(rgb_image)
        except Exception as err:
            print(f"[WARNING] Failed to load {filename}: {err}")
            continue

        if image.dtype != np.uint8:
            image = image.astype(np.uint8)

        try:
            encodings = face_recognition.face_encodings(image)
        except Exception as err:
            print(f"[WARNING] Failed to encode face in {filename}: {err}")
            continue

        if len(encodings) == 0:
            print(f"[WARNING] No faces found in {filename}, skipping.")
            continue

        known_face_encodings.append(encodings[0])
        known_face_names.append(os.path.splitext(filename)[0])

    print("[INFO] ✅ Loaded known faces:", known_face_names)

def recognize_faces(frame):
    """Recognize faces in the given frame and return annotated frame + detected names."""
    try:
        # Ensure frame is valid and convert to RGB
        if frame is None or frame.size == 0:
            return frame, []
        
        # Convert BGR to RGB and ensure uint8 format
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Ensure the frame is uint8 (8-bit)
        if rgb_frame.dtype != np.uint8:
            rgb_frame = rgb_frame.astype(np.uint8)
        
        # Ensure it's 3-channel RGB (not grayscale)
        if len(rgb_frame.shape) == 2:
            rgb_frame = cv2.cvtColor(rgb_frame, cv2.COLOR_GRAY2RGB)
        elif rgb_frame.shape[2] != 3:
            # If not 3 channels, convert to RGB
            rgb_frame = cv2.cvtColor(rgb_frame, cv2.COLOR_BGRA2RGB) if rgb_frame.shape[2] == 4 else rgb_frame[:,:,:3]
        
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
    except Exception as e:
        print(f"[WARNING] Face recognition error: {e}")
        return frame, []

    names = []
    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
        matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
        name = "Unknown"

        if True in matches:
            first_match_index = matches.index(True)
            name = known_face_names[first_match_index]

        names.append(name)
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    return frame, names

# Load known faces on import
load_known_faces()
