# Nov 10, 2026: internet through the relay, from a phone

**Question:** Can a Pi with no internet of its own get online through another Pi?

**Answer:** Yes. camera11 reached the internet only through camera14, at roughly **15.8 Mbit/s down and 6.0 up**.

## Setup

| Where | Pis | Network |
| --- | --- | --- |
| A desk | camera14 is the relay, camera11 is the camera | camera14 joins a phone's hotspot and shares it as `nestrelay`, both on channel 11 |

## Results

| | camera14, directly | camera11, through the relay |
| --- | --- | --- |
| Reached the internet | Yes | **Yes** |
| Download | Not measured | About **15.8 Mbit/s** |
| Upload | 31.6 Mbit/s | About **6.0 Mbit/s** |
| Delay | 21.9 ms | 33.2 ms |
| Signal | -29 dBm from the phone | -20 dBm from the relay |

dBm is the strength of the signal. Closer to 0 is stronger.

## What it means

- **One Pi can be the internet connection of another.** camera11 had no other way out.
- **The speeds through the relay are rough.** The download stopped after 15 seconds, and the upload was only 1 MB. The proper test came the next day, [on UConn's WiFi](2026-11-11-relay-uconn-guest.md).
- **The phone's connection drops when the relay's network starts.** This happened both times, and it came back by itself.
- **The speed test asked for too much.** Cloudflare's server refused to send 100 MB (error 403), but 50 MB was fine. `speedcheck` asks for 50 MB now.

<details>
<summary><b>Raw output</b></summary>

camera14's log, first run:

```text
Start: uplink netplan-wlan0-Pixel, relay network nestrelay
Joining netplan-wlan0-Pixel (try 1)
Uplink netplan-wlan0-Pixel joined on channel 11, address <private 10.x address from the phone>/24
Warning: the uplink dropped after the relay network started
Relay up: nestrelay on channel 11 at 192.168.77.1, uplink netplan-wlan0-Pixel, internet check HTTP 204
```

The answer 204 means that the internet is open. The second run, around 22:55, took about 4 minutes to start, and its first check got no answer (`000`). We don't know why.

**`nestrelay status`, first run:** phone on channel 11 (2462 MHz) at -27 dBm, link rate 72.2 Mbit/s. The laptop and camera11 were connected, each at 72.2 Mbit/s. Data over the phone: 1 MB sent, 27 MB received (28 MB in the second run).

**Requests from camera11, through the relay:**

| Request | Answer | Data |
| --- | --- | --- |
| Internet check | 204 | |
| Download 1 MB | 200 | 1,000,000 bytes |
| Download 10 MB | 200 | 10,000,000 bytes |
| Download 25 MB | 200 | 25,000,000 bytes |
| Download 50 MB | 200 | 29,704,156 bytes in 15 seconds: 15.8 Mbit/s |
| Download 100 MB | 403 | 1 byte |
| Upload 1 MB | 200 | 1,000,000 bytes at 751,292 bytes a second: 6.0 Mbit/s |

- The delays and the direct upload come from `sudo speedcheck here` on each Pi. Both downloads in it failed with the 403. Its upload through the relay failed too, and we don't know why.
- **A lost phone:** at 22:40:00, between the two runs, the relay logged `Uplink netplan-wlan0-Pixel lost for 30 s; trying to rejoin`, and at 22:40:26 `Uplink rejoin failed`.

</details>
