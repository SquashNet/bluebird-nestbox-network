# Nov 11, 2026: commands to a Pi from another network

**Question:** UConn blocks connections to a Pi on UCONN-GUEST, its guest WiFi. Can we still check it and shut it down from somewhere else?

**Answer:** Yes. camera14 answered every command within about **1 second**, and `shutdown` turned it off.

## Setup

| Where | Devices | Network |
| --- | --- | --- |
| On campus, the same morning as [the relay test](2026-11-11-relay-uconn-guest.md) | camera14 and a laptop | camera14 on UCONN-GUEST, the laptop on UCONN-SECURE, the WiFi for students and staff |

## Results

| Command | Sent | Answer from camera14 |
| --- | --- | --- |
| `ping` | 11:12:15 | 11:12:15 `pong` |
| `status` | 11:12:24 | 11:12:25 `up 25 minutes, network UCONN-GUEST` |
| `reboot` | 11:12:34 | 11:12:34 `ignored: reboot` |
| `shutdown` | 11:12:42 | 11:12:42 `shutting down`, and its green light went off |

## What it means

- **The Pi needs no open port.** It opens a connection to ntfy.sh, a free message service, and waits there for messages to its topic, a secret name.
- **Only four commands work:** `ping`, `status`, `home` and `shutdown`. The Pi ignores the rest.
- **It is not ready for the field.** Anyone who learns the topic can send these commands, the service is not ours, and a command sent while the Pi is offline is lost.

<details>
<summary><b>Raw output</b></summary>

- camera14 ran an earlier version of [cmdlisten](../../src/cmdlisten), started at 11:10:35. It left its hotspot for UCONN-GUEST and reported `connected` at 11:11:01, about 26 seconds later.
- The laptop sent `curl.exe -d COMMAND https://ntfy.sh/TOPIC` and read the answers with `curl.exe -s "https://ntfy.sh/TOPIC-reply/raw?since=10m"`. The topic is left out on purpose.
- The sending times come from ntfy's server. The answer times come from camera14's clock, which it had set over the internet.

</details>
