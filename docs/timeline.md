# Timeline

Fall 2026, oldest first. Koray K. did the work unless a name is given. "On a Pi" means a real Raspberry Pi.

| Date | What happened | Details |
| --- | --- | --- |
| Sep 30 | Sila I.'s project outline with the two goals of the lab (last edit) | [Outline](../reference/Project_Outline.md) |
| Oct 6 | First login to one of the lab's cameras (card SD 14). Read the lab's recording scripts and found several problems | [Review](sila-code-review.md) |
| Oct 20 to 21 | Joined the same camera to UCONN-GUEST, UConn's guest WiFi, very slowly (on a Pi) | |
| Oct 21 | UConn's IT department (ITS) answered Anthony L.'s ticket: a new outdoor access point costs over $2,000 and takes 90 days | [Network](uconn-network.md#what-its-told-us) |
| Oct 21 | Compared the ITS map with the lab's map: 51 of 109 boxes are not on it | [Data](../data/) |
| Oct 22 | Set up SD 14 from scratch with Raspberry Pi OS Lite and named it camera14 (on a Pi) | [Runbook](runbook.md) |
| Oct 24 to 27 | Wrote the first scripts: upload, battery, video size and relay | [Scripts](../src/) |
| Oct 25 | The team chose the wake circuit (Moses C. and Lance M.) | [Wake circuit](../src/wake-circuit/) |
| Oct 29 | At the building Science 1, boxes 3 and 92 joined UCONN-GUEST and box 20 did not (on a Pi) | [Result](results/2026-10-29-uconn-guest-speed.md) |
| Nov 3 | ITS confirmed what the symbols on its map mean, and how far indoor WiFi reaches | [Network](uconn-network.md#what-its-told-us) |
| Nov 4 | One radio can do both jobs of a relay, but the first relay test failed (on a Pi) | [Radio](results/2026-11-04-one-radio-two-networks.md), [relay](results/2026-11-04-relay-at-a-desk.md) |
| Nov 10 | Found the cause, the WiFi security, and fixed it. camera11 got internet through camera14 (on a Pi) | [Desk](results/2026-11-04-relay-at-a-desk.md), [phone](results/2026-11-10-relay-from-a-phone.md), [50 feet](results/2026-11-10-relay-distance.md) |
| Nov 10 | Anthony L. shared research on remote control and live video | [Options](options-considered.md#remote-control-and-live-video) |
| Nov 11 | The relay ran on UCONN-GUEST outside at Science 1, and camera14 obeyed remote commands (on a Pi) | [Relay](results/2026-11-11-relay-uconn-guest.md), [commands](results/2026-11-11-remote-command-test.md) |
| Nov 17 | Remote commands worked through the relay too (on a Pi) | [Result](results/2026-11-17-commands-through-the-relay.md) |
| Nov 17 | Anthony L. found the RYLR998, a module for about $12 that sends short messages by radio (LoRa) | [Options](options-considered.md#lora) |
| Nov 23 to 29 | Tried how far one Pi's hotspot reaches: not far | [Not noted](open-questions.md) |
| Nov 30 | Paper on why LoRa was not tested | [Paper](papers/2026-11-30-why-i-did-not-test-lora.md) |
| Dec 4 | ITS approved the relay on UCONN-GUEST | [Network](uconn-network.md#rules-that-shape-the-design) |
| By mid Dec | The relay ran between boxes 3 and 20, about 150 feet (46 m) apart, and a Pi uploaded video to OneDrive (on a Pi) | [Paper 3](papers/paper3-project-documentation.pdf) |
| Dec 16 | Set up the demo on camera10 and camera11 (on a Pi) | [Result](results/2026-12-16-demo-setup.md) |
| Dec 17 | The live demo worked: relay, speed test, remote commands and a video upload to Dropbox (on a Pi) | [Demo](final-demo.md) |
| Late Dec | Ran the scripts on virtual Pis and fixed six problems. Added a LoRa script and the team's wake circuit code. LoRa and the wake-up have not run on real boards yet | [Tests](../tests/) |
