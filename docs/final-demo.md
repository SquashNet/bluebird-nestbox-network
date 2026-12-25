# Final demo

A camera with no WiFi sends a video to Dropbox through another Pi. The relay, the speed test, the remote commands and the upload all ran in the live demo on December 17, 2026.

![camera10 plays box 20 and has no WiFi of its own. Its video goes through camera11 and UCONN-GUEST to Dropbox. Commands from a laptop on any network reach it through ntfy.sh, and the answers go back the same way](final-demo-diagram.svg)

Only camera11 needs a place on UConn's WiFi. It was registered on December 2.

| Demo | What people see | Command |
| --- | --- | --- |
| 1. Relay | camera10's only connection is camera11, and it still reaches the internet | `final-demo 1` on both Pis |
| 2. Speed | The internet speed of camera11, then of camera10 through it | `final-demo 2` on both Pis |
| 3. Remote commands | A laptop anywhere asks camera10 for its status | `final-demo 3` on camera10 prints the lines for the laptop |
| 4. Video | camera10 records 10 seconds and a photo, and both appear in Dropbox | `final-demo 4` on camera10 |
| Finale | camera10 shuts down when the laptop tells it to | `final-demo finale` on camera10 prints the line for the laptop |

## Set it up

1. On a Linux or Mac computer, or in WSL, the Linux inside Windows, build the folder that goes on both memory cards. This needs `zip`:

   ```bash
   bash src/demo/bundle.sh nestbox-demo.zip
   ```

2. Follow [README.txt](../src/demo/README.txt), which is also in that folder. It takes one command on each Pi and a restart. The Pis need no internet for it.

From then on, both Pis connect by themselves at every power on:

| Pi | What it does |
| --- | --- |
| camera11 | After 30 seconds it joins UCONN-GUEST, UConn's guest WiFi, and shares it as `nestrelay` |
| camera10 | After 60 seconds it joins `nestrelay` for 8 hours, and waits for remote commands |

## Run it

1. Power both Pis about 5 minutes before.
2. Join the WiFi network `nestrelay` on the laptop, and open one window for each Pi. `nestrelay status` on camera11 shows camera10's address, the `X` below:

   ```bash
   ssh camera11@192.168.77.1
   ssh camera10@192.168.77.X
   ```

3. Run `final-demo check` on both. It changes nothing and shows what is missing.
4. Run `final-demo` on camera11, then on camera10. It goes through the demos in order and waits for Enter between them.

Do the shutdown last. Do not send `home` to camera10, because it would leave the relay.

## Turn it off

- **For one start:** put an empty file named `STOP` in the `nestbox-demo` folder on the card. The Pi stays on its own hotspot until the file is gone.
- **For good:** run `sudo bash /boot/firmware/nestbox-demo/install.sh undo` on each Pi.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| `nestrelay` never appears | Join `rpi11` and read `journalctl -u nestbox-relay`. If UCONN-GUEST is out of range, use a phone: `sudo nestrelay start PHONE 'RELAY-PASSWORD'` |
| camera10 is not in `nestrelay status` | The passwords differ, or the relay came up too late. Join `rpi10`, log in, and run `sudo relayprobe join 480` |
| The camera is busy or not found | See the [camera table](runbook.md#if-something-goes-wrong). A clip named `demo.mp4` in the card's folder is uploaded instead. Say so if it is used |
| rclone complains about a certificate or the time | The clock is not set yet. Wait a minute and run `final-demo 4` again |
| rclone says that the token is not valid | Sign in again on the laptop, copy `rclone.conf` to camera10's card, and run `install.sh camera` again |
| No answer to a command | Compare the topic with the one that `final-demo 3` prints, and send it again |
