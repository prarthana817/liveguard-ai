import cv2
import face_recognition
import os
import threading
import numpy as np
from playsound import playsound

known_face_encodings = []
known_face_names = []
alarm_playing = False
stop_event = threading.Event()

# Load known faces
def load_known_faces():
    known_dir = "known_faces"
    for filename in os.listdir(known_dir):
        if filename.endswith(('.jpg', '.png')):
            img = face_recognition.load_image_file(os.path.join(known_dir, filename))
            enc = face_recognition.face_encodings(img)
            if len(enc) > 0:
                known_face_encodings.append(enc[0])
                known_face_names.append(os.path.splitext(filename)[0])
    print(f"[INFO] Loaded {len(known_face_names)} known faces.")


def play_alarm():
    global alarm_playing
    if not alarm_playing:
        alarm_playing = True
        threading.Thread(target=lambda: playsound("alarm.mp3")).start()


def stop_alarm():
    global alarm_playing
    alarm_playing = False


def get_frame():
    video = cv2.VideoCapture(0)
    load_known_faces()
    global stop_event

    while not stop_event.is_set():
        ret, frame = video.read()
        if not ret:
            break

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_small)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        has_unknown = False

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
            name = "Unknown"

            if True in matches:
                first_match_index = matches.index(True)
                name = known_face_names[first_match_index]
            else:
                has_unknown = True

            # Scale back up for display
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 1.0, color, 2)

        if has_unknown:
            play_alarm()
        else:
            stop_alarm()

        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    video.release()


def stop_detector():
    global stop_event
    stop_event.set()


def start_detector_thread(camera_index=0):
    global stop_event
    stop_event.clear()
    threading.Thread(target=get_frame, daemon=True).start()


def get_motion_status():
    return {"motion": True, "has_unknown": False}
