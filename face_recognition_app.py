import cv2
import face_recognition


def detect_faces(frame):
    """Detect faces in a BGR OpenCV frame and annotate the frame.

    Args:
        frame: OpenCV image in BGR color space.

    Returns:
        tuple[int, numpy.ndarray]: Number of faces detected and the annotated frame.
    """
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_frame)

    for (top, right, bottom, left) in face_locations:
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

    return len(face_locations), frame
