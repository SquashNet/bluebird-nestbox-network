# Open questions and next steps

What is left to do, to measure and to ask. Last updated in December 2026.

## Spring list

In this order, from the [project documentation paper](papers/paper3-project-documentation.pdf):

1. Keep each camera's MAC address (the hardware address of its WiFi) registered with UConn. A registration ends after a year.
2. Run the relay for several hours. The longest run so far was about an hour.
3. Measure how long a full day of video takes to upload.
4. Upload to an account that the lab can open. So far it was a student's own account.
5. Test a router at each site that joins UConn's WiFi and serves every camera there.
6. Test [LoRa](lora.md) for short status messages. The script and the test plan are ready.
7. Where a site has no network, let its cameras send their video to one Pi, so that one memory card holds everything for a visit.
8. Measure how long a battery lasts, once the [wake circuit](../src/wake-circuit/) runs on a board.
9. Replace ntfy.sh with a command channel that only the team can use.

## Before the cameras go out

- **Change the shared login password, and give each Pi's hotspot a password** ([commands](runbook.md#4-give-the-pi-its-own-hotspot)). A camera in the field holds the sign-in for the upload account, and it is registered with UConn under a person's name.
- **Test every power bank for auto-off.** If a bank turns itself off while the Pi sleeps, nothing can wake the Pi.
- **Try the relay's December fixes on a real Pi.** It now follows UConn's WiFi to another channel and comes back after an outage, but only virtual Pis have done that so far.

## Not measured yet

| What | How |
| --- | --- |
| The real size of an hour of video (450 MB is computed) | `cam-sizetest` ([steps](runbook.md#video-file-size)) |
| How long a power bank runs a camera | `runtime-log` ([steps](runbook.md#battery-runtime)) |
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

## Questions for Sila Inanoglu

1. Which boxes get the 50 cameras in April, and how high off the ground are they?
2. Which account should the videos go to?
3. How is the video collected today, and how big are the memory cards?
4. How big is the power bank, and does it turn itself off when the Pi draws almost nothing?
5. Can we have `lowFrameTest.py`? The cameras' start service runs it, and it is not in the files we were given ([review](sila-code-review.md)).
6. Is there infrared light in the boxes, and is night footage needed? The egg laying clip is stamped 2:01 AM: was that real, or was the clock wrong?
7. Which phone carrier has signal at the sites?

The questions about the wake circuit are on [its own page](../src/wake-circuit/README.md#open-points).
