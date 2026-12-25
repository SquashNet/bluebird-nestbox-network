# Runbook: set up a camera

This page takes you from an empty memory card to a Raspberry Pi that records by itself. We set up camera14 this way, except for step 4. The lab's cameras run the same recording script, but our way to install it has only been tried on a computer.

In every command, replace `N` with the number of your Pi. So camera14 has the hotspot `rp14`. Only camera10 and camera11 use the lab's spelling, `rpi10` and `rpi11`.

## What you need

| Part | Price |
| --- | --- |
| Raspberry Pi Zero 2 W | $15 at launch |
| Camera Module 3 NoIR Wide (NoIR: it also sees infrared light) | [$38.50](https://www.adafruit.com/product/5660) on Dec 16 |
| Camera cable for the Zero, with one narrow end | about $3 to $5 |
| **These three** | **about $57 to $59** |
| microSD card. 32 GB hold about 2.5 days of video (computed from 450 MB an hour) | not noted |
| Power bank. The lab's [may turn itself off](open-questions.md#before-the-cameras-go-out) | not noted |
| Nest box, with room for the camera in the roof | from the lab |

To set it up, you also need a laptop with a card reader, a phone that can share its internet, and a micro USB cable.

## 1. Write the memory card

Use [Raspberry Pi Imager](https://www.raspberrypi.com/software/) with these settings:

| Setting | Value |
| --- | --- |
| Device | Raspberry Pi Zero 2 W |
| System | Raspberry Pi OS (other), then **Raspberry Pi OS Lite (32-bit)** |
| Hostname and user | `cameraN` |
| Password | One you choose. The team's own cards share one, which is not in this repo |
| Time zone | America/New_York |
| WiFi | Your phone's hotspot, set to 2.4 GHz and WPA2, the usual WiFi security. The Pi cannot see 5 GHz |
| SSH, the login over the network | On, with a password |
| Raspberry Pi Connect, USB gadget mode | Off |

## 2. Start it and install what it needs

1. Turn on the phone's hotspot, connect the laptop to it, and power the Pi.
2. After about 3 minutes, log in from the laptop:

   ```bash
   ssh cameraN@cameraN.local
   ```

3. Install the programs:

   ```bash
   sudo apt update
   sudo apt install -y python3-picamera2 --no-install-recommends
   sudo apt install -y iw curl
   curl -LO https://downloads.rclone.org/rclone-current-linux-arm-v7.deb
   sudo dpkg -i rclone-current-linux-arm-v7.deb
   ```

   The last two lines install rclone, which uploads the video ([as on camera10](results/2026-12-16-demo-setup.md)). The one in `apt` is too old for a school OneDrive from April 2027 on ([rclone](https://rclone.org/onedrive/)).

   **Do not run `apt upgrade`.** If the camera programs and their library stop matching, the camera stops too. This happened on camera14 ([fix](#if-something-goes-wrong)).

4. Turn off Bluetooth and sound:

   ```bash
   echo 'dtoverlay=disable-bt' | sudo tee -a /boot/firmware/config.txt
   sudo sed -i 's/^dtparam=audio=on/dtparam=audio=off/' /boot/firmware/config.txt
   ```

5. Check the camera. This must name it, such as `imx708_wide_noir`:

   ```bash
   rpicam-hello --list-cameras
   ```

## 3. Copy the scripts

1. On the laptop, in the main folder of this repo:

   ```bash
   cd src
   scp nestrelay relayprobe cmdlisten speedcheck cameraN@cameraN.local:~/
   scp uploadtest wifi-survey cam-sizetest runtime-log runtime-log.service cameraN@cameraN.local:~/
   scp ../reference/recordingScript.py ../reference/autorecord.service.py cameraN@cameraN.local:~/
   ```

2. On the Pi, this makes each script a command. `nestrelay check` then answers "Yes":

   ```bash
   sudo install -m 755 nestrelay relayprobe cmdlisten speedcheck /usr/local/bin/
   sudo install -m 755 uploadtest wifi-survey cam-sizetest runtime-log /usr/local/bin/
   sudo install -m 644 runtime-log.service /etc/systemd/system/
   nestrelay check
   ```

## 4. Let it record

1. Record 10 seconds on the Pi:

   ```bash
   rpicam-vid --nopreview -t 10000 --width 640 --height 480 -o test.h264
   ```

   Copy the clip to the laptop and watch it, for example with the player VLC:

   ```bash
   scp cameraN@cameraN.local:test.h264 .
   ```

2. Let the Pi record from every start, with the script that the [lab's cameras](sila-code-review.md#the-labs-setup-today) use. It needs OpenCV, which our own scripts do without, to print the time on the pictures. The `sed` line puts this Pi's name in place of the lab's camera 11:

   ```bash
   sudo apt install -y python3-opencv
   sed -i "s/camera11/$USER/; s/C11SD11_CT-066-2026/$USER/; s/[A-Za-z]*_CT-066-2026/videos/; s/lowFrameTest/recordingScript/" recordingScript.py autorecord.service.py
   sudo install -m 644 autorecord.service.py /etc/systemd/system/autorecord.service
   sudo systemctl enable --now autorecord.service
   ```

3. Look after a minute:

   ```bash
   tail -n 1 recording_log.txt
   ls -l videos/session_1
   ```

   The log says `Recording video: cameraN_`, with the date and the time. `ls` shows that file, and it grows.

It starts a new file every hour, and stops when less than 100 MB are free on the card. Before another camera test, stop it with `sudo systemctl disable --now autorecord.service`.

## 5. Give the Pi its own hotspot

Outdoors, you log in over the Pi's own network:

```bash
sudo nmcli connection add type wifi ifname wlan0 con-name rpN autoconnect yes ssid rpN
sudo nmcli connection modify rpN 802-11-wireless.mode ap 802-11-wireless.band bg
sudo nmcli connection modify rpN ipv4.method shared connection.autoconnect-priority 100
sudo reboot
```

After about 2 minutes, join the WiFi network `rpN` on the laptop and log in with `ssh cameraN@10.42.0.1`.

**Before a Pi goes outside,** put a password on the hotspot, 8 to 63 characters, and restart the Pi. If it has the team's shared login password, change that first with `passwd`:

```bash
sudo nmcli connection modify rpN wifi-sec.key-mgmt wpa-psk wifi-sec.proto rsn wifi-sec.pmf disable
sudo nmcli connection modify rpN wifi-sec.psk 'HOTSPOT-PASSWORD'
```

## 6. Register it with UConn

Only for UCONN-GUEST, the university's WiFi for guests and registered devices:

```bash
sudo speedcheck setup
```

This saves UCONN-GUEST on the Pi and prints its MAC address, the hardware address of its WiFi. Register that address on [UConn's page](https://services.its.uconn.edu/wireless-device-registration) with your NetID, your UConn login, then restart the Pi. Do this [every year](https://uconn.atlassian.net/wiki/spaces/IKB/pages/10911219993), and keep the address out of this repo.

## Part 2: tests

In every command, replace:

| Text | With |
| --- | --- |
| `RELAY-PASSWORD` | A password you choose, 8 to 63 characters. Not your NetID password |
| `PHONE` | The Pi's name for your phone's hotspot, from `nmcli connection show`. Example: `netplan-wlan0-Pixel` |
| `LABEL` | A name for the place, such as `box92` |
| `cameraA`, `cameraB` | The relay Pi and the camera Pi in a test with two Pis |
| `X` | The last part of camera B's address, from `nestrelay status` |
| `TOPIC` | The random name for the [remote commands](#remote-commands) |

On a Mac or Linux laptop, use `curl` in place of `curl.exe`.

| Test | What it answers | Pis | Ran on a real Pi? |
| --- | --- | --- | --- |
| [Internet speed](#internet-speed) | How fast is UCONN-GUEST at this spot? | 1 | Yes |
| [Relay](#relay) | Can one Pi give another its internet? | 2 | Yes |
| [Range between two Pis](#range-between-two-pis) | How strong and fast is the link at a distance? | 2 | Yes |
| [Remote commands](#remote-commands) | Can a command reach a camera from anywhere? | 1 or 2 | Yes |
| [Upload speed](#upload-speed) | How fast does video reach the cloud? | 1 to 3 | Uploading yes, timing no |
| [Video file size](#video-file-size) | How big is an hour of video? | 1 | No |
| [Battery runtime](#battery-runtime) | How long does a power bank last? | 1 | No |
| [Power bank auto-off](#power-bank-auto-off) | Does the bank turn itself off? | 1 | No |
| [WiFi at a box](#wifi-at-a-box) | Which networks does the Pi hear there? | 1 | No |

Write down each result with the date, the place and what is between the Pis. Finished tests are in [results](results/). [LoRa](lora.md) and the [demo](final-demo.md) have their own pages.

### Internet speed

```bash
sudo speedcheck run LABEL
```

Your login drops, because the Pi leaves its hotspot. After about 2 minutes, join `rpN` again and run `speedcheck show`:

| Status | Meaning |
| --- | --- |
| `ok` | It joined and measured |
| `join_failed` | The signal is too weak, or the Pi is not registered |
| `no_internet` | A sign-in page is in the way: the Pi is not registered |

One test uses up to 100 MB. `sudo speedcheck here LABEL` measures the network the Pi is already on.

### Relay

The relay Pi (camera A) has internet. The camera Pi (camera B) has none and gets it from A.

1. **Prepare both, once.** On A, `nestrelay check` should answer "Yes". On B, save the relay's password:

   ```bash
   sudo relayprobe setup 'RELAY-PASSWORD'
   ```

2. **Start the relay on A.** Your login drops:

   ```bash
   sudo nestrelay start UCONN-GUEST 'RELAY-PASSWORD'
   ```

   A must be registered with UConn. At home, use `PHONE` in place of `UCONN-GUEST`.

3. **Send B to the relay** for 60 minutes. Its login drops too:

   ```bash
   sudo relayprobe join 60
   ```

4. **Look at it.** Join `nestrelay` on the laptop. A lists B with its address within 2 minutes:

   ```bash
   ssh cameraA@192.168.77.1
   nestrelay status
   ```

5. **Check that B has internet.** The answer `204` means yes:

   ```bash
   ssh cameraB@192.168.77.X
   curl -s -o /dev/null -w '%{http_code}\n' http://connectivitycheck.gstatic.com/generate_204
   sudo speedcheck here through-relay
   ```

6. **Stop.** This sends both Pis back to their own hotspots:

   ```bash
   sudo nestrelay stop
   ```

### Range between two Pis

This needs no internet. Start the relay on A with `none`, and send B to it as in step 3 above:

```bash
sudo nestrelay start none 'RELAY-PASSWORD'
```

Put B at a distance. Then, on A:

```bash
sudo nestrelay spot all 50ft
nestrelay results
```

This takes about 45 seconds and gives the signal, the lost pings and the speed from B to A. Step away, because a person blocks the signal. With `--in 120` it starts 2 minutes later, so you can carry B somewhere.

| Signal at B | What the script calls it |
| --- | --- |
| -67 dBm or closer to 0 | Very good |
| -68 to -70 | Okay |
| -71 to -80 | Not good |
| below -80 | Unusable. Boxes 3 and 92 still joined UConn's WiFi at -83 and -87 |

### Remote commands

1. **On the Pi, on its own hotspot,** make a random topic and start listening. Anyone who knows the topic can send commands, so keep it private:

   ```bash
   T=nestbox-$(tr -dc a-z0-9 < /dev/urandom | head -c 16); echo "$T"
   H=$(nmcli -g GENERAL.CONNECTION device show wlan0 | head -n 1); echo "$H"
   sudo systemd-run --unit=cmdlisten /usr/local/bin/cmdlisten "$T" "$H"
   ```

   The first line prints your `TOPIC`, the second the hotspot that the Pi goes back to.

2. **Give the Pi internet:** `sudo relayprobe join 60` behind a relay, or this for 30 minutes on UCONN-GUEST:

   ```bash
   sudo systemd-run --unit=guest-test --collect sh -c "for i in 1 2 3; do \
     nmcli --wait 45 connection up UCONN-GUEST && break; sleep 10; done; \
     sleep 1800; nmcli --wait 30 connection up '$H'"
   ```

3. **On the laptop,** on any network, watch the answers and wait for `connected`:

   ```bash
   curl.exe -s "https://ntfy.sh/TOPIC-reply/raw?since=10m"
   ```

4. **Send commands** from a second window: `ping`, `status`, `home` or `shutdown`.

   ```bash
   curl.exe -d ping https://ntfy.sh/TOPIC
   ```

`home` sends the Pi back to its hotspot. After `shutdown`, unplug its power and plug it back in to start it.

### Sign in to the cloud account

The Pi has no web browser, so you sign in on the laptop. Use an account made only for this project, because anyone who can log in to the Pi can use it.

1. On the laptop, download [rclone](https://rclone.org/downloads/) and open PowerShell in its folder.
2. On the Pi, with internet, run `rclone config`. Choose `n`, name it `onedrive`, and pick the type `onedrive`. Press Enter at the client questions, and answer `n` to "advanced config" and to "web browser".
3. The Pi shows a command that starts with `rclone authorize`. Run it on the laptop as `.\rclone.exe authorize "onedrive"`, sign in, and paste the text it prints into the Pi.
4. Choose type `1`, then the drive, then `y`.
5. Try it on the Pi. This lists the folders and uploads a picture:

   ```bash
   rclone lsd onedrive:
   rclone copy -P test.jpg onedrive:nestbox
   ```

For Dropbox, use the name and the type `dropbox`. The steps come from [rclone's own guide](https://rclone.org/remote_setup/).

### Upload speed

This needs the OneDrive sign-in above. The first command makes a 100 MB test file, once:

```bash
sudo uploadtest prep
sudo uploadtest run LABEL
```

The Pi uploads the file 3 times over UCONN-GUEST, deletes the copies and goes back to its hotspot. `uploadtest show` prints the result. At 1 MB per second, an hour of video (450 MB) takes 7.5 minutes.

- **Several cameras at once:** start all of them at the same clock time, `sudo uploadtest run LABEL 14:30`.
- **Through a relay:** add `--via nestrelay`.

### Video file size

Point the camera at something like the inside of a box. This records 10 minutes at 2 pictures a second and 10 minutes at 30:

```bash
nohup sh -c 'cam-sizetest 10 2; cam-sizetest 10 30' > ~/camsize.txt 2>&1 &
```

After 25 minutes, `cat ~/camsize.txt` shows the MB per hour of each. If both are near 450 MB, only a lower bitrate makes the files smaller.

### Battery runtime

1. Charge the power bank full.
2. Turn on the logger, shut down, and move the Pi to the bank:

   ```bash
   sudo systemctl enable runtime-log.service
   sudo poweroff
   ```

3. When the Pi has died, plug it into a wall charger, log in, and read how long it ran and whether the voltage was too low:

   ```bash
   runtime-log show
   sudo systemctl disable --now runtime-log.service
   ```

### Power bank auto-off

Many power banks turn themselves off when nothing draws power. Then the [wake circuit](../src/wake-circuit/) could not start the Pi again.

1. Run the Pi from the bank, log in, and shut it down with `sudo poweroff`.
2. When its light has been off for 10 seconds, unplug the cable at the Pi and leave it in the bank.
3. After 10 minutes, plug it back in. **Does the Pi start without anybody touching the bank?**
4. Repeat with a whole night in between, which is the real case.

### WiFi at a box

Hold the Pi where the camera would sit:

```bash
sudo wifi-survey scan LABEL
sudo wifi-survey test LABEL
wifi-survey show
```

`scan` lists every network the Pi hears, maybe none while it runs its own hotspot. `test` joins UCONN-GUEST for about 2 minutes and checks that it works. Your login drops until then.

## If something goes wrong

**Logging in**

| What you see | What to do |
| --- | --- |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | All Pis share one address on their hotspots. Run `ssh-keygen -R 10.42.0.1` and try again |
| `Permission denied (publickey)` | Password login is off on that card. Log in with a keyboard and screen, then run `echo 'PasswordAuthentication yes' \| sudo tee /etc/ssh/sshd_config.d/00-password.conf` and `sudo systemctl restart ssh` |
| `cameraN.local` is not found | Use the address your phone shows for the Pi |
| The hotspot does not appear | Wait 3 minutes. A test may still be running |

**The scripts and the relay**

| What you see | What to do |
| --- | --- |
| `python3\r: No such file` | The file has Windows line endings. Run `sed -i 's/\r$//' FILE` and install it again |
| "The uplink isn't on a 2.4 GHz channel" | Set the phone's hotspot to 2.4 GHz |
| `nestrelay` never appears | Join A's own hotspot again and read `tail /var/log/nestrelay/relay.log` |
| B is not in `nestrelay status` | The two passwords differ, or B gave up after 10 minutes. On B, run `sudo relayprobe setup 'RELAY-PASSWORD'` and join again |
| B is on the relay but has no internet | A lost its own internet, see `nestrelay status`. It tries again once a minute |

**The camera**

| What you see | What to do |
| --- | --- |
| `No cameras available!` | Shut down, unplug, and push the ribbon cable in again at both ends, contacts toward the board. The Pi only looks for a camera when it starts |
| `Camera frontend has timed out!` | No picture arrives. Push the cable in again, then try another cable, then another camera |
| `symbol lookup error` | The camera programs do not match each other. Upgrade only them: `sudo apt update`, then `apt list --upgradable \| grep -iE 'libcamera\|rpicam\|libpisp'`, then `sudo apt install --only-upgrade` with the names it lists |
| `Failed to create drm preview` | Harmless: there is no screen. Use `--nopreview` |
| `Pipeline handler in use` | Another program has the camera, such as the recording: `sudo systemctl stop autorecord.service` |
| No new file in `videos` | Read the end of `recording_log.txt`. If there is none, read `autorecord_error.log`. `No module named 'cv2'` means that OpenCV is missing (step 4) |

**Uploading**

| What you see | What to do |
| --- | --- |
| An error about a certificate or the time | The clock is wrong. With internet, the Pi sets it within a minute |
| Microsoft asks for an administrator | The university's account does not allow rclone. Use an account made for the project |
