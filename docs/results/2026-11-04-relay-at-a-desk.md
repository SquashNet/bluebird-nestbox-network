# Nov 4 and 10, 2026: two Pis on a desk, connected by the relay

**Question:** Can camera11 join the network that camera14 runs, and how fast is the link at its best?

**Answer:** Yes, after one fix. The relay offered WPA2 and WPA3, two kinds of WiFi security, and camera11 could not join. With WPA2 only, it sent **34.2 Mbit/s** to camera14 and lost no pings.

## Setup

| Where | Pis | Network |
| --- | --- | --- |
| A desk, about 1 m apart | camera14 is the relay, camera11 is the camera | Only the relay's own WiFi, `nestrelay`, on channel 6. No internet |

## Results

| | WPA2 and WPA3 | WPA2 only |
| --- | --- | --- |
| Tried on | Nov 4 and Nov 10 | Nov 10 |
| camera11 joined | **No** | **Yes** |
| Signal at camera11 | 100 of 100 | -25 dBm |
| camera11 to camera14 | | **34.2 Mbit/s** |
| Pings | | 0% lost, 2 ms |

dBm is the strength of the signal. Closer to 0 is stronger.

## What it means

- **The relay must offer WPA2 only.** NetworkManager, the program that runs the Pi's networks, adds WPA3 unless "protected management frames" (PMF) are off. `nestrelay` now turns them off at every start.
- **The error message was misleading.** It asked for a password, but the password was right.
- **34.2 Mbit/s is about half of the link rate** (72.2 Mbit/s), which is normal for WiFi. An hour of video (450 MB, computed) would take about 105 seconds.
- **It gets slower with distance:** 21.6 Mbit/s at [50 feet](2026-11-10-relay-distance.md).

<details>
<summary><b>Raw output</b></summary>

**While it failed**

- camera14, `sudo nestrelay start none 'RELAY-PASSWORD'`: `Relay up: nestrelay on channel 6 at 192.168.77.1, no uplink (local network only)`
- camera14, `sudo nestrelay spot all desk-1m`: `No camera Pi has checked in during the last 30 s`
- camera11 saw `nestrelay` with the security `WPA2 WPA3`, and all 3 tries ended in `Error: Connection activation failed: Secrets were required, but not provided`.
- A laptop could join, but dropped off and came back every 15 to 20 seconds. camera14's WiFi log shows no attempt from camera11 and no wrong password.

**After `wifi-sec.pmf disable` on both Pis**

| Check | Result |
| --- | --- |
| `nestrelay spot`, 30 seconds | Signal -25 dBm (-27 to -23), linked 100% of the time, link rate 72.2 Mbit/s, 0% of pings lost, median 2 ms |
| `nestrelay spot`, 5 seconds of data | 34.2 Mbit/s |
| `ping -c 10 192.168.77.1` on camera11 | 10 of 10 answered, 1.71 to 2.08 ms (average 1.87) |
| `ip addr`, `ip route` on camera11 | 192.168.77.70/24 from the relay, 2832 of 3600 seconds left; everything leaves through 192.168.77.1 |
| `nestrelay status` on camera14 | Channel 6 (2437 MHz), 20 MHz wide. 2 devices: the laptop (link rate 65.0 Mbit/s) and camera11 (72.2 Mbit/s) |
| SSH from the laptop to camera11 | Logged in |

- **Versions:** camera14 has kernel 6.18.50. camera11 has kernel 6.18.29 and NetworkManager 1.52.1, and still called itself `raspberrypi11`.
- **Clocks:** camera14's log reads Oct 29 (16:43 at the first start), because a Pi without internet does not know the time.

</details>
