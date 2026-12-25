# LoRa: two Pis talking without WiFi

LoRa is a radio signal that travels far on little power but carries very little data. It cannot carry our video ([why](options-considered.md#lora)). It can carry a line such as "box 20 is on, 24 C, 41 GB free, power ok", so in spring we would know which boxes are alive without walking to them.

**Status, December 2026:** the team has the boards, LilyGO T-Beams for about $46 each. The script ran in a virtual machine, with the boards' real firmware in a simulator. **It has not run on the real boards yet, and no range has been measured.**

![Two Pis, each with a LilyGO T-Beam LoRa board on its USB port, talking by radio](lora-map.svg)

## What you need

| For each Pi | Notes |
| --- | --- |
| LilyGO T-Beam, 915 or 923 MHz | The frequency is printed on the silver radio module. The US band is 902 to 928 MHz, so a 433 MHz board does not work here |
| Its antenna | Screw it on **before** the board gets power, every time. Sending without it can damage the radio |
| USB cable, micro USB or USB-C | It must carry data. Many charging cables do not |
| Micro USB OTG adapter, which lets the Pi use USB devices | For the Pi's middle port, marked USB. The one at the end is only for power |
| No battery | The board runs from the Pi. If you add one later: an unprotected flat top 18650, the right way round |

## Set it up, once

1. **Put [Meshtastic](https://meshtastic.org/) on both boards,** free firmware that turns them into text radios. With its antenna on, plug the board into a laptop. In Chrome or Edge, open the [flasher](https://flasher.meshtastic.org), pick **LILYGO T-Beam** and the newest stable version, and flash it with a full erase. If it finds no port, try another cable, then the [USB driver](https://meshtastic.org/docs/getting-started/serial-drivers/esp32/) for the CP210x or CH9102 chip.

2. **Install the script on both Pis.** On the Pi, with internet:

   ```bash
   sudo apt install -y python3-meshtastic
   ```

   On the laptop, joined to the Pi's own hotspot, in the main folder of this repo:

   ```bash
   scp src/loralink src/loralink@.service camera10@10.42.0.1:~/
   ```

   On the Pi:

   ```bash
   sudo install -m 755 loralink /usr/local/bin/
   sudo install -m 644 loralink@.service /etc/systemd/system/
   ```

3. **Plug each board into its Pi,** antenna on. One name should appear, such as `/dev/ttyACM0`. "No such file" for the other one is normal:

   ```bash
   ls /dev/ttyACM* /dev/ttyUSB*
   ```

4. **Make the channel on camera10.** This also names the board after the Pi, sets the US band and turns the board's GPS off:

   ```bash
   loralink setup
   ```

5. **Run the line it prints on camera11,** all of it, with the quotes. It starts with `loralink setup 'https://meshtastic.org/e/#`. It holds the channel's secret key, so keep it private.

6. **Test the link.** The first command runs on camera11, the second on camera10:

   ```bash
   loralink listen
   loralink ping camera11
   ```

   camera11 stands for the name that `hostname` prints on that Pi. A working link prints a line for each ping. This one is from the simulator:

   ```text
    1  camera11 heard us at -90 dBm (SNR 7.0), we heard it at -94 dBm (SNR 6.25), 2.2 s
   ```

7. **Leave it running** on every Pi. It then starts with the Pi. The part after `@` is the login name on that Pi:

   ```bash
   sudo systemctl enable --now loralink@camera10.service
   ```

   The Pi now answers the others and sends its status every 10 minutes. A board serves one program at a time, so stop this service before `ping` or `status` on the same Pi: `sudo systemctl stop loralink@camera10.service`.

## Commands

| Command | What it does |
| --- | --- |
| `loralink ping camera11 20 box20` | 20 pings to camera11: how many were lost, and the signal both ways. `box20` is a place name for the log |
| `loralink status camera11` | Time since start, temperature, free storage, power, and the board's battery if it has one. `all` asks every Pi in range |
| `loralink show` | The last 20 lines of the log, `~/loralink.csv` |

**Reading the signal:** dBm is the strength, and closer to 0 is stronger. SNR is how far the signal stands above the noise, in dB. LoRa works down to about -17.5 dB at this setting (computed from [these notes](https://www.mobilefish.com/download/lora/lora_part16.pdf)).

## Test plan

Go in this order and stop at the first test that fails. camera11 runs `loralink listen`, and camera10 sends the pings.

| # | Test | Command | Pass |
| --- | --- | --- | --- |
| 1 | The Pi sees the board | Step 3, on both Pis | One name on each |
| 2 | Setup | Steps 4 and 5 | "Board ready", band US and channel nestbox on both |
| 3 | Desk, 1 m | `loralink ping camera11 20 desk` | 20 of 20 |
| 4 | 50 feet, outside | `loralink ping camera11 20 50ft` | 20 of 20. WiFi had -49 dBm at [50 feet indoors](results/2026-11-10-relay-distance.md) |
| 5 | Box 3 to box 20, 46 m | `loralink ping camera11 20 box20` | At least 18 of 20 |
| 6 | Box 92 to box 20, 86 m | `loralink ping camera11 20 box92` | At least 18 of 20 |
| 7 | How far it goes | Every 50 m away from box 3: `loralink ping camera11 10 150m` | Note where fewer than 9 of 10 answer |
| 8 | Inside closed nest boxes | Test 5 again | At least 18 of 20. The lost dBm is what the boxes cost |
| 9 | One night | Step 7 on both Pis, for 12 hours | At least 65 of the 72 status lines: `grep -c 'heard,camera11,"status' ~/loralink.csv` |
| 10 | Power | A USB power meter with and without the board, then `runtime-log` | Note both currents |

Write down the date, the place, what is between the boards, and the last two lines that `ping` prints. 9 of 10 is enough, because the next status comes 10 minutes later.

## What to expect

- **Range:** unknown here. In forests others measured 50 to 250 m, in the open several kilometers ([studies](options-considered.md#lora)).
- **Speed:** about 1,070 bit/s at the board's [default setting](https://meshtastic.org/docs/overview/radio-settings/). A line takes 0.6 to 1 second to send (computed). A ping took 2 to 2.4 seconds in the simulator.
- **50 boxes:** a line from each every 10 minutes fills the channel about 8% of the time (computed), more when boards pass lines on.
- **Power:** a user of the old Meshtastic forum, now offline, measured about 70 mA, and 140 mA while sending, with old firmware. An idle Pi draws 100 to 120 mA.
- **Passing on:** other boards repeat a status line up to 3 times, so it gets farther. They do not repeat pings.
- **Reaching the lab:** not built yet. One Pi on UCONN-GUEST could upload its log.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| "No LoRa board on USB" | Try another cable, the middle USB port and the OTG adapter |
| "This board isn't set up yet" | Do step 4 or 5 on this Pi |
| "The board ... doesn't answer" | Another loralink is using it. Stop the service, or close the other window |
| "0 of 10 answered" | Is `loralink listen` running on the other Pi, with the same line from step 5 and its antenna on? Try again at 1 m |
| "No permission to use ..." | Run `sudo usermod -aG dialout $USER` and log in again |

## How it was tested so far

Two copies of the real firmware (Meshtastic 2.7.26) ran with a simulated radio between them, and the script ran on Raspberry Pi OS Lite (32-bit) in a virtual machine. Steps 4 to 7 and the commands worked, also with 30% of the messages lost. This found a bug that made about half of all connections fail on the 32-bit system, and the script now avoids it.

The simulator says nothing about range, antennas, cables or power.
