# The lab's camera setup, and a review of its code

Sila I.'s cameras already record all day, but without internet: people change the batteries and copy the video by hand. In the code we found five things to know. The two biggest: the setting for 2 pictures a second does nothing, and the night stop needs a clock that the Pi does not have. The files are in [reference](../reference/). On December 25, 2026, they were still the same in the lab's shared folder.

## The lab's setup today

| Part | How it works |
| --- | --- |
| Camera | A Raspberry Pi Zero 2 W with a [Camera Module 3](https://www.raspberrypi.com/products/camera-module-3/) NoIR Wide, which also sees infrared light (seen on camera10 and camera14) |
| System | Raspberry Pi OS with a desktop, 32-bit. Most cameras have the older version, called "Legacy" |
| Recording | `autorecord.service` starts `recordingScript.py` at power on. It records 640x480 video at 1,000,000 bits per second, compressed as H.264, in files of 1 hour, with the time printed on every picture. Every start makes a new `session_N` folder. It stops when less than 100 MB is free |
| Night | `stop.timer` stops the recording at 20:30, and `restart.timer` restarts the Pi at 05:00 |
| Power | A solar power bank lasts 2 to 3 days. It lasted 3 with the night stop and a lot of sun |
| Video | It stays on the memory card, and somebody copies it to an external drive |
| Access | Each camera has its own hotspot, `rpi#`, with no internet. A laptop next to the box connects with the app RaspController |
| Clock | Set over WiFi, from the hotspot of a phone or a laptop |
| Finding flies | A YOLO model, a program that finds objects in pictures. It knows one object, "fly", and was trained on UConn's computing cluster |

What our team adds to this is on the [front page](../README.md#what-works).

## What we found

Koray K. read the code on October 6 and November 3, 2026. Nothing was run on a Pi, so the notes marked "uncertain" need one to confirm.

1. **The setting for 2 pictures a second does nothing.** The script sets `fps = 2` but never gives it to the camera, so Picamera2, the Pi's camera library, uses its default of 30. The fix is `controls={"FrameRate": 2}` in the video configuration. (Checked in the Picamera2 0.3.37 source.) So the fly detection has up to 108,000 pictures to check in an hour of video, instead of 7,200 (computed).
2. **The timers need the right time.** They fire at a clock time, and a Pi has no clock battery, so without WiFi they fire at the wrong time after a power loss. This is why the night stop only works on WiFi. A clock chip fixes it, and the [wake circuit](../src/wake-circuit/) has one.
3. **The night stop saves little power.** It only stops the recording. The Pi stays on until 05:00.
4. **Three gaps in the guide:**
   - The folder is `/etc/systemd/system/`, not `/etc/systemctl/system/`.
   - The `sudo systemctl enable` steps are missing.
   - All paths are fixed to camera 11, so each camera needs its own copy of the files. The guide marks in green what to change, but not the three log files in `/home/camera11`: one in the script and two in the service. With only the green parts changed, the script stops before it records (tried on a computer, not on a Pi).
5. **It is not clear which script the cameras run.** The guide starts `recordingScript.py`. The service file starts `/home/camera11/lowFrameTest.py`, which is not in the lab's folder.

Smaller notes:

- The last file of each day is probably cut off (uncertain). At 20:30 the system ends the script with a signal that it does not catch, so its cleanup does not run. The video should still play up to the cut.
- The camera is configured twice, and only the second time counts. This is harmless.
- File names and folders use the Pi's clock, so after a power loss they carry the wrong date.
- The script needs OpenCV, a picture library, only to print the time on the pictures. Our own scripts do without it, so only [step 4 of the runbook](runbook.md#4-let-it-record) installs it.
- The guide says the Zero 2 W can only run a 32-bit system. It can run 64-bit too; we use 32-bit because the lab's cameras do.

The questions that are left are in [open-questions.md](open-questions.md#questions-for-sila).
