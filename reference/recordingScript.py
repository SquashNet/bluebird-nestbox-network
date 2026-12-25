import os
import re
import time
import shutil
import cv2
from datetime import datetime
from picamera2 import MappedArray, Picamera2
from picamera2.encoders import H264Encoder

# Wait a few seconds to allow the system and camera to fully boot
time.sleep(10)

# Set base folder where footage is saved
base_dir = "/home/camera11/Inanoglu_CT-066-2026"
os.makedirs(base_dir, exist_ok=True)

# Set up logging
log_file = "/home/camera11/recording_log.txt"
def log(msg):
    with open(log_file, "a") as f:
        f.write(f"{datetime.now()}: {msg}\n")
    print(msg)

log("=== Booting and starting recording script ===")

# Check for /dev/video0 before proceeding
if not os.path.exists("/dev/video0"):
    log("ERROR: Camera device /dev/video0 not found. Exiting.")
    exit(1)

# Determine the next session folder
existing_folders = [f for f in os.listdir(base_dir) if os.path.isdir(os.path.join(base_dir, f))]
pattern = re.compile(r"session_(\d+)")
folder_numbers = [int(pattern.match(f).group(1)) for f in existing_folders if pattern.match(f)]
next_number = max(folder_numbers) + 1 if folder_numbers else 1

folder_name = f"session_{next_number}"
full_path = os.path.join(base_dir, folder_name)
os.makedirs(full_path, exist_ok=True)
log(f"Saving footage to new folder: {full_path}")

# Check storage space
def get_available_storage():
    total, used, free = shutil.disk_usage("/")
    return free // (1024 * 1024)  # MB

# Initialize camera
try:
    picam2 = Picamera2()
    log("Camera initialized.")
except Exception as e:
    log(f"ERROR: Camera initialization failed: {e}")
    exit(1)

# Configure camera
try:
    camera_mode = picam2.sensor_modes[0]
    picam2.configure(picam2.create_video_configuration(main={"size": camera_mode["size"]}))
    video_config = picam2.create_video_configuration(main={"size": (640, 480), "format": "YUV420"})
    picam2.configure(video_config)
    fps = 2
    bitrate = 1000000
except Exception as e:
    log(f"ERROR: Camera configuration failed: {e}")
    exit(1)

# Timestamp settings
origin = (10, 30)
font = cv2.FONT_HERSHEY_SIMPLEX
scale = 1
thickness = 2
def apply_timestamp(request):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with MappedArray(request, "main") as m:
        for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
            cv2.putText(m.array, timestamp, (origin[0] + dx, origin[1] + dy), font, scale, (255, 255, 255), thickness + 2)
        cv2.putText(m.array, timestamp, origin, font, scale, (0, 255, 255), thickness)

picam2.pre_callback = apply_timestamp
encoder = H264Encoder(bitrate)

log("Starting recording loop.")
picam2.start()

try:
    while True:
        if get_available_storage() < 100:
            log("Storage is below 100MB. Stopping recording.")
            break

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        video_filename = f"C11SD11_CT-066-2026_{timestamp}.h264"
        video_path = os.path.join(full_path, video_filename)

        try:
            log(f"Recording video: {video_filename}")
            picam2.start_recording(encoder, video_path)
            time.sleep(60 * 60)  # 60 minutes
            picam2.stop_recording()
            log(f"Stopped recording: {video_filename}")
        except Exception as e:
            log(f"ERROR: Failed to record video {video_filename}: {e}")
            try:
                picam2.stop_recording()
            except:
                pass
            continue

except KeyboardInterrupt:
    log("Recording stopped manually (KeyboardInterrupt).")

finally:
    try:
        picam2.stop_recording()
    except:
        pass
    picam2.close()
    log("Camera shutdown complete.")
