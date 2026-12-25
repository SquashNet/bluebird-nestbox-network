# Oct 29, 2026: UConn's guest WiFi at the library and three nest boxes

**Question:** Can the nest boxes at Science 1 use UCONN-GUEST, the university's WiFi for guests and registered devices?

**Answer:** Two of the three can. Boxes 3 and 92 got online with very weak signals, **-83 and -87 dBm**. Box 20 could not join.

## Setup

| Where | Pi | Network |
| --- | --- | --- |
| A library, and boxes 92, 3 and 20 (2025) at Science 1 | camera14 | UCONN-GUEST |

## Results

| Place | Joined | Signal | Clock set over the internet |
| --- | --- | --- | --- |
| Library | Yes | -66 dBm | Yes |
| Box 92 | Yes | **-87 dBm** | Yes |
| Box 3 | Yes | **-83 dBm** | Yes |
| Box 20 | **No** | | |

dBm is the strength of the signal. Closer to 0 is stronger.

## What it means

- **A very weak signal can still carry data.** A common rule of thumb calls -80 dBm "not good" and -90 "unusable", but both boxes got online. It was one run each, so we don't know how steady the link stays.
- **Box 3 is the best relay for box 20.** Its signal was stronger than box 92's, and it is only 46 m away.
- **We don't know which access point answered.** The 2024 map from UConn's IT department (ITS) shows none near Science 1, but it leaves out the indoor ones.
- **The speeds need a check**, so they are only in the raw output.

<details>
<summary><b>Raw output</b></summary>

The table as it was written down that day. Box1 is box 92, Box2 is box 3 and Box3 is box 20.

| Place | mbps | signal | mb up | ntp time sync works? |
| --- | --- | --- | --- | --- |
| Library | 72.2 | -66 | 19.4 | Yes |
| Science 1 Box1 | 20 | -87 | 8.8 | Yes |
| Science 1 Box2 | 43.3 | -83 | 17 | Yes |
| Science 1 Box3 | join_failed | join_failed | join_failed | N/A |

**Why the speeds need a check:** we read "mbps" and "mb up" as download and upload in Mbit/s. But 72.2 and 43.3 are exact steps of the link rate, the speed between a Pi and its access point, and "mb up" may be megabytes. The file on camera14 will tell ([open questions](../open-questions.md)).

The test was an earlier version of [speedcheck](../../src/speedcheck). `join_failed` means that the Pi could not join the network, so nothing was measured.

</details>
