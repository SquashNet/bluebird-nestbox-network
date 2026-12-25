# Dec 16, 2026: camera14's camera

**Question:** Does the camera on camera14 work?

**Answer:** Not yet. An update fixed the camera software, and camera14 lists the camera now, but **no picture arrives**. The cable, its connector or the camera is the likely cause.

## Setup

| Where | Pi | Network |
| --- | --- | --- |
| Not noted | camera14, Raspberry Pi OS Lite (32-bit), with a camera on a ribbon cable | Not part of the test |

## Results

| Try | What `rpicam-hello` did |
| --- | --- |
| 1. With the cable firmly in | Found no camera |
| 2. About 1.5 minutes after a restart | Found the camera, then stopped: the camera programs and the camera library did not match |
| 3. After updating only the camera packages | Listed the camera, then waited for pictures: `Camera frontend has timed out!` |

## What it means

- **Check the hardware next.** Push the cable in again at both ends, then try another cable, then another camera ([runbook](../runbook.md#if-something-goes-wrong)).
- **It is a [Camera Module 3](https://www.raspberrypi.com/products/camera-module-3/) NoIR Wide.** It sees infrared light and has a 120 degree view.
- **Why the first try found nothing is unknown.** The settings file had automatic detection on.
- **Two things from other Pis that day:** camera10's login over the network (SSH) accepted only a key and no password. On another Pi the camera was busy, because another program was using it. Fixes for both are in the [runbook](../runbook.md#if-something-goes-wrong).

<details>
<summary><b>Raw output</b></summary>

**Try 1:** `dmesg` had no line about a camera. `/boot/firmware/config.txt` had `camera_auto_detect=1`.

**Try 2**, with rpicam-apps v1.13.0 and libcamera v0.7.2+rpt20261009:

```text
INFO Camera camera_manager.cpp:223 Adding camera '/base/soc/i2c0mux/i2c@1/imx708@1a' for pipeline handler rpi/vc4
rpicam-hello: symbol lookup error: /lib/arm-linux-gnueabihf/librpicam_app.so.1: undefined symbol: _ZN9libcamera6Camera21generateConfigurationENS_4SpanIKNS_10StreamRoleELj4294967295EEE
```

**Try 3**, with rpicam-apps v1.15.0, libcamera v0.8.0+rpt20261104 and kernel 6.18.65+rpt-rpi-v7:

- `--list-cameras` showed `imx708_wide_noir [4608x2592 10-bit RGGB]` with three modes: 1536x864 at 120.13 fps, 2304x1296 at 56.03 fps and 4608x2592 at 14.35 fps.
- `--nopreview -t 5000` repeated this every second:

```text
Dequeue timer of 1000000.00us has expired!
Camera frontend has timed out!
Please check that your camera sensor connector is attached securely.
Alternatively, try another cable and/or sensor.
Device timeout detected, attempting a restart!!!
```

**The busy camera on another Pi** (libcamera v0.4.0+53): `V4L2 unable to set controls`, `Pipeline handler in use by another process`. The lab's recording service is probably the other program.

</details>
