# Nest box network

Raspberry Pi cameras inside bluebird nest boxes at UConn: getting them online, and saving their batteries.

![A camera that UConn's WiFi cannot reach sends its video through a second camera, the relay, to the internet and the cloud. A laptop anywhere sends commands the other way](docs/overview.svg)

## What it is

Dr. Sarah Knutie's lab studies the parasites in bluebird nests. Each camera is a Raspberry Pi Zero 2 W, a small computer that records about 7 GB of video a day (computed). Two things are hard in the field, so the project has two parts:

1. **The relay, for the internet.** Many nest boxes are out of reach of UConn's WiFi, so the video stays on the memory card. A camera that has WiFi shares it with one that has none.
2. **The wake circuit, for the battery.** A camera runs for 2 to 3 days on its solar power bank, and changing batteries is a lot of work ([the lab's goals](reference/Project_Outline.md)). So a camera should be off at night: a small chip and a clock turn it back on in the morning.

![Before the camera shuts down for the night, it tells a clock when to wake it. A small chip asks the clock every 8 seconds whether it is time, and then turns the camera back on](docs/wake-circuit.svg)

This is senior design project 43 (CSE 4939W, fall 2026), and it continues in spring 2027.

## What works

| What | Where it stands | Tried on |
| --- | --- | --- |
| **Relay** between two cameras | Works, also between two nest boxes 150 feet (46 m) apart | Real Pis |
| **Remote commands:** check a camera or shut it down from anywhere | Works, also through the relay | Real Pis |
| **Video to the cloud** | Works, to OneDrive and to Dropbox | Real Pis |
| **LoRa:** short messages where there is no WiFi | Two Pis answer each other | Simulator |
| **Wake circuit:** a small chip turns the Pi back on in the morning | The clock and the chip each work with the Pi. The whole circuit comes next | Parts: real Pi. Wake-up: simulator |

UConn's IT department approved the relay on December 4, 2026. The relay, a speed test, remote commands and the upload to Dropbox all ran in our live demo on December 17.

## How to start

| I want to | Go to |
| --- | --- |
| Set up a camera, or run a test | [Runbook](docs/runbook.md) |
| Understand how it works | [How it works](docs/how-it-works.md) |
| Show the demo | [Final demo](docs/final-demo.md) |
| Connect two Pis with LoRa boards | [LoRa](docs/lora.md) |
| Build the wake circuit | [Wake circuit](src/wake-circuit/README.md) |
| Know which boxes have WiFi, and UConn's rules | [UConn's network](docs/uconn-network.md) |
| Know why we chose this | [Decisions](docs/decisions.md) and [other options](docs/options-considered.md) |

On two Pis that are set up, the relay takes three commands:

```bash
sudo relayprobe setup 'RELAY-PASSWORD'              # once, on the camera with no WiFi
sudo nestrelay start UCONN-GUEST 'RELAY-PASSWORD'   # on the camera that has WiFi
sudo relayprobe join 60                             # on the camera with no WiFi, for 60 minutes
```

## What we measured

| Question | Answer |
| --- | --- |
| How fast is the internet through the relay? | 7.6 Mbit/s down and 14.2 up. An hour of video would upload in about 4 minutes (computed) |
| How fast is the link between two Pis? | 34.2 Mbit/s on a desk, 21.6 at about 50 feet |
| Which boxes at Science 1 can join UConn's WiFi? | Boxes 3 and 92, with a weak signal. Box 20 cannot |
| How fast does a camera answer a command? | In about 1 second (without the relay) |

8 Mbit/s are 1 MB per second. The [test results](docs/results/README.md) have every test.

## What is next

1. Run the relay for several hours, and upload a full day of video.
2. Try the whole wake circuit on a real Pi, solder it onto a board, and measure how long a battery lasts.
3. Test LoRa between two nest boxes.

The [full list](docs/open-questions.md) also has what we want to ask UConn and the lab.

## Who did what

| Who | What they did |
| --- | --- |
| Koray Kavgaci | Networking: the relay, remote commands, speed tests and uploads. Keeps this repo |
| Anthony Lessor | Connectivity: the request to UConn's IT department, device registration, and research on LoRa modules, remote control and live video |
| Moses Calderon | Wake circuit: the ATtiny85 and the DS3231 clock |
| Lance Miller | Team leader. Wake circuit and wiring |
| Sila Inanoglu | Sponsor, Knutie lab: the cameras, their recording scripts, and the fly detection model |
| Dr. Bing Wang | Faculty advisor |

## Folders

| Folder | What is in it |
| --- | --- |
| [docs](docs/) | Guides, [test results](docs/results/), [papers](docs/papers/), [timeline](docs/timeline.md) and the [rules](docs/conventions.md) for this repo |
| [src](src/) | Scripts for the Pis, the demo and the wake circuit |
| [tests](tests/) | Automated tests: `python3 tests/run.py` |
| [data](data/) | The nest boxes compared with the map of UConn's WiFi |
| [reference](reference/) | The lab's own scripts and guides |

[Paper 3](docs/papers/paper3-project-documentation.pdf) describes the whole project. It names some files by their old folders: the guides are now directly in `docs`, the scripts in `src`.

## License

Our scripts and guides are free to use ([MIT license](LICENSE)). The files in `reference` and the positions of the nest boxes in `data` belong to the lab.
