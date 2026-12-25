# Review of the lab's recording code

What Sila Inanoglu's recording scripts and timers do, compared with what the lab's guide says they should do. The files themselves are unchanged, in [reference](../reference/). Koray Kavgaci read the code on October 6 and November 3, 2026. Nothing was run, so the notes marked "uncertain" need a Pi to confirm.

## How the lab's cameras work

- **System:** Raspberry Pi OS with a desktop, 32-bit. Each card starts its own hotspot for setup.
- **Recording:** `recordingScript.py` records 640x480 H.264 video at 1,000,000 bits per second, with the time printed on every picture, in files of 1 hour. It makes a new `session_N` folder at each start and stops when less than 100 MB is free.
- **Start:** `autorecord.service` starts the recording at power on.
- **Night:** `stop.timer` stops the recording at 20:30, and `restart.timer` restarts the Pi at 05:00.
- **Finding flies:** a YOLO model, trained on UConn's computing cluster with one class, "fly".

## What we found

1. **The setting for 2 pictures a second does nothing.** The script sets `fps = 2` but never gives it to the camera, so Picamera2 uses its default of 30. The fix is `controls={"FrameRate": 2}` in the video configuration. (Checked in the Picamera2 0.3.37 source.)
2. **The timers need the right time.** They fire at a clock time, and a Pi has no clock battery, so without WiFi they fire at the wrong time after a power loss. This is why the night stop only works on WiFi. A clock chip fixes it, and the [wake circuit](../src/wake-circuit/) has one.
3. **The night stop saves little power.** It only stops the recording. The Pi stays on until 05:00.
4. **Two gaps in the guide.** The folder is `/etc/systemd/system/`, not `/etc/systemctl/system/`, and the `sudo systemctl enable` steps are missing.
5. **The service starts another script.** `autorecord.service` runs `/home/camera11/lowFrameTest.py`, which is not in the files we were given.
6. **Is there activity at night?** A clip of a fly laying eggs is stamped 02:01. Either flies come at night, and a night stop would miss them, or the clock was wrong.

Smaller notes:

- The last file of each day is probably cut off (uncertain). At 20:30 the system ends the script with a signal that it does not catch, so its cleanup does not run. The video should still play up to the cut.
- The camera is configured twice, and only the second time counts. This is harmless.
- File names and folders use the Pi's clock, so after a power loss they carry the wrong date.
- The script needs OpenCV, only to print the time on the pictures. Our Pis don't have it installed.
- All paths are fixed to camera 11, so each camera needs its own copy of the script.
- The guide says the Zero 2 W can only run a 32-bit system. It can run 64-bit too; we use 32-bit because the lab's cameras do.

The questions that are left are in [open-questions.md](open-questions.md#questions-for-sila-inanoglu).
