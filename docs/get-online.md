# Get a camera online: relay, commands and uploads

A camera without WiFi gets its internet through a second Pi, the **relay**. Then you can check on it from anywhere, and send its video to the cloud. The relay, the commands and the uploads all ran on real Pis. [How it works](how-it-works.md) explains them.

Set up both Pis with the [runbook](runbook.md) first. In the commands, replace:

| Text | With |
| --- | --- |
| `cameraA`, `cameraB` | The relay Pi and the camera Pi |
| `RELAY-PASSWORD` | A password you choose, 8 to 63 characters. Not the one of your NetID, your UConn login |
| `PHONE` | The Pi's name for your phone's hotspot, from `nmcli connection show`. Example: `netplan-wlan0-Pixel` |
| `X` | The last part of camera B's address, from `nestrelay status` |
| `TOPIC` | The random name from step 1 of the [remote commands](#remote-commands) |

On a Mac or Linux laptop, use `curl` in place of `curl.exe`.

## Relay

The relay Pi (camera A) has internet. The camera Pi (camera B) has none and gets it from A.

1. **Prepare both, once.** On A, `nestrelay check` should answer "Yes". On B, save the relay's password:

   ```bash
   sudo relayprobe setup 'RELAY-PASSWORD'
   ```

2. **Start the relay on A.** Your login drops:

   ```bash
   sudo nestrelay start UCONN-GUEST 'RELAY-PASSWORD'
   ```

   UCONN-GUEST is the university's WiFi for guests and registered devices, so A must be [registered](runbook.md#6-register-it-with-uconn). At home, use `PHONE` in its place.

3. **Send B to the relay** for 60 minutes. Its login drops too:

   ```bash
   sudo relayprobe join 60
   ```

4. **Look at it.** Join the WiFi network `nestrelay` on the laptop. A lists B with its address within 2 minutes:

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

## Remote commands

The Pi waits for messages at [ntfy.sh](https://docs.ntfy.sh/subscribe/api/), a free message service.

1. **On the Pi, on its own hotspot,** make a random topic, the secret name of the messages, and start listening. Anyone who knows the topic can send commands, so keep it private:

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

## Sign in to the cloud account

The Pi has no web browser, so you sign in on the laptop. Use an account made only for this project, because anyone who can log in to the Pi can use it.

1. On the laptop, download [rclone](https://rclone.org/downloads/) and open PowerShell in its folder.
2. On the Pi, with internet, run `rclone config`. Choose `n`, name it `onedrive`, and pick the type `onedrive`. Press Enter at the client questions, and answer `n` to "advanced config" and to "web browser".
3. The Pi shows a command that starts with `rclone authorize`. Run it on the laptop as `.\rclone.exe authorize "onedrive"`, sign in, and paste the text it prints into the Pi.
4. Choose type `1`, then the drive, then `y`. `rclone lsd onedrive:` now lists the folders of the account.

For Dropbox, use the name and the type `dropbox`. The steps come from [rclone's own guide](https://rclone.org/remote_setup/).

## Upload video

On the Pi, with internet:

```bash
rclone copy -P --min-age 5m ~/videos onedrive:nestbox
```

This copies every video that is not in the cloud yet. `--min-age 5m` leaves out the one that is still being recorded, which has only been tried on a computer. The [demo](final-demo.md) copied one video at a time.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| "The uplink isn't on a 2.4 GHz channel" | The uplink is the network that A shares. Set the phone's hotspot to 2.4 GHz |
| `nestrelay` never appears | Join A's own hotspot again and read `tail /var/log/nestrelay/relay.log` |
| B is not in `nestrelay status` | The two passwords differ, or B gave up after 10 minutes. On B, run `sudo relayprobe setup 'RELAY-PASSWORD'` and join again |
| B is on the relay but has no internet | A lost its own internet, see `nestrelay status`. It tries again once a minute |
| rclone complains about a certificate or the time | The clock is wrong. With internet, the Pi sets it within a minute |
| Microsoft asks for an administrator | The university's account does not allow rclone. Use an account made for the project |

Trouble with the login or the camera is in the [runbook](runbook.md#if-something-goes-wrong).
