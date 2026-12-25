# Bluebird nest box cameras

Raspberry Pi cameras that film bluebird nests at UConn (the University of Connecticut), for a lab that studies the parasites in them.

- **Works on real Pis:** a camera with no WiFi gets online through another one, takes commands from anywhere, and uploads video.
- **Not yet:** turning itself on again after a night off (so far only in a simulator), and finding the flies in the video (planned for spring 2027).

![Goal 1: a camera sends its video through a relay to the cloud, takes commands from a laptop, and is turned on by a wake circuit after a night off. Goal 2, planned: a model picks out the parts with flies](docs/overview.svg)

## What it is

Dr. Sarah K.'s lab studies the blowflies, fleas and mites in bluebird nests ([its 2024 paper](https://doi.org/10.1111/1365-2656.14155)). It has more than 100 nest boxes at UConn, and a small camera in the roof can film the nest. Sila I. of the lab set two goals ([project outline](reference/Project_Outline.md)):

1. **Film the nests, and check on them from afar.** The cameras should record all the time, to study behavior.
2. **Find the flies.** Less than 5% of the video has flies, and only that part is studied. A model should pick it out.

Today each camera works alone: people change the batteries and copy the video by hand ([the lab's setup today](docs/sila-code-review.md#the-labs-setup-today)). The lab needs 50 cameras in the boxes by April 20, 2027. In fall 2026 we worked on the first goal: battery life and internet.

This is senior design project 43 (CSE 4939W), "Networked Access and Processing of Videos for Studying Host-Parasite Interactions for Birds".

## What works

| The problem | Our answer | Where it stands |
| --- | --- | --- |
| **Battery.** It lasts 2 to 3 days. With 50 cameras, that is 17 to 25 battery changes a day (computed) | [Wake circuit](src/wake-circuit/README.md): the camera is off at night, as the lab suggested, and a small chip and a clock turn it on again | The clock and the chip each work with a real Pi. The whole circuit has [only run in a simulator](src/wake-circuit/README.md#what-was-checked) |
| **Internet.** Most boxes are out of reach of UConn's WiFi | [Relay](docs/how-it-works.md#the-relay): a camera that has WiFi shares it with one that has none. The video goes to OneDrive or Dropbox | [Works on real Pis](docs/results/2026-11-11-relay-uconn-guest.md), also between two nest boxes 150 feet (46 m) apart ([no speed noted](docs/open-questions.md#numbers-missing-from-this-repo)) |
| **Checking on a camera** takes a trip to the box | [Remote commands](docs/how-it-works.md#remote-commands): see its status or shut it down, from anywhere | [Works on real Pis](docs/results/2026-11-11-remote-command-test.md), also [through the relay](docs/results/2026-11-17-commands-through-the-relay.md) |
| **Boxes with no WiFi nearby** | [LoRa](docs/lora.md): short radio messages, such as "still on" | Two Pis answer each other, [so far in a simulator](docs/lora.md#how-it-was-tested-so-far) |
| **Flies.** The lab's model is slow and finds flies where there are none | Not started | [Planned](docs/open-questions.md#goal-2-find-the-flies) for spring 2027 |

UConn's IT department [approved the relay](docs/uconn-network.md#what-its-told-us) on December 4, 2026. The relay, a speed test, remote commands and the upload to Dropbox all ran in our [live demo](docs/final-demo.md) on December 17.

## How to start

| I want to | Go to |
| --- | --- |
| Set up a camera: parts, cost, first video | [Runbook](docs/runbook.md) |
| Give it internet, send it commands, upload video | [Get online](docs/get-online.md) |
| Fix a problem | [The camera](docs/runbook.md#if-something-goes-wrong), or [the relay, commands and uploads](docs/get-online.md#if-something-goes-wrong) |
| Measure speed, range or battery | [Field tests](docs/field-tests.md) |
| Understand how it works | [How it works](docs/how-it-works.md) |
| Show the demo | [Final demo](docs/final-demo.md) |
| Build the wake circuit | [Build it](src/wake-circuit/build.md), or first [how it works](src/wake-circuit/README.md) |
| Connect two Pis with LoRa boards | [LoRa](docs/lora.md) |
| Know where the boxes are, which have WiFi, and UConn's rules | [UConn's network](docs/uconn-network.md) |
| Know why we chose this | [Decisions](docs/decisions.md) and [other options](docs/options-considered.md) |
| Ask a question | [Open an issue](https://github.com/SquashNet/bluebird-nestbox-network/issues) |

## What we measured

| Question | Answer |
| --- | --- |
| How fast is the internet through the relay? | [7.6 Mbit/s down and 14.2 up](docs/results/2026-11-11-relay-uconn-guest.md), enough to upload an hour of video in about 4 minutes (computed). That was one run with a strong signal (-63&nbsp;dBm). Box 3 has only -83&nbsp;dBm, so expect less there |
| How fast is the link between two Pis? | 34.2 Mbit/s [on a desk](docs/results/2026-11-04-relay-at-a-desk.md), 21.6 [at about 50 feet](docs/results/2026-11-10-relay-distance.md) |
| Which boxes at Science 1, a research building, can join UConn's WiFi? | [Boxes 3 and 92](docs/results/2026-10-29-uconn-guest-speed.md), with a very weak signal. Box 20 cannot |
| How fast does a camera answer a command? | In [about 1 second](docs/results/2026-11-11-remote-command-test.md), without the relay |
| How long does a battery last with the wake circuit? | Not measured yet. Without it: 2 to 3 days ([from the lab](reference/Project_Outline.md)) |

dBm is the strength of a signal. Closer to 0 is stronger. All tests are in the [results](docs/results/README.md).

## What is next

1. **Battery:** check that the lab's power bank stays on while a Pi is off ([it may not](docs/open-questions.md#before-the-cameras-go-out)). Then try the whole wake circuit on a real Pi, and measure how long a battery lasts.
2. **Internet:** run the relay for several hours, upload a full day of video, and test LoRa between two nest boxes.
3. **Together:** write one program for the whole day: wake up, record, upload, shut down. So far each part runs alone.
4. **Flies:** start on the fly detection.

The [full list](docs/open-questions.md) also has our questions to UConn and the lab.

## Who did what

| Who | What they did |
| --- | --- |
| Koray K. | Networking: the relay, remote commands, speed tests, uploads, the LoRa script and the demo. Also the tests, the review of the lab's code, and the papers |
| Anthony&nbsp;L. | Connectivity: the request to UConn's IT department, device registration, and research on LoRa modules, remote control and live video |
| Moses C. | Wake circuit: the small chip (ATtiny85) and the clock (DS3231) |
| Lance M. | Team leader. Wake circuit and wiring |
| Sila I. | Sponsor. The lab's cameras, their recording scripts, and the fly detection model |
| Dr.&nbsp;Bing&nbsp;W. | Faculty advisor |
| Dr.&nbsp;Sarah&nbsp;K. | Head of the lab |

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
