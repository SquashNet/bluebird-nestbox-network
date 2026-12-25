# Test results

Every test here ran on real Raspberry Pis. To repeat them, see [relay and commands](../get-online.md) and [field tests](../field-tests.md).

| Date (2026) | Question | Answer | Details |
| --- | --- | --- | --- |
| Oct 29 | Can the nest boxes at Science 1 use UConn's guest WiFi? | Boxes 3 and 92 can, with very weak signals (-83 and -87 dBm). **Box 20 cannot** | [Page](2026-10-29-uconn-guest-speed.md) |
| Nov 4 | Can one radio use a WiFi network and run one at the same time? | Yes, on one shared channel | [Page](2026-11-04-one-radio-two-networks.md) |
| Nov 4 and 10 | How fast is the link between two Pis on a desk? | **34.2 Mbit/s**, after a fix for the WiFi security | [Page](2026-11-04-relay-at-a-desk.md) |
| Nov 10 | Can a Pi get online through another Pi and a phone? | Yes, at about 15.8 Mbit/s down and 6.0 up | [Page](2026-11-10-relay-from-a-phone.md) |
| Nov 10 | How fast is the link at about 50 feet? | **21.6 Mbit/s** one way and 26.6 the other, no lost pings | [Page](2026-11-10-relay-distance.md) |
| Nov 11 | Does the relay work on UConn's guest WiFi? | Yes: **7.6 Mbit/s down and 14.2 up** for the camera, 14.6 and 25.4 for the relay itself | [Page](2026-11-11-relay-uconn-guest.md) |
| Nov 11 | Can we control a Pi from another network? | Yes, it answers in about **1 second**, and `shutdown` works | [Page](2026-11-11-remote-command-test.md) |
| Nov 17 | Can we control a Pi behind the relay? | Yes. The times were not saved | [Page](2026-11-17-commands-through-the-relay.md) |
| Dec 16 | Does camera14's camera work? | Not yet: it is found, but sends no picture | [Page](2026-12-16-camera14-camera-check.md) |
| Dec 16 | Do both demo Pis install from their cards? | Yes, and camera10's camera works | [Page](2026-12-16-demo-setup.md) |

Three more runs worked but have no page, because this repo has no numbers from them: the relay between boxes 3 and 20, a video upload to OneDrive, and the live demo on December 17 ([what is missing](../open-questions.md#numbers-missing-from-this-repo)).
