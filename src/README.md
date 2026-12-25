# Scripts

Everything here runs on a Raspberry Pi Zero 2 W with Raspberry Pi OS Lite (32-bit). The first lines of each script list its commands. The [runbook](../docs/runbook.md) shows how to install them, and [get online](../docs/get-online.md) and [field tests](../docs/field-tests.md) how to use them.

| Script | What it does | Runs on |
| --- | --- | --- |
| [nestrelay](nestrelay) | Joins a WiFi network and shares it with other Pis as a second network, `nestrelay` | The relay Pi |
| [relayprobe](relayprobe) | Joins `nestrelay`, stays on it, and measures the link when the relay asks | A camera Pi |
| [cmdlisten](cmdlisten) | Waits for the commands ping, status, home and shutdown | Any Pi |
| [loralink](loralink) | Sends and answers short messages by [LoRa](../docs/lora.md) radio | A Pi with a LoRa board |
| [speedcheck](speedcheck) | Measures the internet speed | Any Pi |
| [uploadtest](uploadtest) | Times the upload of a test file to OneDrive | Any Pi |
| [wifi-survey](wifi-survey) | Lists the networks at a box and checks whether UConn's guest WiFi works there | A camera Pi |
| [cam-sizetest](cam-sizetest) | Records a clip and reports the size of an hour of video | A Pi with a camera |
| [runtime-log](runtime-log) | Writes one line a minute until the power bank is empty | Any Pi |
| [demo/](demo/) | Connects both Pis at power on and runs the [final demo](../docs/final-demo.md) | The two demo Pis |
| [wake-circuit/](wake-circuit/) | Turns a Pi back on in the morning | An ATtiny85 chip and the Pi |

The demo is written in Bash, the chip's program in C, and the rest in Python 3. Three scripts need one more package: `cam-sizetest` needs Picamera2 (the Pi's camera library), `uploadtest` needs rclone (it copies files to the cloud), and `loralink` needs `python3-meshtastic` (it talks to the LoRa board).

To test them without a Pi, run `python3 tests/run.py` ([how](../tests/README.md)).
