# Open questions and next steps

What is left to do, to measure and to ask. Last updated in December 2026.

## Spring list

Mostly the internet side, in this order, from [paper 3](papers/paper3-project-documentation.pdf). The [wake circuit](../src/wake-circuit/README.md#open-points) has its own list.

1. Keep each camera's MAC address (the hardware address of its WiFi) registered with UConn. A registration ends after a year.
2. Run the relay for several hours. The longest run so far was about an hour.
3. Measure how long a full day of video takes to upload.
4. Upload to an account that the lab can open. So far it was a student's own account.
5. Test a router at each site that joins UConn's WiFi and serves every camera there.
6. Test [LoRa](lora.md) for short status messages. The script and the test plan are ready.
7. Where a site has no network, let its cameras send their video to one Pi, so that one memory card holds everything for a visit.
8. Measure how long a battery lasts, once the [wake circuit](../src/wake-circuit/) runs on a board.
9. Replace ntfy.sh with a command channel that only the team can use.

## Goal 2: find the flies

Our team has not started on this [goal of the lab](../reference/Project_Outline.md).

- **What the lab has:** a YOLO model with one class, "fly", trained on UConn's computing cluster ([how](../reference/Inanoglu_YOLO_Object_Detection.md)). It is slow and finds flies where there are none. Another kind of model is fine too.
- **Why it may be slow:** it is the largest of the five sizes of YOLO26. The smallest is about 23 times faster on a normal processor, but finds less ([the maker's numbers](https://docs.ultralytics.com/models/yolo26/)). The training asks the cluster for one processor core and no graphics card. And the videos may have many more pictures than planned ([why](sila-code-review.md#what-we-found)).
- **What is hard:** a fly is only about 30 pixels long and 15 wide in the 640x480 video (measured in three pictures of a clip from the lab).
- **The plan on the team's slides:** a small YOLOv5 model on the Pi, started by motion or only in the daytime.
- **To decide first:** on the Pi, or on a lab computer after the upload? The Pi has only 512 MB of memory, and every program costs battery. A lab computer can run a bigger model, but then all of the video has to be uploaded.
- **A simple first step:** a motion filter, such as DVR-Scan in the [PICT guide](https://doi.org/10.1111/2041-210X.13618).

## Before the cameras go out

- **Join the parts.** A camera's day should run by itself: wake up, record files of 1 hour, upload, set the alarm, shut down. So far each part runs alone, and no program joins them. An idea from October, never tried on a Pi: turn WiFi on only to upload, every 4 hours, with a random delay so that 50 cameras do not upload at once.
- **Change the shared login password, and give each Pi's hotspot a password** ([commands](runbook.md#4-give-the-pi-its-own-hotspot)). A camera in the field holds the sign-in for the upload account, and it is registered with UConn under a person's name.
- **Test every power bank for auto-off** ([steps](runbook.md#power-bank-auto-off)). If a bank turns itself off while the Pi sleeps, nothing can wake the Pi. The lab's bank may do that: "Auto Shut-Off" is one of its [listed features](https://thereviewrewind.com/soaraise-solar-power-bank-48000mah-review) (SOARAISE HI-S029, sold as 48,000 mAh). A bank whose output stays on, by its maker's word: the [Voltaic V50](https://voltaicsystems.com/v50/) ($74, not tested by us).
- **Try the relay's December fixes on a real Pi.** It now follows UConn's WiFi to another channel and comes back after an outage, but only virtual Pis have done that so far.

## Not measured yet

| What | How |
| --- | --- |
| The real size of an hour of video (450 MB is computed) | `cam-sizetest` ([steps](runbook.md#video-file-size)) |
| How long a power bank runs a camera | `runtime-log` ([steps](runbook.md#battery-runtime)) |
| WiFi at the cemetery boxes and at the Depot | `wifi-survey` ([steps](runbook.md#wifi-at-a-box)). At the Depot, start with boxes 11 and 87 (2025), 42, 48 and 62 (2022) and 85 (2023). Every other box there is within 370 m of one of them (computed) |
| Upload speed with several cameras at once | `uploadtest` ([steps](runbook.md#upload-speed)) |
| Current of the Pi while idle, recording and uploading | A USB power meter |
| How far two LoRa boards reach between boxes | `loralink` ([test plan](lora.md#test-plan)) |

## Numbers missing from this repo

These ran on real Pis. If somebody has notes or pictures, they belong in the [results](results/).

- **The relay between boxes 3 and 20:** the day, the speed and the signal.
- **The video upload to OneDrive:** the day, the size of the file and how long it took.
- **The live demo on December 17:** the speeds that were shown.
- **One Pi's hotspot in late November:** how far it reached.
- **The wake circuit's parts on a real Pi:** the days of the [tests](../src/wake-circuit/README.md#what-was-checked), and whether the real chip copied the Pi's signal.
- **The speeds of October 29:** they look like link rates. The original file is on camera14 ([why](results/2026-10-29-uconn-guest-speed.md)).

## Questions for UConn ITS

1. Is UCONN-GUEST the right network for 50 cameras that nobody watches? Is there a limit for each NetID, and should the lab own the registrations?
2. UConn removes devices that are offline for more than 30 days. Can the cameras be exempt?
3. Does UCONN-GUEST allow outgoing SSH and SFTP? Is there a limit on speed or time?
4. May each camera run its own small hotspot on campus for field work?
5. Are there outdoor access points at the Depot, Spring Valley Farm or Farrell Fields, or new ones near Science 1 since the 2024 map?
6. Can rclone sign in to a UConn OneDrive account, or does an administrator have to approve it?
7. What came of the separate ticket about the Pi's IP address and SSH?
8. Which rules apply to a LoRaWAN gateway or a radio bridge on a building, and who approves the mounting?

## Questions for Sila

1. Should the cameras record all the time, or only at the hours when flies are active? The first goal asks for continuous video, but a camera that is off saves battery.
2. Is there an infrared lamp in the boxes? Without one, night video is black, and nothing is lost if the camera is off at night. The clip of a fly laying eggs, stamped 2:01 AM, was [probably filmed by day](sila-code-review.md#what-we-found).
3. Which boxes get the 50 cameras in April, and how high off the ground are they?
4. Which account should the videos go to?
5. How often is the video collected, and how big are the memory cards?
6. What happens when a camera "glitches"? The outline says that it happens quite a bit, and we have not looked into it.
7. Which script do the cameras run? The guide starts `recordingScript.py`, but the service file starts `lowFrameTest.py`, which we do not have.
8. Which phone carrier has signal at the sites?

The questions about the wake circuit are on [its own page](../src/wake-circuit/README.md#open-points).
