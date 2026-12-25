# Nov 11, 2026: the relay on UConn's guest WiFi

**Question:** Does the relay work on UConn's network, and how much speed is left for the camera?

**Answer:** It works. camera11 got **7.6 Mbit/s down and 14.2 up** through camera14, about half of what camera14 had itself.

## Setup

| Where | Pis | Network |
| --- | --- | --- |
| Outside, at the Science 1 boxes | camera14 is the relay, camera11 is the camera | camera14 joins UCONN-GUEST and shares it as `nestrelay`, both on channel 1 |

## Results

| | camera14, directly | camera11, through the relay |
| --- | --- | --- |
| Reached the internet | Yes | **Yes** |
| Download | 14.6 Mbit/s | **7.6 Mbit/s** (52%) |
| Upload | 25.4 Mbit/s | **14.2 Mbit/s** (56%) |
| Delay | 10.8 ms | 13.6 ms |
| Signal | -63 dBm from UConn | -52 dBm from the relay |

dBm is the strength of the signal. Closer to 0 is stronger.

## What it means

- **Half the speed is what we expected.** The relay has one radio, so every byte goes through the air twice on the same channel.
- **It is enough for the video.** At 14.2 Mbit/s, an hour of video (450 MB) uploads in about 4.2 minutes and a day (7 GB) in about 65 minutes. These four numbers are computed.
- **Expect less at box 3.** Its signal from UConn was -83 dBm [on Oct 29](2026-10-29-uconn-guest-speed.md), and here it was about -64.
- **The real case came later.** Here both Pis could probably hear UConn's WiFi. The relay then also ran between boxes 3 and 20, about 150 feet (46 m) apart, but no speed was noted.

<details>
<summary><b>Raw output</b></summary>

camera14's log:

```text
2026-11-10 23:50:54 Start: uplink UCONN-GUEST, relay network nestrelay
2026-11-10 23:50:55 Joining UCONN-GUEST (try 1)
2026-11-10 23:51:02 Uplink UCONN-GUEST joined on channel 1, address <private 10.x address>/19
2026-11-10 23:51:05 Warning: the uplink dropped after the relay network started
2026-11-10 23:51:09 Relay up: nestrelay on channel 1 at 192.168.77.1, uplink UCONN-GUEST, internet check HTTP 204
```

- **Time:** it started at about 10:48 in the morning. The log shows the evening before, because camera14 had no internet yet to set its clock.
- **Place:** which box each Pi stood at was not noted.
- **`nestrelay status`:** UConn's access point AP-1 on channel 1 (2412 MHz) at -64 dBm, link rate 72.2 Mbit/s. Two devices on the relay, the laptop and camera11, at 72.2 and 65.0 Mbit/s. After the tests: 58 MB sent, 44 MB received.
- **Speeds:** `sudo speedcheck here` on each Pi, one after the other. Both ended with `ok`.
- **The drop at the start** lasted about 4 seconds. After `Relay up`, camera14 stayed on the same access point and channel.
- **Upload was faster than download** on both Pis. We don't know why.

</details>
