import atexit
import threading
import time
from typing import Generator, Optional

import cv2
from flask import Flask, Response, jsonify, render_template, request
from ultralytics import YOLO


app = Flask(__name__)


# Global state for camera and streaming
camera_lock = threading.Lock()
camera: Optional[cv2.VideoCapture] = None
streaming_enabled = False

# Detection settings (can be adjusted via query params later)
DEFAULT_CONFIDENCE = 0.5
DEFAULT_IMG_SIZE = 640


def get_camera() -> cv2.VideoCapture:
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            # 0 is the default webcam index; adjust if you have multiple cameras
            cam = cv2.VideoCapture(0)
            # Try common macOS settings; these may be ignored depending on driver
            cam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            camera = cam
        return camera


def release_camera() -> None:
    global camera
    with camera_lock:
        if camera is not None:
            try:
                camera.release()
            except Exception:
                pass
            finally:
                camera = None


# Load YOLO model (downloads weights automatically if not present)
# You can place a local weights file at ./models/yolov8n.pt and switch the path below
MODEL_PATH = "yolov8n.pt"
model = YOLO(MODEL_PATH)


def generate_frames(confidence: float = DEFAULT_CONFIDENCE, imgsz: int = DEFAULT_IMG_SIZE) -> Generator[bytes, None, None]:
    global streaming_enabled
    last_frame_time = 0.0
    min_interval_sec = 0.0  # throttle if needed; set to e.g., 0.01 for ~100 FPS cap

    while streaming_enabled:
        cam = get_camera()
        success, frame = cam.read()
        if not success:
            # brief sleep to avoid tight loop if camera read fails
            time.sleep(0.05)
            continue

        # Inference
        results = model(frame, conf=confidence, imgsz=imgsz)
        annotated = results[0].plot()

        # Encode JPEG
        ret, buffer = cv2.imencode('.jpg', annotated)
        if not ret:
            continue
        jpg_bytes = buffer.tobytes()

        # Yield multipart frame
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + jpg_bytes + b"\r\n")

        # Optional FPS throttle
        now = time.time()
        elapsed = now - last_frame_time
        if elapsed < min_interval_sec:
            time.sleep(min_interval_sec - elapsed)
        last_frame_time = now


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/start', methods=['POST'])
def start_stream():
    global streaming_enabled
    streaming_enabled = True
    # touch camera early to surface errors sooner
    _ = get_camera()
    return jsonify({"ok": True, "streaming": streaming_enabled})


@app.route('/stop', methods=['POST'])
def stop_stream():
    global streaming_enabled
    streaming_enabled = False
    # Give the generator loop a moment to exit, then release camera
    threading.Thread(target=_delayed_release, daemon=True).start()
    return jsonify({"ok": True, "streaming": streaming_enabled})


def _delayed_release() -> None:
    # wait a bit so ongoing frame write can complete cleanly
    time.sleep(0.2)
    release_camera()


@app.route('/video_feed')
def video_feed():
    if not streaming_enabled:
        # If not streaming, return a tiny empty multipart to avoid broken image icons
        def empty_gen():
            # 1 transparent-ish black frame as placeholder
            placeholder = (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + b"" + b"\r\n")
            yield placeholder

        return Response(empty_gen(), mimetype='multipart/x-mixed-replace; boundary=frame')

    # Parse optional query params
    try:
        conf = float(request.args.get('conf', DEFAULT_CONFIDENCE))
    except Exception:
        conf = DEFAULT_CONFIDENCE
    try:
        size = int(request.args.get('imgsz', DEFAULT_IMG_SIZE))
    except Exception:
        size = DEFAULT_IMG_SIZE

    return Response(generate_frames(confidence=conf, imgsz=size),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/health')
def health():
    ok = True
    try:
        _ = model.names  # touch model
    except Exception:
        ok = False
    return jsonify({"ok": ok, "streaming": streaming_enabled})


@atexit.register
def _cleanup() -> None:
    # Ensure camera is released on process exit
    release_camera()


if __name__ == '__main__':
    # For local dev only. In production, use a proper WSGI server.
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)