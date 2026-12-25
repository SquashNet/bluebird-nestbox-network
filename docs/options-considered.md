# Options we looked at

What we compared before we chose. The choices are in [decisions](decisions.md). Prices are from October to December 2026 and change often.

## Getting data out of a nest box

| Option | Carries video? | Cost | Where it stands |
| --- | --- | --- | --- |
| UConn's WiFi, and a [relay](#relay) where it does not reach | Yes | $0 | **In use** |
| [LoRa](#lora) | No, short messages only | $12 to $46 a box | **Next**, for status messages |
| Collecting the files on a visit | Yes. Copying one day of video takes about an hour | $0 | The backup |
| [USB WiFi adapter](#usb-wifi-adapter) | Yes, if it reaches | $8 to $50 a box | Not bought |
| [Cellular router](#cellular-router) | Short clips only | $129, plus about $35 a month | Not tested |
| [Radio bridge](#radio-bridge) | Yes | $76 to $165 a pair, plus power | Not tested |
| [Ethernet cable](#ethernet-cable) | Yes, and power too | About $275 to $445 at Science 1 | Not tested |
| [Wi-Fi HaLow](#wi-fi-halow) | Yes | About $125 a radio | Too costly |

How much data that is, computed from the recording setting of 1,000,000 bits a second:

| | One camera | 50 cameras |
| --- | --- | --- |
| One hour of video | 450 MB | 22.5 GB |
| One day of video (05:00 to 20:30) | about 7 GB | about 350 GB |
| One day of clips with flies only (under 5% of the video) | about 350 MB | about 17.4 GB |

## Relay

Box 20 at Science 1 cannot reach UConn's WiFi. Box 3, 46 m away, can.

| Option for box 20 | For | Against |
| --- | --- | --- |
| **Relay with one radio** (chosen) | No new parts | Both networks share one channel, so the speed is about halved |
| Relay with two radios | Each network gets its own channel | An adapter to buy and power, and new code |
| Box 3 copies the files first and uploads them later | Never needs two networks at once | New code, and two cameras' video on one card |
| USB WiFi adapter on box 20 | No relay needed | It may still not reach |
| Cellular router or radio bridge | Does not need box 3 | Cost, power and permission |

## LoRa

A radio signal that travels far on little power. How to set it up: [lora.md](lora.md).

- **It cannot carry our video.** At the fastest US rate, 12,500 bit/s, one hour of video takes 80 hours to send. At the usual setting of our boards, about 1,070 bit/s, it takes about 39 days (computed, [full argument](papers/2026-11-30-why-i-did-not-test-lora.md)).
- **It can carry status.** Battery, last upload, files waiting, free space, temperature and a few flags fit in 9 bytes. Even the slowest rate allows 11.
- **Our boards talk directly to each other.** The other way, LoRaWAN, needs a gateway on a building, and 16 searches found no public one near Storrs.

| Board | Price | Notes |
| --- | --- | --- |
| LilyGO T-Beam | about $46 | LoRa, GPS and a battery holder in one, on USB. **The team has these** |
| REYAX RYLR998 | about $12 | The cheapest for 50 boxes, up to 240 bytes a message. Found by Anthony Lessor ([tutorial](https://shillehtek.com/blogs/news/raspberry-pi-pico-w-lora-sender-receiver-system)) |
| RFM95W | about $20 | A bare radio, more wiring and code |
| Wio-E5 mini | [$21.90](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/113990939/13926228) | For LoRaWAN, so it needs a gateway too, about $146 |

How far it reaches from inside a nest box is unknown. Others measured outside of boxes:

| Study | Where | Range |
| --- | --- | --- |
| [Iova 2017](https://openpub.fmach.it/bitstream/10449/42132/1/madcom17.pdf), 868 MHz | Italy, mountain forest | 50 to 90 m in vegetation, 450 to 550 m in the open |
| [Ferreira 2020](https://link.springer.com/article/10.1007/s12243-020-00789-w), 915 MHz | Brazil, forest | At most 250 m |
| [Hagenberg study](https://arxiv.org/pdf/2107.14494), 868 MHz | Austria, buildings and trees | About 1.7 km |
| [Petäjäjärvi 2015](https://www.nokia.com/bell-labs/publications-and-media/publications/on-the-coverage-of-lpwans-range-evaluation-and-channel-attenuation-model-for-lora-technology/), 868 MHz | Finland, boards on a car | Over 15 km |

## USB WiFi adapter

The Zero 2 W has no antenna connector, so a bigger antenna means a USB adapter. It takes the Pi's only data port and has its own MAC address to register. All three work without extra drivers.

| Adapter | Price | Notes |
| --- | --- | --- |
| EDUP EP-MS8551 | about $8 | Can join a network but not run one |
| Panda PAU0B | about $33 | Can do both |
| ALFA AWUS036ACHM | [$48.97](https://store.rokland.com/products/alfa-awus036achm-802-11ac-dual-band-high-power-ac1200-mediatek-wifi-usb-adapter), about $2,450 for 50 | Best range in [one tester's list](https://github.com/morrownr/USB-WiFi), so the one to test first. Draws about 400 mA, more than three times an idle Pi |

## Cellular router

A pocket router with a SIM card makes a WiFi network for the cameras near it.

- **Router:** GL.iNet Puli GL-XE300, [$129](https://store-us.gl-inet.com/products/us-local-delivery-puli-gl-xe300-eg25-g-version), for AT&T and T-Mobile. It turns on by itself when power returns ([maker's forum](https://forum.gl-inet.com/t/gl-xe300-puli-or-gl-e750v2-mudi-on-verizon-usa-and-auto-power-on/62207)) and uses up to 4.4 W, several times an idle Pi.
- **Data:** AT&T Prepaid costs [$35 a month for 15 GB, or $55 for 50 GB](https://www.att.com/prepaid/mobile-hotspot-tablet/). Fly clips need about 10.5 GB a month for each camera, so three can share the $55 plan, about $18 each. Full video, about 209 GB a month, fits no plan we found.
- **Unknown:** phone signal at the boxes.

## Radio bridge

Two radios aimed at each other carry a building's network to a group of boxes.

- **Parts:** a pair of radios, such as the [Ubiquiti NanoStation 5AC Loco](https://store.ui.com/us/en/pro/category/wireless-airmax-5ghz/products/loco5ac), and an access point for the cameras.
- **Power at the far end:** 8 to 14 W all day (the makers' maximums). An idle Pi uses 0.6 W. Solar would need a panel of about 115 to 160 W in December (computed).
- **Also needed:** permission from UConn ITS and Facilities, and no trees in between.

## Ethernet cable

A router and a switch near the boxes, with one cable to each Pi for the network and the power.

- **Science 1:** two cables of 46 and 42 m from a switch at box 3. A switch costs about $120 and three adapters $30 to $51, plus about 345 feet of outdoor cable (20% extra included).
- **The cemetery boxes** are too far apart. Three cables would be longer than the 100 m that Ethernet allows.
- **Open:** permission to lay cable, and internet and power for the router.

A simpler version is on the [spring list](open-questions.md#spring-list): a router that joins UConn's WiFi and serves the cameras over WiFi.

## Wi-Fi HaLow

WiFi on 902 to 928 MHz: slower than normal WiFi, but it reaches farther. The lower frequency alone loses 8.5 dB less than 2.4 GHz over the same distance (computed).

- **It could carry the video,** at 0.15 to 86.7 Mbit/s. One day of video at 2 Mbit/s takes about 8 hours. GardePro's trail cameras use it over about 485 m, up to 16 for each hub (the maker's numbers).
- **Why not now:** about [$125 for one USB radio](https://www.cnx-software.com/2023/08/14/alfa-network-halow-u-an-802-11ah-wifi-halow-usb-adapter-supporting-ap-and-sta-mode/), a driver that Raspberry Pi OS probably lacks, and about 1 W while sending.

## Remote control and live video

Researched by Anthony Lessor in November.

| Idea | At the box, on the Pi's hotspot | From anywhere, on UCONN-GUEST |
| --- | --- | --- |
| SSH, a login to the Pi's command line | Works | No, nothing can connect to the Pi |
| A small web page on the Pi | Would work | No, for the same reason |
| Live video with RTSP | Would work | No, for the same reason |
| Live video with WebRTC | Would work | Possible, with a server in between |
| **The Pi calls out and waits for commands** | | **Works**, this is `cmdlisten` |

Live video uses as much data as uploading, about 450 MB an hour, and keeps the Pi awake.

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
| **ATtiny85 and DS3231** (chosen) | The clock wakes the Pi at a set time and keeps time without WiFi ([wake circuit](../src/wake-circuit/)) | About $4 in parts |
| Witty Pi 4 Mini | Ready made, with its own clock. Too costly for 50 boxes | $24.95 |
| ATtiny85 and a light sensor | Wakes with daylight, but does not know the time | $12.95 |
| No circuit, only timers | Recording stops at night, but the Pi stays on and wastes about 4.3 to 5.1 Wh a night | $0 |

## What one camera costs

| Part | Price |
| --- | --- |
| Raspberry Pi Zero 2 W | $15 at launch |
| Camera Module 3 NoIR Wide | [$38.50](https://www.adafruit.com/product/5660) (Dec 16) |
| Camera cable for the Zero | about $3 to $5 |
| **Together** | **about $57 to $59**, without the memory card, power bank and box |

## Related projects

- **Prinz and others, 2016:** a Raspberry Pi nest camera for woodpeckers ([paper](https://doi.org/10.1111/jofo.12182)). It used WiFi that was already there and a USB adapter, and uploaded every hour. One system cost about $340.
- **PICT:** a low cost camera for watching insects on plants ([paper and guide](https://doi.org/10.1111/2041-210X.13618)). An older Pi Zero W sent about 2 MB a second over WiFi.
- **Solar Powered Squirrel Kam:** a Pi Zero camera that an ATtiny85 turns off at night ([project](https://www.hackster.io/reichley/solar-powered-squirrel-kam-pi-zero-w-updated-797db4)). Our wake circuit started from this idea.
- **Blowfly larvae are active at night,** says an older field report ([PDF](https://sora.unm.edu/sites/default/files/journals/jfo/v032n02/p0091-p0094.pdf)). Ask the lab before cutting the night recording.
