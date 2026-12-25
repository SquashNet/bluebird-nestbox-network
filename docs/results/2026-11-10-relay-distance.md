# Nov 10, 2026: speed between two Pis about 50 feet apart

**Question:** How strong and how fast is the relay's WiFi at a distance?

**Answer:** At about 50 feet, camera11 sent **21.6 Mbit/s** to the relay and lost no pings. That is about a third slower than on a desk.

## Setup

| Where | Pis | Network |
| --- | --- | --- |
| Indoors, about 50 feet (15.2 m) apart, nothing in between | camera14 is the relay, camera11 is the camera | Only the relay's own WiFi, `nestrelay`. No internet |

## Results

| | Desk, 1 m | Desk, 1 m, later | About 50 feet |
| --- | --- | --- | --- |
| Signal at camera11 | -25 dBm | -20 dBm | **-49 dBm** |
| camera11 to camera14 | 34.2 Mbit/s | 30.3 Mbit/s | **21.6 Mbit/s** |
| camera14 to camera11 | not measured | not measured | **26.6 Mbit/s** |
| Lost pings | 0% | not noted | **0%** |

dBm is the strength of the signal. Closer to 0 is stronger.

## What it means

- **The link is still strong at 50 feet**, in one run indoors. The signal is 24 to 29 dB weaker than on the desk, but still very good.
- One hour of video (450 MB, computed) crosses this link in about 167 seconds. The relay then sends it on over the same channel, which takes longer.
- Don't compare the two directions closely. One was 5 seconds of data, the other a 15 second download.
- Boxes 3 and 20 are 46 m (about 150 feet) apart, three times as far. The relay worked there later, but we have no speed from that run.

<details>
<summary><b>Raw output</b></summary>

`nestrelay results` on camera14:

| Time (camera14's clock) | Label | camera11 hears the relay | Speed to the relay |
| --- | --- | --- | --- |
| 2026-10-29 18:23 | desk-1m | -25 dBm | 34.2 Mbit/s |
| 2026-11-10 22:52 | desk-1m | -20 dBm | 30.3 Mbit/s |
| 2026-11-10 23:47 | 50m | -49 dBm | 21.6 Mbit/s |

- The first row is also from Nov 10. camera14 had no internet then, so its clock was wrong ([that test](2026-11-04-relay-at-a-desk.md)). The second is probably from the phone test that evening (not certain).
- `50m` was typed by mistake. The distance was 50 feet.
- **Commands:** `sudo nestrelay start none` on camera14, `sudo relayprobe join 60` on camera11, then `sudo nestrelay spot all 50m` on camera14. The last one measures signal and pings for 30 seconds, then sends data for 5 seconds.
- **At 50 feet:** signal -51 to -48 dBm, linked 100% of the time, ping 2.1 ms, link rate 72.2 Mbit/s (the most this radio can do on a 20 MHz channel). The relay's own reading of camera11 shows `?`, because the radio does not report it while it runs a network.
- **The other direction:** camera11 downloaded a 50 MB file from camera14 (`python3 -m http.server`) and stopped after 15 seconds: HTTP 200, 49.8 MB in 15.0 s.

</details>
