# Field tests: speed, range and battery

These tests show how fast, how far and how long a camera works at one place. The first two ran on real Pis, the third in part. Nobody has run the other four yet.

| Test | What it answers | Pis | Ran on a real Pi? |
| --- | --- | --- | --- |
| [Internet speed](#internet-speed) | How fast is UConn's guest WiFi at this spot? | 1 | Yes |
| [Range between two Pis](#range-between-two-pis) | How strong and fast is the link at a distance? | 2 | Yes |
| [Upload speed](#upload-speed) | How fast does video reach the cloud? | 1 to 3 | Uploading yes, timing no |
| [Video file size](#video-file-size) | How big is an hour of video? | 1 | No |
| [Battery runtime](#battery-runtime) | How long does a power bank last? | 1 | No |
| [Power bank auto-off](#power-bank-auto-off) | Does the bank turn itself off? | 1 | No |
| [WiFi at a box](#wifi-at-a-box) | Which networks does the Pi hear there? | 1 | No |

Set up each Pi with the [runbook](runbook.md) first. In the commands, `LABEL` is a name you choose for the place, such as `box92`.

Write down each result with the date, the place and what is between the Pis. Finished tests are in [results](results/). [LoRa](lora.md), a radio for short messages, has its own test plan.

## Internet speed

```bash
sudo speedcheck run LABEL
```

This measures UCONN-GUEST, the university's WiFi for guests and registered devices. Your login drops, because the Pi leaves its hotspot. After about 2 minutes, join the hotspot again and run `speedcheck show`:

| Status | Meaning |
| --- | --- |
| `ok` | It joined and measured |
| `join_failed` | The signal is too weak, or the Pi is not registered |
| `no_internet` | A sign-in page is in the way: the Pi is not registered |

One test uses up to 100 MB. `sudo speedcheck here LABEL` measures the network the Pi is already on.

## Range between two Pis

This needs no internet. Start the [relay](get-online.md#relay) on camera A with `none`, and send camera B to it as in step 3 there:

```bash
sudo nestrelay start none 'RELAY-PASSWORD'
```

Put B at a distance. Then, on A:

```bash
sudo nestrelay spot all 50ft
nestrelay results
```

This takes about 45 seconds and gives the signal, the lost pings and the speed from B to A. Step away, because a person blocks the signal. With `--in 120` it starts 2 minutes later, so you can carry B somewhere.

dBm is the strength of the signal. Closer to 0 is stronger:

| Signal at B | What the script calls it |
| --- | --- |
| -67 dBm or closer to 0 | Very good |
| -68 to -70 | Okay |
| -71 to -80 | Not good |
| below -80 | Unusable. Boxes 3 and 92 still joined UConn's WiFi at -83 and -87 |

## Upload speed

This needs the [sign-in to OneDrive](get-online.md#sign-in-to-the-cloud-account). The first command makes a 100 MB test file, once:

```bash
sudo uploadtest prep
sudo uploadtest run LABEL
```

The Pi uploads the file 3 times over UCONN-GUEST, deletes the copies and goes back to its hotspot. `uploadtest show` prints the result. At 1 MB per second, an hour of video (450 MB) takes 7.5 minutes.

- **Several cameras at once:** start all of them at the same clock time, `sudo uploadtest run LABEL 14:30`.
- **Through a relay:** add `--via nestrelay`.

## Video file size

Point the camera at something like the inside of a box. This records 10 minutes at 2 pictures a second and 10 minutes at 30:

```bash
sudo systemctl stop autorecord.service
nohup sh -c 'cam-sizetest 10 2; cam-sizetest 10 30' > ~/camsize.txt 2>&1 &
```

After 25 minutes, `cat ~/camsize.txt` shows the MB per hour of each. If both are near 450 MB, only a lower bitrate (fewer bits for each second of video) makes the files smaller.

## Battery runtime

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

## Power bank auto-off

Many power banks turn themselves off when nothing draws power. Then the [wake circuit](../src/wake-circuit/README.md) could not start the Pi again.

1. Run the Pi from the bank, log in, and shut it down with `sudo poweroff`.
2. When its light has been off for 10 seconds, unplug the cable at the Pi and leave it in the bank.
3. After 10 minutes, plug it back in. **Does the Pi start without anybody touching the bank?**
4. Repeat with a whole night in between, which is the real case.

## WiFi at a box

Hold the Pi where the camera would sit:

```bash
sudo wifi-survey scan LABEL
sudo wifi-survey test LABEL
wifi-survey show
```

`scan` lists every network the Pi hears, maybe none while it runs its own hotspot. `test` joins UCONN-GUEST for about 2 minutes and checks that it works. Your login drops until then.
