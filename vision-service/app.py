import cv2
import time
import os
from ultralytics import YOLO
import requests

# -----------------------------
# Configuration (env vars)
# -----------------------------
CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", "0.6"))
PERSON_FRAMES_REQUIRED = int(os.getenv("PERSON_FRAMES_REQUIRED", "5"))
COOLDOWN_SECONDS = int(os.getenv("COOLDOWN_SECONDS", "30"))
CAMERA_ID = os.getenv("CAMERA_ID", "webcam-1")
EVENT_WEBHOOK_URL = os.getenv("EVENT_WEBHOOK_URL")
WEBHOOK_ENABLED = os.getenv("WEBHOOK_ENABLED", "false").lower() == "true"
WEBHOOK_TIMEOUT = float(os.getenv("WEBHOOK_TIMEOUT", "2.0"))

# Photo capture settings
PHOTO_DIR = "/photos"
PHOTOS_PER_EVENT = int(os.getenv("PHOTOS_PER_EVENT", "3"))
PHOTO_INTERVAL = float(os.getenv("PHOTO_INTERVAL", "0.2"))

os.makedirs(PHOTO_DIR, exist_ok=True)

# -----------------------------
# Model & camera init
# -----------------------------
model = YOLO("yolov8n.pt")
try:
    model.to("cuda")
    print("Using GPU")
except:
    print("GPU not available, using CPU")

def open_camera():
    for i in range(20):
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("Camera opened successfully")
            return cap
        print("Camera not ready, retrying...")
        time.sleep(1)
    raise RuntimeError("Camera failed to open after retries")

cap = open_camera()

# -----------------------------
# State variables
# -----------------------------
person_frame_count = 0
last_event_time = 0

first_seen_time = None
last_seen_time = None
escalation_level = 1

# FPS tracking
fps_frames = 0
fps_last_time = time.time()

# -----------------------------
# Photo capture helper
# -----------------------------
def capture_photos(frame, camera_id):
    timestamp = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
    save_dir = os.path.join(PHOTO_DIR, camera_id)
    os.makedirs(save_dir, exist_ok=True)

    paths = []

    for i in range(PHOTOS_PER_EVENT):
        filename = f"{timestamp}_{i}.jpg"
        path = os.path.join(save_dir, filename)

        cv2.imwrite(path, frame)
        paths.append(path)

        time.sleep(PHOTO_INTERVAL)

    return paths

# -----------------------------
# Helper: emit event
# -----------------------------
def emit_event(confidence, photo_paths, escalation_level):
    event = {
        "event_type": "person_detected",
        "camera": CAMERA_ID,
        "confidence": round(confidence, 2),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "photos": photo_paths,
        "escalation_level": escalation_level
    }

    print(event, flush=True)

    if WEBHOOK_ENABLED and EVENT_WEBHOOK_URL:
        try:
            requests.post(
                EVENT_WEBHOOK_URL,
                json=event,
                timeout=WEBHOOK_TIMEOUT
            )
        except Exception as e:
            print(f"Webhook send failed: {e}", flush=True)

# -----------------------------
# Main loop
# -----------------------------
try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Camera read failed, retrying...", flush=True)
            cap.release()
            time.sleep(1)
            cap = cv2.VideoCapture(0)
            continue

        # FPS calculation
        fps_frames += 1
        now = time.time()
        if now - fps_last_time >= 1.0:
            print(f"FPS: {fps_frames}", flush=True)
            fps_frames = 0
            fps_last_time = now

        # Run detection
        results = model(frame, verbose=False)

        detected_person = False
        max_confidence = 0.0

        for r in results:
            for box in r.boxes:
                cls = model.names[int(box.cls)]
                conf = float(box.conf)

                if cls == "person" and conf >= CONF_THRESHOLD:
                    detected_person = True
                    max_confidence = max(max_confidence, conf)

        # Temporal consistency logic
        if detected_person:
            person_frame_count += 1

            # Escalation timing
            if first_seen_time is None:
                first_seen_time = time.time()

            last_seen_time = time.time()
            duration = last_seen_time - first_seen_time

            # Escalation thresholds
            if duration > 60:
                escalation_level = 4
            elif duration > 40:
                escalation_level = 3
            elif duration > 20:
                escalation_level = 2
            else:
                escalation_level = 1

        else:
            # Reset when person disappears
            person_frame_count = 0
            first_seen_time = None
            last_seen_time = None
            escalation_level = 1

        # Event trigger with cooldown
        if (
            detected_person
            and person_frame_count >= PERSON_FRAMES_REQUIRED
            and (time.time() - last_event_time) >= COOLDOWN_SECONDS
        ):
            photo_paths = capture_photos(frame, CAMERA_ID)
            emit_event(max_confidence, photo_paths, escalation_level)

            last_event_time = time.time()
            person_frame_count = 0

except KeyboardInterrupt:
    pass

finally:
    cap.release()