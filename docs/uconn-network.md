# UConn's network: rules and coverage

A camera may use UConn's guest WiFi once it is registered, and since December 4, 2026 it may share that WiFi with another camera. But most nest boxes are out of its reach. The rules come from UConn's own pages, and from its IT department (ITS) on the support ticket that Anthony L. opened. Anthony L. also did the device registration.

## Rules that shape the design

| Rule | What it means for a camera |
| --- | --- |
| UCONN-SECURE, the WiFi for students and staff, needs a personal login (NetID). A device without one is [registered by its MAC address](https://uconn.atlassian.net/wiki/spaces/IKB/pages/10911219993), the hardware address of its WiFi, and joins UCONN-GUEST | Every camera is registered once ([steps](runbook.md#6-register-it-with-uconn)) |
| A registration ends after a year, and a device that is offline for more than 30 days can be removed | Keep a private list of the addresses, and renew them |
| [UCONN-GUEST](https://uconn.atlassian.net/wiki/spaces/IKB/pages/10726900346) is not encrypted, and FTP, an old way to copy files, is blocked | Upload over HTTPS, which is encrypted, as our program rclone does |
| Devices on UCONN-GUEST cannot reach each other | A laptop cannot call a camera, so the camera calls out ([remote commands](how-it-works.md#remote-commands)) |
| [New wireless access points need approval from ITS](https://policy.uconn.edu/2021/08/30/network-access-policy) | Our relay counts as one. **ITS approved it on December 4, 2026** |

ITS accepted the cameras because the video is not confidential. One camera may share its connection with another, because cameras outdoors are unlikely to disturb the WiFi inside the buildings. Each relay still has to be registered.

## What ITS told us

- An outdoor access point costs over $2,000, plus several hundred to over $1,000 for the cable, with a 90 day wait. It must hang on a nearby building, and trees block it.
- Indoor WiFi reaches at most 50 to 100 feet (15 to 30 m) outside a building.
- The stars and arrows on the 2024 ITS map are outdoor access points. Indoor ones are not on it.
- Most box locations have no usable WiFi today.

## Which boxes are near an outdoor access point

The lab has 109 current boxes in Storrs, and the ITS map shows 24 outdoor access points. The distances are computed from the two maps ([table and script](../data/)).

| Distance to the nearest one | Boxes | Which ones |
| --- | --- | --- |
| Under 150 m | 5 | 70 to 73 at K Lot, 108 at North Campus |
| 150 to 285 m | 10 | 19, 74, 90, 109, 111 to 116 |
| 285 m or more | 43 | Half of all boxes on the map are farther than 472 m |
| Not on the ITS map | 51 | 42 at the Depot, a second campus, and 9 elsewhere |

This only says where to measure first. Box 3 is 446 m from the nearest one and still connects. Box numbers were reused, so a box is named by its number and year, such as box 3 (2025).

## The sites

**Science 1** has boxes 3, 20 and 92, all from 2025, in a row. Box 3 is 46 m from box 20 and 42 m from box 92.

| Box | UCONN-GUEST [on Oct 29](results/2026-10-29-uconn-guest-speed.md) | To the nearest building |
| --- | --- | --- |
| 92 | Joined at -87 dBm | about 18 m |
| 3 | Joined at -83 dBm | about 18 m |
| 20 | Could not join | about 45 m |

dBm is the strength of the signal. Closer to 0 is stronger. The building is the Supplemental Utility Plant, and the distances are read from a satellite picture. They fit what ITS says about indoor WiFi, but we don't know which access point the boxes reach.

**The cemetery boxes** (108 to 112, all from 2024) are 94 to 248 m from each other. The nearest outdoor access point is at North Campus dining, 119 to 302 m away. WiFi has not been measured there.

**The Depot** has 42 boxes, about 3 km from Science 1. The ITS map does not cover it, so whether it has outdoor access points is an [open question](open-questions.md#questions-for-uconns-it-department-its).
