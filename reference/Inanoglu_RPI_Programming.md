# RPI Programming

[Some steps have gaps. They are listed in our [review](../docs/sila-code-review.md#what-we-found)]

## Protocol and directions adapted from:

- [Raspberry Pi Website](https://www.raspberrypi.com/documentation/computers/camera_software.html)
- [Jon Pienkowski](https://buymeacoffee.com/pnwcomputers/raspberry-pi-zero-2w-the-ultimate-headless-setup-guide)
- PICT_Practical_guide_v1.0.0.pdf [private link removed, but the [PICT camera guide](https://doi.org/10.1111/2041-210X.13618) is online]

**NOTE** This document is outdated because Raspberry Pi switched its camera software. It is still useful in terms of set up, but I have found that trying to set up a system timer with Cron does not work and neither does their sample code for recording videos. I thus do not use code on pages 24 - 28 of this guide, it does have useful information on how to set up the microSD card and reduce the power consumption of the camera.

## Setting up the microSD card

### Option 1 (recommended) – use RaspberryPi Imager

1. Go to <https://www.raspberrypi.com/software/> and download the RaspberryPi Imager that is compatible with your computer
2. Place the microSD card in the adaptor and plug it into your computer
3. Open RaspberryPi imager
4. Select the following:
   1. Device: Raspberry Pi Zero 2 W
   2. OS: Raspberry Pi OS (32-bit)

### Option 2 – manually configure the card and install the OS

Go to <https://www.raspberrypi.com/software/operating-systems/>

There are multiple options to choose from, but because we are using a Zero 2 W motherboard, we can only use a 32-bit OS. Most of the cameras were programmed using Legacy, the older software. In the last year, I have been using the newer OS because I have found it easier. That being said, if you find that Legacy has more perks (lower power consumption, access to older packages, etc.) feel free to experiment and let me know!

For a headless version, meaning no desktop access, download OS Lite. I have a harder time setting up the camera with the headless version, so I prefer to download the ones with desktop access.

OS Full will give you all recommended applications and software. It is definitely nice because most packages are downloaded for you, but I think that it is more power hungry (?), but again, play around with it.

## Download and install software:

1. Download the SD card formatter compatible with your computer: <https://www.sdcard.org/downloads/formatter/>
2. Plug the microSD card into the adaptor. Open the SD card formatter to format the card.
3. Download Balance Etcher, the app to flash the OS onto the microSD card: <https://etcher.balena.io/>
4. Download the 32-bit Raspberry Pi OS software: <https://www.raspberrypi.com/software/operating-systems/>
5. Open Balance Etcher and flash the software onto the microSD card

## Starting up the Raspberry Pi:

I have set up your microSD cards to each have their own hotspot. These hotspots do not have actual WiFi, but they let you connect your device to it so that you can access it through RaspController:

1. Download RaspController on your computer
2. Plug in your RPI set up and connect to its hot spot. The hotspot name will be “rpi#”, with the number being the same number as your microSD card
3. Once you are connected to your camera’s hotspot, you can go onto RaspController and press the + sign to add a device
4. Next, hit the search bar next to Host/IP Address and the only IP address that should pop up is your camera’s
5. The device name can be whatever you want, but the Username and Password must be the same as the camera’s credentials. [login details removed] Hit save to proceed.
6. When your device is in range, it will have a little green circle next to its name. Click on it to connect!
7. You should get the following screen on your computer after connecting. [picture left out] You can now remotely control the camera through your personal computer.

## Basic commands to navigate through the terminal

- `pwd` → tells you the path to your current location
- `ls` → lists out the files and folders in your current location
- `cd` → use before a path to move into a folder or location
- `cd ..` → use to go back one location
- `nano` → use to create a new written file, add .py, .txt, etc. to the end of its name depending on what you are using it for
- `sudo rm -r` → use to permanently delete and remove a file

## Commands you will regularly use…

- `sudo systemctl stop autorecord.service` → use to stop the video recording script on boot
- `rpicam-hello` → use to test that the camera is working

## Connecting to Wi-Fi

To edit connections, use the command `sudo nmtui`

- **NOTE** The camera can only connect to 2.4GHz WiFi bands

One workaround I found was to use a windows computer and make a hotspot with whatever WiFi I was connected to. I was able to directly specify 2.4GHz and set up a direct connection.

You can also use your phone’s hotspot, but please do not spend any money out of pocket on supplies or data to work through this!!

## Create the recording script itself

Green highlight = what you should change based on your path and file names

[Green in the original: `11` and `Inanoglu_CT-066-2026` in `base_dir`, `C11SD11_CT-066-2026_` in `video_filename`, and in the service below `camera11` and `recordingScript.py` in the lines `ExecStart` and `WorkingDirectory`]

<details>
<summary><b>recordingScript.py</b></summary>

```python
import os
import re
import time
import shutil
import cv2
from datetime import datetime
from picamera2 import MappedArray, Picamera2
from picamera2.encoders import H264Encoder

# Wait a few seconds to allow the system and camera to boot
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
```

</details>

## Set the autorecord service script to call on the recording script

This script will start whenever the camera is rebooted or powered up

```bash
cd /etc/systemctl/system/
sudo nano autorecord.service
```

**autorecord.service**

```ini
[Unit]
Description=Auto-start recording script

[Service]
ExecStart=/usr/bin/python3 /home/camera11/recordingScript.py
WorkingDirectory=/home/camera11
StandardOutput=append:/home/camera11/autorecord.log
StandardError=append:/home/camera11/autorecord_error.log

[Install]
WantedBy=multi-user.target
```

## Creating a timer system

Creating systemd timers: Micro-systemd-working-with-timers_en.pdf [private link removed, but SUSE's [guide to systemd timers](https://documentation.suse.com/smart/systems-management/html/systemd-working-with-timers/index.html) is online]

Create a script that will stop the autorecord.service

```bash
nano stop.service
```

**stop.service**

```ini
[Unit]
Description=stop the autorecord script

[Service]
Type=oneshot
ExecStart=/usr/bin/sudo /usr/bin/systemctl stop autorecord.service
```

Now, create a timer so that the script stopping is at sundown, or 8:30pm

**stop.timer**

```ini
[Unit]
Description=stop the autorecord script at sundown

[Timer]
OnCalendar=Mon..Sun *-*-* 20:30:00

[Install]
WantedBy=multi-user.target
```

Next, create a script that will reboot the camera, which will set up the camera to start recording again with the autorecord.service script

```bash
sudo nano restart.service
```

**restart.service**

```ini
[Unit]
Description=reboot the system

[Service]
Type=oneshot
ExecStart=/usr/bin/sudo reboot
```

Now, create a timer so that the rebooting is at sunrise, or 5:00am

```bash
sudo nano restart.timer
```

**restart.timer**

```ini
[Unit]
Description=restart the system at sunrise

[Timer]
OnCalendar=Mon..Sun *-*-* 5:00:00

[Install]
WantedBy=multi-user.target
```

Run the following command to ensure that the system scripts are correct

```bash
systemd-analyze verify /etc/systemd/system/
```

## Troubleshooting

*Permission denied when trying to transfer videos from SD card to the external hard drive*

You need to grant open access to the external drive. Run this command in the terminal:

```bash
sudo chmod -R 777 /media/$USER/DriveName
```

*Motherboard has connected to my phone through bluetooth but is not connecting to my mobile hotspot and updating the current time*

In the SSH terminal, you can run this command and manually activate a WiFi connection:

```bash
sudo nmtui
```

Last edit 30-Sep-2026

Sila Inanoglu ([personal email removed])
