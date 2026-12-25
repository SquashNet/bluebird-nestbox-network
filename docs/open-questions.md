# Open questions and next steps

Three things matter most before the cameras go out in April 2027: a power bank that stays on, the whole wake circuit on a real Pi, and one program for the whole day. Below is everything that is left to do, to measure and to ask, as of December 2026.

## Before the cameras go out

- **Join the parts.** A camera's day should run by itself: wake up, record files of 1 hour, upload, set the alarm, shut down. So far each part runs alone. An idea from October, not tried: turn WiFi on only for the upload, every 4 hours, with a random delay so that 50 cameras do not upload at once.
- **Change the shared login password, and give each Pi's hotspot a password** ([commands](runbook.md#5-give-the-pi-its-own-hotspot)). A camera in the field holds the sign-in for the upload account, and it is registered with UConn under a person's name.
- **Test every power bank for auto-off** ([steps](field-tests.md#power-bank-auto-off)). If a bank turns itself off while the Pi sleeps, nothing can wake the Pi. The lab's bank, a SOARAISE HI-S029 sold as 48,000 mAh, may do that: "Auto Shut-Off" is one of its [listed features](https://thereviewrewind.com/soaraise-solar-power-bank-48000mah-review). The [Voltaic V50](https://voltaicsystems.com/v50/) ($74) stays on, by its maker's word. We have not tested it.
- **Try the relay's December fixes on a real Pi.** It now follows UConn's WiFi to another channel and comes back after an outage, but only virtual Pis have done that.

## Spring list

Mostly the internet side, in this order, from [paper 3](papers/paper3-project-documentation.pdf). The wake circuit has [its own list](../src/wake-circuit/README.md#open-points).

1. Keep each camera's MAC address (the hardware address of its WiFi) registered with UConn. It ends after a year.
2. Run the relay for several hours. The longest run so far was about an hour.
3. Measure how long a full day of video takes to upload.
4. Upload to an account that the lab can open. So far it was a student's own.
5. Test a router at each site that joins UConn's WiFi and serves every camera there.
6. Test [LoRa](lora.md) for short status messages. The script and the test plan are ready.
7. Where a site has no network, let its cameras send their video to one Pi, so that one memory card holds everything.
8. Measure how long a battery lasts with the wake circuit.
9. Replace ntfy.sh, the public message service for our [commands](get-online.md#remote-commands), with a channel that only the team can use.

## Goal 2: find the flies

Our team has not started on this [goal of the lab](../reference/Project_Outline.md).

- **What the lab has:** a YOLO model, a program that finds objects in pictures, trained to find flies ([how](../reference/Inanoglu_YOLO_Object_Detection.md)). It is slow and finds flies where there are none. Another kind of model is fine too.
- **Why it may be slow:** it is the largest of the five sizes of YOLO26. The smallest is about 13 times faster on a normal processor, but finds less ([the maker's numbers](https://docs.ultralytics.com/models/yolo26/)). The training uses one processor core and no graphics card. And the videos may have many more pictures than planned ([why](sila-code-review.md#what-we-found)).
- **The plan on the team's slides:** a small YOLOv5 model on the Pi, started by motion or only in the daytime.
- **To decide first:** on the Pi, which has little memory and power, or on a lab computer, which needs all of the video?
- **A simple first step:** a motion filter, such as DVR-Scan in the [PICT guide](https://doi.org/10.1111/2041-210X.13618).

## Not measured yet

| What | How |
| --- | --- |
| The real size of an hour of video (450 MB is computed) | [cam-sizetest](field-tests.md#video-file-size) |
| How long a power bank runs a camera | [runtime-log](field-tests.md#battery-runtime) |
| Upload speed with several cameras at once | [uploadtest](field-tests.md#upload-speed) |
| How far two LoRa boards reach between boxes | [loralink](lora.md#test-plan) |
| Current of the Pi while idle, recording and uploading | A USB power meter |
| WiFi at the cemetery boxes and at the Depot, a second campus | [wifi-survey](field-tests.md#wifi-at-a-box). At the Depot, start with boxes 11 and 87 (2025), 42, 48 and 62 (2022) and 85 (2023). Every other box there is within 370 m of one of them (computed) |

## Numbers missing from this repo

These ran on real Pis. If somebody has notes or pictures, they belong in the [results](results/).

- **The relay between boxes 3 and 20:** the day, the speed and the signal.
- **The video upload to OneDrive:** the day, the size of the file and the time it took.
- **The live demo on December 17:** the speeds that were shown.
- **One Pi's hotspot in late November:** how far it reached.
- **The wake circuit's parts:** the days of the [tests](../src/wake-circuit/README.md#what-was-checked), and whether the real chip copied the Pi's signal.
- **The speeds of October 29:** they look like link rates, the top speed of the radio link and not of the internet. The original file is on camera14 ([why](results/2026-10-29-uconn-guest-speed.md)).

## Questions for UConn's IT department (ITS)

1. Is UCONN-GUEST, the WiFi for guests, right for 50 cameras that nobody watches? Is there a limit for each person, and should the lab own the registrations?
2. UConn removes devices that are offline for more than 30 days. Can the cameras be exempt?
3. Does UCONN-GUEST allow a login (SSH) and a file copy (SFTP) to our own server? Is there a limit on speed or time?
4. May each camera run its own small hotspot on campus for field work?
5. Are there outdoor access points at the Depot, Spring Valley Farm or Farrell Fields, or new ones near the building Science 1 since the 2024 map?
6. Can rclone, our upload program, sign in to a UConn OneDrive account, or does an administrator have to approve it?
7. What came of the separate ticket about the Pi's IP address and SSH?
8. Which rules apply to a radio bridge or a LoRa gateway (a receiver) on a building, and who approves it?

## Questions for Sila

1. Should the cameras record all the time, or only when flies are active? The first goal asks for continuous video, but a camera that is off saves battery. An older field report says that blowfly larvae are active at night ([PDF](https://sora.unm.edu/sites/default/files/journals/jfo/v032n02/p0091-p0094.pdf)).
2. Is there an infrared lamp in the boxes? Without one, night video is black, and nothing is lost if the camera is off at night.
3. Which boxes get the 50 cameras in April, and how high off the ground are they?
4. Which account should the videos go to?
5. How often is the video collected, and how big are the memory cards?
6. What happens when a camera "glitches"? The outline says that it happens quite a bit.
7. Which script do the cameras run? The guide starts `recordingScript.py`, but the service file starts `lowFrameTest.py`, which we do not have.
8. Which phone carrier has signal at the sites?
