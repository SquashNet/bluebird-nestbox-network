# Options we looked at

To get the video out of a nest box, we chose UConn's own WiFi with a relay: it costs nothing and carries video. This page has what we compared it with. Prices are from October to December 2026. What one camera costs is in the [runbook](runbook.md#what-you-need).

## Getting data out of a nest box

| Option | Carries video? | Cost | Where it stands |
| --- | --- | --- | --- |
| UConn's WiFi, and a [relay](#relay) where it does not reach | Yes | $0 | **In use** |
| [LoRa](#lora), a radio for short messages | No | $12 to $46 a box | **Next**, for status messages |
| Collecting the files on a visit | Yes. Copying one day of video takes about an hour | $0 | The backup |
| [USB WiFi adapter](#usb-wifi-adapter) | Yes, if it reaches | $8 to $50 a box | Not bought |
| [Cellular router](#cellular-router) | Short clips only | $129, plus about $35 a month | Not tested |
| [Radio bridge](#radio-bridge) | Yes | $76 to $165 a pair, plus power | Not tested |
| [Ethernet cable](#ethernet-cable) | Yes, and power too | About $275 to $445 at one site | Not tested |
| [Wi-Fi HaLow](#wi-fi-halow), a WiFi that reaches farther | Yes | About $125 a radio | Too costly |

How much video there is (computed from the recording setting, 1,000,000 bits a second):

| | One camera | 50 cameras |
| --- | --- | --- |
| One hour | 450 MB | 22.5 GB |
| One day (05:00 to 20:30) | about 7 GB | about 350 GB |
| One day, only the parts with flies (under 5%) | about 350 MB | about 17.4 GB |

## Relay

Box 20 at the building Science 1 cannot reach UConn's WiFi. Box 3, 46 m away, can.

| Option for box 20 | For | Against |
| --- | --- | --- |
| **Relay with one radio** (chosen) | No new parts | Both networks share one channel, so the speed is about halved |
| Relay with two radios | Each network gets its own channel | An adapter to buy and power, and new code |
| Box 3 copies the files first and uploads them later | Never needs two networks at once | New code, and two cameras' video on one card |

## LoRa

A radio signal that travels far on little power ([how to set it up](lora.md)).

- **It cannot carry our video.** One hour of video takes 80 hours to send at the fastest US rate, and about 39 days at the usual setting of our boards (computed, [full argument](papers/2026-11-30-why-i-did-not-test-lora.md)).
- **It can carry status.** Battery, last upload, files waiting, free space and temperature fit in 9 bytes. Even the slowest rate allows 11.
- **Our boards talk directly to each other.** The other way, LoRaWAN, needs a receiver on a building, a gateway. 16 searches found no public one near Storrs.

| Board | Price | Notes |
| --- | --- | --- |
| LilyGO T-Beam | about $46 | LoRa, GPS and a battery holder in one, on USB. **The team has these** |
| REYAX RYLR998 | about $12 | The cheapest for 50 boxes. Found by Anthony L. ([tutorial](https://shillehtek.com/blogs/news/raspberry-pi-pico-w-lora-sender-receiver-system)) |
| RFM95W | about $20 | A bare radio, more wiring and code |
| Wio-E5 mini | [$21.90](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/113990939/13926228) | For LoRaWAN, so it needs a gateway too, about $146 |

How far it reaches from inside a nest box is unknown. Others measured outside of boxes:

| Study | Where | Range |
| --- | --- | --- |
| [Iova 2017](https://openpub.fmach.it/bitstream/10449/42132/1/madcom17.pdf) | Italy, mountain forest | 50 to 90 m in vegetation, 450 to 550 m in the open |
| [Ferreira 2020](https://link.springer.com/article/10.1007/s12243-020-00789-w) | Brazil, forest | At most 250 m |
| [Hagenberg study](https://arxiv.org/pdf/1907.12355) | Austria, buildings and trees | About 1.7 km |
| [Petäjäjärvi 2015](https://www.nokia.com/bell-labs/publications-and-media/publications/on-the-coverage-of-lpwans-range-evaluation-and-channel-attenuation-model-for-lora-technology/) | Finland, boards on a car | Over 15 km |

## USB WiFi adapter

The Pi has no antenna connector, so a bigger antenna means a USB adapter. It takes the Pi's only data port, and its own hardware address must be registered. All three work without extra drivers.

| Adapter | Price | Notes |
| --- | --- | --- |
| EDUP EP-MS8551 | about $8 | Can join a network but not run one |
| Panda PAU0B | about $33 | Can do both |
| ALFA AWUS036ACHM | [$48.97](https://store.rokland.com/products/alfa-awus036achm-802-11ac-dual-band-high-power-ac1200-mediatek-wifi-usb-adapter) | Best range in [one tester's list](https://github.com/morrownr/USB-WiFi), so the one to test first. Draws about 400 mA, more than three times an idle Pi |

## Cellular router

A pocket router with a SIM card makes a WiFi network for the cameras near it.

- **Router:** the GL.iNet Puli GL-XE300, [$129](https://store-us.gl-inet.com/products/us-local-delivery-puli-gl-xe300-eg25-g-version). It turns on by itself when power returns ([maker's forum](https://forum.gl-inet.com/t/gl-xe300-puli-or-gl-e750v2-mudi-on-verizon-usa-and-auto-power-on/62207)) and uses up to 4.4 W.
- **Data:** AT&T Prepaid costs [$35 a month for 15 GB, or $55 for 50 GB](https://www.att.com/prepaid/mobile-hotspot-tablet/). Fly clips need about 10.5 GB a month for each camera, so three can share the $55 plan. Full video, about 209 GB a month, fits no plan we found.
- **Unknown:** phone signal at the boxes.

## Radio bridge

Two radios aimed at each other, such as the [Ubiquiti NanoStation 5AC Loco](https://store.ui.com/us/en/pro/category/wireless-airmax-5ghz/products/loco5ac), carry a building's network to a group of boxes. The far end uses 8 to 14 W all day (the makers' maximums), an idle Pi 0.6 W. It also takes an access point for the cameras, permission from UConn, and no trees in between.

## Ethernet cable

One cable to each Pi for the network and the power, from a switch near the boxes.

- **Science 1:** cables of 46 and 42 m from box 3. A switch costs about $120 and three adapters $30 to $51, plus about 345 feet of outdoor cable (20% extra included).
- **The cemetery boxes** are too far apart: three cables would be longer than the 100 m that Ethernet allows.
- **Open:** permission to lay cable, and internet and power for the switch.

## Wi-Fi HaLow

WiFi on 902 to 928 MHz is slower than normal WiFi (0.15 to 86.7 Mbit/s) but reaches farther: about 485 m in GardePro's trail cameras, says the maker. Against it: about [$125 for one USB radio](https://www.cnx-software.com/2023/08/14/alfa-network-halow-u-an-802-11ah-wifi-halow-usb-adapter-supporting-ap-and-sta-mode/), a driver that Raspberry Pi OS probably lacks, and about 1 W while sending.

## Remote control and live video

Researched by Anthony L. in November.

| Idea | At the box, on the Pi's hotspot | From anywhere, on UConn's guest WiFi |
| --- | --- | --- |
| SSH, a login to the Pi's command line | Works | No, nothing can connect to the Pi |
| A small web page on the Pi | Would work | No, for the same reason |
| Live video with RTSP, as security cameras do it | Would work | No, for the same reason |
| Live video with WebRTC, as video calls do it | Would work | Possible, with a server in between |
| **The Pi calls out and waits for commands** | | **Works**, this is `cmdlisten` |

Live video uses as much data as uploading, about 450 MB an hour, and keeps the Pi awake.

## Related projects

- **Prinz and others, 2016:** a Raspberry Pi nest camera for woodpeckers, about $340 for one system ([paper](https://doi.org/10.1111/jofo.12182)). It used WiFi that was already there, and uploaded every hour.
- **PICT:** a low cost camera for watching insects on plants ([paper and guide](https://doi.org/10.1111/2041-210X.13618)). An older Pi Zero W sent about 2 MB a second over WiFi.
- **Solar Powered Squirrel Kam:** a Pi Zero camera that an ATtiny85 turns off at night ([project](https://www.hackster.io/reichley/solar-powered-squirrel-kam-pi-zero-w-updated-797db4)). Our wake circuit started from this idea.
