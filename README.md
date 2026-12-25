# Bluebird nest box cameras

Raspberry Pi cameras that film bluebird nests at UConn, for a lab that studies the parasites in them.

![Goal 1: a camera sends its video through a relay to the cloud, takes commands from a laptop, and is turned on by a wake circuit after a night off. Goal 2, planned: a model picks out the parts with flies](docs/overview.svg)

## What it is

Dr. Sarah K.'s lab studies the parasites in bluebird nests: blowflies, fleas and mites. It uses more than 100 nest boxes at UConn each year, and a small camera in the roof can film the nest. Sila I. of the lab set two goals ([project outline](reference/Project_Outline.md)):

1. **Film the nests, and check on them from afar.** The cameras should record all the time, to study behavior.
2. **Find the flies.** A model should detect when a fly enters the nest. Less than 5% of the video has flies, and only that part is studied.

Today each camera works alone: people change the batteries and copy the video from the memory cards by hand ([the lab's setup today](docs/sila-code-review.md#the-labs-setup-today)).

The lab needs 50 cameras in the boxes by April 20, 2027. In fall 2026, our team worked on the first goal: battery life and internet. The second goal comes in spring 2027.

This is senior design project 43 at UConn (CSE 4939W), "Networked Access and Processing of Videos for Studying Host-Parasite Interactions for Birds".

## What works

| The problem | Our answer | Where it stands |
| --- | --- | --- |
| **Battery.** A camera runs for 2 to 3 days. With 50 cameras, that means 17 to 25 battery changes a day (computed) | [Wake circuit](src/wake-circuit/README.md): the camera is off at night, as the lab suggested, and a small chip and a clock turn it on again | The clock and the chip each work with a real Pi. The whole circuit has only run in a simulator |
| **Internet.** Most boxes are out of reach of UConn's WiFi, so the video stays on the memory card | [Relay](docs/how-it-works.md#the-relay): a camera that has WiFi shares it with one that has none. The video goes to OneDrive or Dropbox | Works on real Pis, also between two nest boxes 150 feet (46 m) apart |
| **Checking on a camera** takes a trip to the box | [Remote commands](docs/how-it-works.md#remote-commands): see its status or shut it down, from anywhere | Works on real Pis, also through the relay |
| **Boxes with no WiFi nearby** | [LoRa](docs/lora.md): short radio messages, such as "still on" | Two Pis answer each other, so far in a simulator |
| **Flies.** The lab's model is slow and finds flies where there are none | Not started | [Planned](docs/open-questions.md#goal-2-find-the-flies) for spring 2027 |

UConn's IT department approved the relay on December 4, 2026. The relay, a speed test, remote commands and the upload to Dropbox all ran in our live demo on December 17.

## How to start

| I want to | Go to |
| --- | --- |
| Set up a camera | [Runbook](docs/runbook.md) |
| Give it internet, send it commands, upload video | [Get online](docs/get-online.md) |
| Measure speed, range or battery | [Field tests](docs/field-tests.md) |
| Understand how it works | [How it works](docs/how-it-works.md) |
| Show the demo | [Final demo](docs/final-demo.md) |
| Build the wake circuit | [Build it](src/wake-circuit/build.md), or first [how it works](src/wake-circuit/README.md) |
| Connect two Pis with LoRa boards | [LoRa](docs/lora.md) |
| Know which boxes have WiFi, and UConn's rules | [UConn's network](docs/uconn-network.md) |
| Know why we chose this | [Decisions](docs/decisions.md) and [other options](docs/options-considered.md) |

## What we measured

| Question | Answer |
| --- | --- |
| How fast is the internet through the relay? | 7.6 Mbit/s down and 14.2 up. An hour of video would upload in about 4 minutes (computed) |
| How fast is the link between two Pis? | 34.2 Mbit/s on a desk, 21.6 at about 50 feet |
| Which boxes at Science 1 can join UConn's WiFi? | Boxes 3 and 92, with a weak signal. Box 20 cannot |
| How fast does a camera answer a command? | In about 1 second (without the relay) |
| How long does a battery last with the wake circuit? | Not measured yet. Without it: 2 to 3 days (from the lab) |

8 Mbit/s are 1 MB per second. The [test results](docs/results/README.md) have every test.

## What is next

1. **Battery:** check that the lab's power bank stays on while a Pi is off, because [it may not](docs/open-questions.md#before-the-cameras-go-out). Then try the whole wake circuit on a real Pi, solder it onto a board, and measure how long a battery lasts.
2. **Internet:** run the relay for several hours, upload a full day of video, and test LoRa between two nest boxes.
3. **Together:** write one program for the whole day: wake up, record, upload, shut down. So far each part runs alone.
4. **Flies:** start on the fly detection.

The [full list](docs/open-questions.md) also has what we want to ask UConn and the lab.

## Who did what

| Who | What they did |
| --- | --- |
| Koray K. | Networking: the relay, remote commands, speed tests and uploads. Keeps this repo |
| Anthony&nbsp;L. | Connectivity: the request to UConn's IT department, device registration, and research on LoRa modules, remote control and live video |
| Moses C. | Wake circuit: the ATtiny85 and the DS3231 clock |
| Lance M. | Team leader. Wake circuit and wiring |
| Sila I. | Sponsor, Dr. Sarah K.'s lab: the cameras, their recording scripts, and the fly detection model |
| Dr.&nbsp;Bing&nbsp;W. | Faculty advisor |

## Folders

| Folder | What is in it |
| --- | --- |
| [docs](docs/) | Guides, [test results](docs/results/), [papers](docs/papers/), [timeline](docs/timeline.md) and the [rules](docs/conventions.md) for this repo |
| [src](src/) | Scripts for the Pis, the demo and the wake circuit |
| [tests](tests/) | Automated tests: `python3 tests/run.py` |
| [data](data/) | The nest boxes compared with the map of UConn's WiFi |
| [reference](reference/) | The lab's goals, scripts and guides |

[Paper 3](docs/papers/paper3-project-documentation.pdf) explains the internet side in full. Some folder names in it are old.

## License

Our scripts and guides are free to use ([MIT license](LICENSE)). The files in `reference` and the positions of the nest boxes in `data` belong to the lab.
