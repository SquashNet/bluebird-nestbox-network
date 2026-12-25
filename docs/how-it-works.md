# How it works

A camera that has WiFi shares it with one that has none. And because nothing can call a camera, each one asks the internet for its commands. This page explains both. To do it yourself, see [get online](get-online.md). The battery side has its own page, the [wake circuit](../src/wake-circuit/README.md).

## The two problems

**1. Most boxes are out of WiFi range,** says UConn's IT department, ITS ([details](uconn-network.md#what-its-told-us)). The Raspberry Pi Zero 2 W has a small antenna and uses only 2.4 GHz WiFi. UConn's indoor WiFi reaches at most 50 to 100 feet outside a building. So a camera that can join shares its connection with one that cannot. We call that a **relay**.

**2. Nothing can call a camera.** Ours use UCONN-GUEST, the university's WiFi for guests and registered devices. There, many devices share one public address (this is called **NAT**), and UConn blocks traffic between them. So the Pi opens the connection itself and waits for commands on it.

## The relay

The relay Pi's one radio does two jobs at once. It uses UCONN-GUEST, and it runs its own small network, `nestrelay`. The camera joins `nestrelay`, and its traffic leaves through the relay Pi.

**`nestrelay start`** on the relay Pi:

1. Joins the **uplink**, the network with internet: UCONN-GUEST or a phone's hotspot.
2. Reads the uplink's channel. One radio can only use one, so `nestrelay` must use the same.
3. Adds a second, virtual WiFi interface called `uap0`.
4. Starts `nestrelay` on it, with a password, at the address 192.168.77.1. NetworkManager, the program that runs the Pi's networks, gives each camera an address and passes its traffic on.
5. Checks the internet, then starts a small test server and a log of everybody's signal.

**`relayprobe join`** on the camera joins `nestrelay`, checks in every 5 seconds and logs its signal. When the relay asks for a **spot test**, it measures the signal for 30 seconds and sends data for 5. This needs no internet.

Both run in the background, because a login over the Pi's own hotspot drops when the radio changes networks.

### How fast it is

The camera gets about half of the relay's speed, because every byte goes through the air twice on one channel. On UCONN-GUEST that was 7.6 Mbit/s down and 14.2 up ([test](results/2026-11-11-relay-uconn-guest.md)), so an hour of video (450 MB, computed) uploads in about 4 minutes. That was one run with a strong signal, and box 3 has a much weaker one. The relay also worked between boxes 3 and 20, about 150 feet (46 m) apart, but [no speed was noted](open-questions.md#numbers-missing-from-this-repo).

### When something goes wrong

A Pi should never be stuck where nobody can reach it, so every path leads back to its own hotspot.

| What happens | What the Pis do |
| --- | --- |
| The camera loses the relay | It tries every 20 seconds, and goes back to its own hotspot after 10 minutes |
| The relay is stopped | It sends the cameras home first, then goes back to its own hotspot |
| The relay cannot start | It logs why, and goes back to its own hotspot |
| A Pi restarts | It comes up on its own hotspot, unless the [demo setup](final-demo.md) starts the relay |
| The relay loses UCONN-GUEST (new in December) | The cameras stay on the relay. After 30 seconds it tries to rejoin, once a minute |
| UCONN-GUEST changes its channel (new in December) | `nestrelay` goes down for a minute or two, comes back on the new channel, and the cameras join again |

The two new rows have only run on virtual Pis.

### Limits

- The longest run was about an hour ([paper 3](papers/paper3-project-documentation.pdf)).
- The tests ran in fall, from late October to December. In the nesting season the trees have leaves, which can weaken the signal.
- When `nestrelay` starts, the uplink drops for a few seconds. One start took 4 minutes.
- The uplink must be on 2.4 GHz. A phone often needs a setting for that.
- One radio for both jobs is not officially supported. Raspberry Pi's [own guide](https://www.raspberrypi.com/tutorials/host-a-hotel-wifi-hotspot/) uses a second WiFi adapter, and [RaspAP](https://docs.raspap.com/features-experimental/ap-sta/) calls it unsupported. The answer on the radio maker's forum is that both jobs must [share one channel](https://community.infineon.com/t5/Wi-Fi-Bluetooth-for-Linux/cyw43438-concurrent-station-and-AP-mode/td-p/116814).
- `nestrelay` uses only WPA2, the older kind of WiFi security. With the newer WPA3 also on, the other Pi could not join. This was the hardest problem of the semester, and one setting fixed it ([test](results/2026-11-04-relay-at-a-desk.md)).

## Remote commands

`cmdlisten` on a camera opens a connection to [ntfy.sh](https://docs.ntfy.sh/subscribe/api/), a free message service. A message sent to the Pi's **topic**, a long random name, arrives over that connection from anywhere, also through the relay.

| Command | What the Pi does |
| --- | --- |
| `ping` | Answers `pong` |
| `status` | Says how long it has been on, which network it uses, and whether its clock is right |
| `home` | Goes back to its own hotspot |
| `shutdown` | Answers, then shuts down cleanly |
| anything else | Answers `ignored` and does nothing |

- A message is only compared with these four words, never run as a command.
- **Keep the topic private.** Anyone who knows it can send these commands. The service is not ours, so a real deployment should replace it.
- Without the relay, a Pi answered in [about a second](results/2026-11-11-remote-command-test.md). Through the relay the time was not noted.
- A Pi that is off cannot be started remotely. Only the [wake circuit](../src/wake-circuit/) can do that.

The relay and the commands together, as in the [final demo](final-demo.md):

![camera10 has no WiFi of its own and reaches the internet through camera11. Commands come back over a connection that camera10 opened](final-demo-diagram.svg)

## Speed test

`speedcheck run` joins UCONN-GUEST, sets the clock and checks for real internet: Google's test page must answer 204, not a sign-in page. Then it measures the delay, a 15 second download and a 10 second upload with Cloudflare's servers, and goes back to the hotspot. The download is at most 50 MB, because Cloudflare refused 100. `speedcheck here` measures the network that the Pi is already on, such as the relay.

## Uploading video

[rclone](https://rclone.org/) copies files to a cloud account. We used OneDrive first and Dropbox in the demo. Each Pi needs one sign-in ([steps](get-online.md#sign-in-to-the-cloud-account)).

For boxes with no WiFi at all, short status messages over [LoRa](lora.md) are the next step.
