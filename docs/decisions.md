# Decisions

The biggest decisions of fall 2026: the cameras use UConn's guest WiFi, share it through a relay, and should turn off at night with a wake circuit. Below are all of them, oldest first. The ways to get video out of a nest box are compared in [options we looked at](options-considered.md). ITS is UConn's IT department.

| Date (2026) | Decision | Why | Who |
| --- | --- | --- | --- |
| Oct 21 | Use the WiFi that is already there | A new outdoor access point costs over $2,000 and takes 90 days ([ITS](uconn-network.md#what-its-told-us)) | Koray K., Dr. Bing W. |
| Oct 21 | No encryption of our own | The video is not confidential | Koray K. |
| Oct 22 | Raspberry Pi OS Lite, 32-bit | The smallest system that fully supports the camera, and the lab's cameras are 32-bit too ([compared](#operating-system)) | Koray K. |
| Oct 22 | Each Pi has its own open hotspot, and a login over the network (SSH) with a password | Any team laptop can connect at the box. To look at again [before the cameras go out](open-questions.md#before-the-cameras-go-out) | Koray K. |
| Oct 22 | Field routine: wake, record files of 1 hour, upload, power off | The battery is only used while there is work to do | Team |
| Oct 22 | Upload to OneDrive with [rclone](get-online.md#sign-in-to-the-cloud-account), a program that copies files to the cloud | There was no lab server | Team |
| Oct 25 | [Wake circuit](../src/wake-circuit/): an ATtiny85 chip and a DS3231 clock | It should wake the Pi on time, and it keeps the clock right without WiFi ([compared](#wake-circuit)) | Moses C., Lance M. |
| Oct 25 | Start with Science 1, the cemetery boxes and the Depot | The team would work there first ([sites](uconn-network.md#the-sites)) | Team |
| Oct 26 | Test a relay: one camera shares its connection | It can help several boxes and costs nothing ([compared](options-considered.md#relay)) | Koray K. |
| Oct 26 | No WiFi adapters with antennas for now | About $2,450 for 50 boxes ([compared](options-considered.md#usb-wifi-adapter)) | Koray K. |
| Oct 29 | Measure speed with `curl` and Cloudflare's servers | The tool from fast.com needs a 64-bit system | Koray K. |
| Nov 3 | No Bluetooth, sound, Raspberry Pi Connect or OpenCV (a picture library) on our Pis, and New York time on every one | Less power, less software, and clocks that agree. Only the lab's recording script needs OpenCV ([runbook](runbook.md#4-let-it-record)) | Koray K. |
| Nov 4 | The cameras use UCONN-GUEST, the WiFi for guests and registered devices | UCONN-SECURE, the other one, needs a person's login ([rules](uconn-network.md#rules-that-shape-the-design)) | Koray K. |
| Nov 10 | The relay's network uses only WPA2, the usual WiFi security | With the newer WPA3 also on, the other Pi could not join ([test](results/2026-11-04-relay-at-a-desk.md)) | Koray K. |
| Nov 17 | LoRaWAN and Wi-Fi HaLow, two long range radios, stay research | Too costly for every box, and LoRa cannot carry video ([compared](options-considered.md#lora)) | Koray K. |
| Dec 4 | The relay may use UCONN-GUEST | The video is not confidential, and one camera may share with another ([rules](uconn-network.md#rules-that-shape-the-design)) | UConn ITS |
| Dec 16 | The demo runs on camera10 and camera11 and uploads to Dropbox. Both Pis connect by themselves at power on | camera14's camera [gave no picture](results/2026-12-16-camera14-camera-check.md), and nobody should have to log in first ([demo](final-demo.md)) | Koray K. |
| Dec | LoRa boards for status messages in the spring | A camera that cannot upload can still say that it is alive ([LoRa](lora.md)) | Team |

The "$10 per box" in older notes was only a working number. Since December 2, a part can be bought if it is really needed.

## Operating system

| Option | What we found |
| --- | --- |
| **Raspberry Pi OS Lite, 32-bit** (chosen) | No desktop, so it leaves the most of the Pi's 512 MB of memory free. The camera works |
| Raspberry Pi OS Lite, 64-bit | Also works, but uses more memory for no gain we measured |
| Raspberry Pi OS with a desktop, 32-bit | What the lab's cameras run. Nobody sees a desktop in a nest box |
| DietPi | Users reported that the camera was not found without manual changes |
| motionEyeOS | Last stable release in June 2020, too old for this camera |

## Wake circuit

| Option | What we found | Cost a box |
| --- | --- | --- |
| **ATtiny85 chip and DS3231 clock** (chosen) | Should wake the Pi at a set time, so far only in a simulator. Keeps time without WiFi ([wake circuit](../src/wake-circuit/README.md)) | About $4 in parts |
| Witty Pi 4 Mini | Ready made, with its own clock. Too costly for 50 boxes | $24.95 |
| ATtiny85 and a light sensor | Wakes with daylight, but does not know the time | $12.95 |
| No circuit, only timers | Recording stops at night, but the Pi stays on and wastes about 4.3 to 5.1 Wh a night | $0 |
