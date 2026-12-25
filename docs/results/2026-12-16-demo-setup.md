# Dec 16, 2026: setting up both Pis for the demo

**Question:** Do both Pis install from their memory cards, and does camera10's camera work?

**Answer:** Yes. Both installed, and camera10 recorded **a 3 second clip and a photo**. The relay could not start that evening, because UConn's guest WiFi, UCONN-GUEST, was out of range.

## Setup

| Where | Pis | Network |
| --- | --- | --- |
| Out of range of UCONN-GUEST | camera11 is the relay, camera10 is the camera | Each Pi's own hotspot |

## Results

| Check | Result |
| --- | --- |
| Install on camera10 and camera11 | Worked, every line OK |
| camera10's camera | Works |
| Dropbox on camera10 | Signed in. Nothing was uploaded yet |
| Can camera11's radio relay? | Yes, the same answer as [camera14's](2026-11-04-one-radio-two-networks.md) |
| The relay after a restart | Started by itself, did not find UCONN-GUEST, and gave up after 3 tries (about 2 minutes) |

## What it means

- **A relay that cannot start stays reachable.** camera11 went back to its own hotspot by itself.
- **The relay and the upload were not tested that evening.** Both worked in the [live demo](../final-demo.md) the next day.

<details>
<summary><b>Raw output</b></summary>

**camera10**

- It had no hotspot of its own, so `rpi10` was made first.
- `install.sh camera`: rclone v1.76.1 installed from the card (`rclone-current-linux-arm-v7.deb`), `autorecord.service` turned off, `camera found: imx708_wide_noir [4608x2592 10-bit RGGB]`.
- The first run ended with `no rclone remote 'dropbox'`. After the Dropbox sign-in on the laptop, `rclone.conf` went onto the card, and the second run was all OK.
- `final-demo camera`: `the camera works`, with two files in `~/nestbox-demo`.

**camera11**

- `install.sh relay`: all OK. The older `relayprobe` and `speedcheck` were kept as `*.before-demo`.
- The relay's log after the restart: `Joining UCONN-GUEST` (tries 1 to 3, about 36 seconds apart), `Could not join UCONN-GUEST`, `Going back to rpi11`.

</details>
