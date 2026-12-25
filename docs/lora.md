# LoRa: two Pis talking without WiFi

With LoRa, a camera without WiFi could still tell us that it is alive. This radio travels far on little power, but it carries very little: not our video ([why](options-considered.md#lora)), only a line such as "box 20 is on, 24 C, 41 GB free, power ok".

**Status, December 2026:** the team has the boards, LilyGO T-Beams for about $46 each. Our script ran with the boards' real firmware in a simulator. **It has not run on the real boards yet, and no range has been measured.**

![Two Pis, each with a LilyGO T-Beam LoRa board on its USB port, talking by radio](lora-map.svg)

## What you need for each Pi

| Part | Notes |
| --- | --- |
| LilyGO T-Beam, 915 or 923 MHz | The frequency is printed on the silver radio module. A 433 MHz board does not work here: the US band is 902 to 928 MHz |
| Its antenna | Screw it on **before** the board gets power, every time. Sending without it can damage the radio |
| USB cable, micro USB or USB-C | It must carry data. Many charging cables do not |
| Micro USB OTG adapter, which lets the Pi use USB devices | For the Pi's middle port, marked USB. The one at the end is only for power |

The board needs no battery, because it runs from the Pi.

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

5. **Run the line it prints on camera11,** all of it, with the quotes. It starts with `loralink setup 'https://meshtastic.org/e/#`. There is no other pairing: this line gives the second board the same band, speed, channel and secret key. So keep it private.

6. **Test the link.** The first command runs on camera11, the second on camera10. `camera11` stands for the name that `hostname` prints on that Pi:

   ```bash
   loralink listen
   loralink ping camera11
   ```

   A working link prints a line for each ping. This one is from the simulator:

   ```text
    1  camera11 heard us at -90 dBm (SNR 7.0), we heard it at -94 dBm (SNR 6.25), 2.2 s
   ```

   dBm is the strength of the signal, and closer to 0 is stronger. SNR is how far the signal stands above the noise, in dB. LoRa works down to about -17.5 dB at this setting (computed from [these notes](https://www.mobilefish.com/download/lora/lora_part16.pdf)).

7. **Leave it running** on every Pi. It then starts with the Pi, answers the others, and sends its status every 10 minutes. The part after `@` is the login name on that Pi:

   ```bash
   sudo systemctl enable --now loralink@camera10.service
   ```

   A board serves one program at a time, so stop this service before `ping` or `status` on the same Pi: `sudo systemctl stop loralink@camera10.service`.

## Commands

| Command | What it does |
| --- | --- |
| `loralink ping camera11 20 box20` | 20 pings to camera11: how many were lost, and the signal both ways. `box20` is a place name for the log |
| `loralink status camera11` | Time since start, temperature, free storage and power. `all` asks every Pi in range |
| `loralink show` | The last 20 lines of the log, `~/loralink.csv` |

## Test plan

Go in this order and stop at the first test that fails. camera11 runs `loralink listen`, and camera10 sends the pings. 9 of 10 answers are enough, because the next status comes 10 minutes later. Write down the date, the place, what is between the boards, and the last two lines that `ping` prints.

| # | Test | Command | Pass |
| --- | --- | --- | --- |
| 1 | The Pi sees the board | Step 3, on both Pis | One name on each |
| 2 | Setup | Steps 4 and 5 | "Board ready", band US and channel nestbox on both |
| 3 | Desk, 1 m | `loralink ping camera11 20 desk` | 20 of 20 |
| 4 | 50 feet, outside | `loralink ping camera11 20 50ft` | 20 of 20 |
| 5 | Box 3 to box 20, 46 m | `loralink ping camera11 20 box20` | At least 18 of 20 |
| 6 | Box 92 to box 20, 86 m | `loralink ping camera11 20 box92` | At least 18 of 20 |
| 7 | How far it goes | Every 50 m away from box 3: `loralink ping camera11 10 150m` | Note where fewer than 9 of 10 answer |
| 8 | Inside closed nest boxes | Test 5 again | At least 18 of 20. The lost dBm is what the boxes cost |
| 9 | One night | Step 7 on both Pis, for 12 hours | At least 65 of the 72 status lines: `grep -c 'heard,camera11,"status' ~/loralink.csv` |
| 10 | Power | A USB power meter with and without the board, then `runtime-log` | Note both currents |

## What to expect

- **Range:** unknown here. In forests others measured 50 to 250 m, in the open several kilometers ([studies](options-considered.md#lora)).
- **Speed:** about 1,070 bit/s at the board's [default setting](https://meshtastic.org/docs/overview/radio-settings/). A line takes 0.6 to 1 second to send (computed).
- **50 boxes:** a line from each every 10 minutes fills the channel about 8% of the time (computed).
- **Power:** about 70 mA, and 140 mA while sending (one user of the old Meshtastic forum, with old firmware). An idle Pi draws 100 to 120 mA.
- **Passing on:** other boards repeat a status line up to 3 times, so it gets farther but fills more of the channel. They do not repeat pings.
- **Reaching the lab:** not built yet. One Pi on UConn's WiFi could upload its log.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| "No LoRa board on USB" | Try another cable, the middle USB port and the OTG adapter |
| "This board isn't set up yet" | Do step 4 or 5 on this Pi |
| "The board ... doesn't answer" | Another loralink is using it. Stop the service, or close the other window |
| "0 of 10 answered" | Is `loralink listen` running on the other Pi, with the same line from step 5 and its antenna on? Try again at 1 m |
| "No permission to use ..." | Run `sudo usermod -aG dialout $USER` and log in again |

## How it was tested so far

Two copies of the real firmware (Meshtastic 2.7.26) ran with a simulated radio between them, and the script ran on Raspberry Pi OS Lite (32-bit) in a virtual machine. Steps 4 to 7 and the commands worked, also with 30% of the messages lost. The simulator says nothing about range, antennas, cables or power.
