from flask import Flask, render_template, Response, jsonify
import cv2
import threading
import time
import numpy as np
import pygame

app = Flask(__name__)

# ---------------- GLOBALS ----------------
camera = None
camera_lock = threading.Lock()
motion_detected = False

# Initialize pygame mixer for alarm
pygame.mixer.init()
alarm_sound = "static/alarm_sounds/alert.mp3"


# ---------------- CAMERA ----------------
def start_camera():
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            camera = cv2.VideoCapture(0)
            if not camera.isOpened():
                print("[ERROR] ❌ Cannot open webcam")
            else:
                print("[INFO] ✅ Webcam started")


def stop_camera():
    global camera
    with camera_lock:
        if camera and camera.isOpened():
            camera.release()
            camera = None
            print("[INFO] 📴 Webcam stopped")


# ---------------- FRAME GENERATOR ----------------
def generate_frames():
    global motion_detected
    start_camera()
    time.sleep(1)  # give camera time to warm up

    _, prev_frame = camera.read()
    prev_frame = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
    prev_frame = cv2.GaussianBlur(prev_frame, (21, 21), 0)

    while True:
        with camera_lock:
            if camera is None or not camera.isOpened():
                break
            success, frame = camera.read()
        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        # difference
        diff = cv2.absdiff(prev_frame, gray)
        thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        motion_detected = False
        for contour in contours:
            if cv2.contourArea(contour) < 5000:
                continue
            (x, y, w, h) = cv2.boundingRect(contour)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
            motion_detected = True

        prev_frame = gray.copy()

        if motion_detected:
            cv2.putText(frame, "⚠ MOTION DETECTED", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
            # play alarm sound
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.load(alarm_sound)
                pygame.mixer.music.play()
        else:
            cv2.putText(frame, "No Motion", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)
            pygame.mixer.music.stop()

        # encode and yield frame
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


# ---------------- ROUTES ----------------
@app.route('/')
def index():
    return render_template('index.html', title="Home")


@app.route('/about')
def about():
    return render_template('about.html', title="About")


@app.route('/contact')
def contact():
    return render_template('contact.html', title="Contact")


@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/start_detection')
def start_detection():
    start_camera()
    return jsonify({"status": "started"})


@app.route('/stop_detection')
def stop_detection():
    stop_camera()
    pygame.mixer.music.stop()
    return jsonify({"status": "stopped"})


@app.route('/motion_status')
def motion_status():
    from flask import stream_with_context
    import json

    def generate():
        while True:
            status = {
                "motion": motion_detected
            }
            yield f"data: {json.dumps(status)}\n\n"
            time.sleep(1)

    return Response(stream_with_context(generate()), mimetype='text/event-stream')


# ---------------- MAIN ----------------
if __name__ == '__main__':
    print("[INFO] 🚀 Smart Alert System Running")
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True)
