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

## What comes next

The camera records. Now [get it online](get-online.md), [test it](field-tests.md), or add the [wake circuit](../src/wake-circuit/README.md), which should turn it off at night and on again in the morning.

## If something goes wrong

**Logging in**

| What you see | What to do |
| --- | --- |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | All Pis share one address on their hotspots. Run `ssh-keygen -R 10.42.0.1` and try again |
| `Permission denied (publickey)` | Password login is off on that card. Log in with a keyboard and screen, then run `echo 'PasswordAuthentication yes' \| sudo tee /etc/ssh/sshd_config.d/00-password.conf` and `sudo systemctl restart ssh` |
| `cameraN.local` is not found | Use the address your phone shows for the Pi |
| The hotspot does not appear | Wait 3 minutes. A test may still be running |

**The scripts and the camera**

| What you see | What to do |
| --- | --- |
| `python3\r: No such file` | The script has Windows line endings. Run `sed -i 's/\r$//' FILE` and install it again |
| `No cameras available!` | Shut down, unplug, and push the ribbon cable in again at both ends, contacts toward the board. The Pi only looks for a camera when it starts |
| `Camera frontend has timed out!` | No picture arrives. Push the cable in again, then try another cable, then another camera |
| `symbol lookup error` | The camera programs do not match each other. Upgrade only them: `sudo apt update`, then `apt list --upgradable \| grep -iE 'libcamera\|rpicam\|libpisp'`, then `sudo apt install --only-upgrade` with the names it lists |
| `Failed to create drm preview` | Harmless: there is no screen. Use `--nopreview` |
| `Pipeline handler in use` | Another program has the camera, such as the recording: `sudo systemctl stop autorecord.service` |
| No new file in `videos` | Read the end of `recording_log.txt`. If there is none, read `autorecord_error.log`. `No module named 'cv2'` means that OpenCV is missing (step 4) |
