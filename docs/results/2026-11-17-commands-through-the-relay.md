# Nov 17, 2026: commands to a Pi behind the relay

**Question:** Can we control a camera whose only connection is another Pi?

**Answer:** Yes. camera11 answered commands that reached it through camera14's relay. The times were not saved.

## Setup

| Where | Devices | Network |
| --- | --- | --- |
| Not noted | camera14 is the relay, camera11 is the camera, and a laptop sends the commands | camera14 on UCONN-GUEST, UConn's guest WiFi. camera11 only on `nestrelay`, the relay's own WiFi. The laptop on another network |

## Results

| Check | Result |
| --- | --- |
| Commands reached camera11 | **Yes** |
| Its answers reached the laptop | **Yes** |
| Texts and times of the answers | Not saved |

## What it means

- **A camera at a box with no WiFi can be controlled from anywhere**, as long as a neighbor relays for it. Box 20 could work like this through box 3.
- **Two address translations (NAT) are no problem**, the relay's and UConn's. camera11 opens the connection itself, and the commands come back over it ([how it works](../how-it-works.md#remote-commands)).

<details>
<summary><b>Raw output</b></summary>

None was saved. The result is what Koray K. reported that day. The script was [cmdlisten](../../src/cmdlisten), and the steps are in the [runbook](../get-online.md#remote-commands).

</details>
