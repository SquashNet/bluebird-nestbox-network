# Wake circuit: ATtiny85 and DS3231

By **Moses C. and Lance M.** It turns a camera back on in the morning after the Pi has shut itself down for the night.

A Raspberry Pi can shut down but cannot start itself again. So a small chip that uses almost no power (the ATtiny85) stays awake for it, and a clock with its own coin cell (the DS3231) keeps the time, even with no WiFi.

![Before the Pi shuts down, it tells the clock when to wake it. The chip asks the clock every 8 seconds whether it is time, and then starts the Pi](../../docs/wake-circuit.svg)

**Status:** the clock and the chip were tested with a real Pi, one at a time. The wake-up itself has only run in a simulator. The [open points](#open-points) need the real circuit.

## How it works

1. Before the Pi shuts down, `rtc_alarm.py 6 30` writes the wake time into the clock.
2. The Pi shuts down, and its pin GPIO26 goes low.
3. Every 8 seconds the ATtiny85 looks at that pin. High means that the Pi is running. Low means that it is off, so the ATtiny85 asks the clock whether the alarm has gone off. (The team lists the alarm pin of its clock board, INT/SQW, as a limit. So the chip asks instead.)
4. If it has, the ATtiny85 pulls the pin GPIO3 low for 0.3 seconds. That starts a Pi that is shut down.
5. After the start, `rtc_alarm.py clear` clears the alarm, so that it does not wake the Pi again after the next shutdown.

## Files

| File | What it is |
| --- | --- |
| `main.c` | The program on the ATtiny85 |
| `rtc_alarm.py` | Runs on the Pi and sets or clears the wake time. It takes local time and handles daylight saving |
| `connection_test.py` | Runs on the Pi and prints a line while something drives GPIO26 high, to check that wire. Take the line `gpio=26=op,dh` out of `config.txt` while you use it |
| `LED_pi.py` and `LED_attiny.c` | Check the same wire the other way: the Pi switches GPIO26 on and off every second, and the chip copies it to leg 6. Typed from the team's slides |

## Wiring

From the team's drawing and breadboard map, checked against `main.c`. Everything runs on 3.3 V. The Pi's pins are not made for 5 V.

| Line | Raspberry Pi | DS3231 | ATtiny85 | To flash: Pi pin |
| --- | --- | --- | --- | --- |
| 3.3 V | pin 1 | + | leg 8 | |
| Ground | pin 6 | - | leg 4 | |
| Data (SDA) | pin 3 (GPIO2) | D | leg 5 (PB0) | 19 instead of 3 |
| Clock (SCL) and wake | pin 5 (GPIO3) | C | leg 7 (PB2) | 23 instead of 5 |
| "The Pi is running" | pin 37 (GPIO26) | | leg 2 (PB3) | |
| Reset | | | leg 1, through a 10 kΩ resistor to 3.3 V | add 22 |
| Only to flash | | | leg 6 (PB1) | add 21 |

On the breadboard, the chip sits across the middle gap in rows 1 to 4, with leg 1 in row 1 on the left. Each wire goes into the row of its leg. The rails carry 3.3 V and ground, with a 0.1 µF capacitor between them, close to the chip. The DS3231's + goes straight to 3.3 V, not through the resistor.

## Set up the Pi

1. Turn on I2C, the two-wire bus that the clock uses, and open the settings file:

   ```bash
   sudo raspi-config nonint do_i2c 0
   sudo nano /boot/firmware/config.txt
   ```

2. Add these two lines at the end, save, and restart the Pi. The first tells the Pi about the clock. The second keeps GPIO26 high while the Pi runs:

   ```text
   dtoverlay=i2c-rtc,ds3231
   gpio=26=op,dh
   ```

3. Check that the Pi finds the clock. Its address is 68:

   ```bash
   sudo apt install -y i2c-tools
   sudo i2cdetect -y 1
   ```

   `UU` in that place is right: the system uses the clock. `68` means that the clock answers, but the first line of step 2 is missing. `--` means that nothing answers: check the wires.

4. Copy `rtc_alarm.py` to the Pi. The library it needs is already on Raspberry Pi OS Lite. The first line sets the next 6:30 as the wake time and shuts down (the lab's cameras restart at 05:00 today, which would be `5 0`). The second is for after every start:

   ```bash
   python3 rtc_alarm.py 6 30 && sudo poweroff
   python3 rtc_alarm.py clear
   ```

The Pi takes its time from the clock at every start, and corrects the clock while it is online. (Read from the system's kernel settings, still to be seen on a board.) To set the clock by hand on a Pi whose time is right, run `sudo apt install -y util-linux-extra`, then `sudo hwclock -w`.

## Put the program on the ATtiny85

A Pi can do this, with no other programmer:

1. Shut the Pi down and unplug it. Change the wires as in the last column of the [wiring table](#wiring), and start the Pi again.
2. Turn on SPI, the bus for this job, and install the tools:

   ```bash
   sudo raspi-config nonint do_spi 0
   sudo apt install -y gcc-avr avr-libc avrdude
   ```

3. Build `main.c` (or the test, `LED_attiny.c`) and put it on the chip:

   ```bash
   avr-gcc -mmcu=attiny85 -Os -o main.elf main.c
   avr-objcopy -O ihex main.elf main.hex
   sudo avrdude -c linuxspi -P /dev/spidev0.0:/dev/gpiochip0 -p t85 -U flash:w:main.hex
   ```

4. Shut the Pi down, unplug it, and put the wires back.

The `avrdude` line fits the team's wires, but it was not tried with a chip yet.

## What was checked

| What | Result | Tried on |
| --- | --- | --- |
| The Pi finds the clock | It answers at address 68 | Real Pi (camera15) |
| The chip gets power | 3.3 V, the normal amount | Real chip |
| The Pi reads a signal from the chip (`connection_test.py`) | It printed a line each time the chip switched its pin on | Real Pi and chip |
| The chip reads a signal from the Pi (`LED_pi.py`, `LED_attiny.c`) | It copies the signal. No result from the real chip is noted | Simulator |
| The chip wakes the Pi (`main.c`) | A 0.3 second pulse about every 8 seconds, only when the Pi is off and the alarm has gone off. No pulse while the Pi runs or starts, or if the clock is missing | Simulator |
| The alarm is set right (`rtc_alarm.py`) | In winter, in summer and on both days when the clocks change. The values match what `main.c` reads | A stand-in for the clock |

The first three are from the team's slides, which give no dates.

<details>
<summary><b>Raw output</b></summary>

`sudo i2cdetect -y 1` on camera15:

```text
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
00:                         -- -- -- -- -- -- -- --
10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
20: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
30: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
40: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
50: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
60: -- -- -- -- -- -- -- -- 68 -- -- -- -- -- -- --
70: -- -- -- -- -- -- -- --
```

</details>

**One change from the first version:** GPIO26 is now high while the Pi runs and low when it is off. Before, it was the other way around, with a setting called `gpio-poweroff`. [Raspberry Pi's notes](https://github.com/raspberrypi/firmware/blob/master/boot/overlays/README) say that this setting "also disables the ability to trigger a boot by driving GPIO3 low", which is how this circuit wakes the Pi.

## Open points

Try these on the board, in this order:

1. **Does GPIO26 go low after a shutdown?** It should, because the Pi lets go of its pins. Measure pin 37 with a meter.
2. **Does the Pi stay off when no alarm is set?** The ATtiny85 talks to the clock over the same wire that wakes the Pi, so it might wake the Pi too early. Run `python3 rtc_alarm.py clear`, shut down, and watch for 5 minutes. If the Pi wakes, give the wake signal its own ATtiny85 pin (PB4, leg 3) and move the clock to two other Pi pins.
3. **Does it wake at the alarm?** Set an alarm 5 minutes ahead and shut down.
4. **Does the power bank stay on** while the Pi is off? The lab's [may not](../../docs/open-questions.md#before-the-cameras-go-out). This [test](../../docs/field-tests.md#power-bank-auto-off) needs no circuit, so it can come first.
5. **How much does it save?** Measure the current with the Pi off. The Squirrel Kam project saw about 45 mA on an older Zero W that was shut down but still plugged in.

After that, a soldered board replaces the breadboard. The team plans this for winter break.

## Power numbers

Measured by others on a Zero 2 W, not by us.

| State | Current at 5 V | Source |
| --- | --- | --- |
| Idle | 100 to 120 mA (0.5 to 0.6 W) | Jeff Geerling, [CNX Software](https://www.cnx-software.com/2021/12/09/raspberry-pi-zero-2-w-power-consumption/) |
| Connected to WiFi | about 11 mA more | CNX Software |
| Sending over WiFi | about 187 mA more | CNX Software |
| All four cores busy | about 500 mA | Jeff Geerling |
| The DS3231 by itself | about 0.11 mA | [Datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ds3231.pdf) |

Without this circuit, a Pi that only stops recording from 20:30 to 05:00 still uses about 4.3 to 5.1 Wh every night (computed: 0.10 to 0.12 A × 5 V × 8.5 hours).

**Parts:** about $1 for an ATtiny85 and $14 for five DS3231 boards, so about $4 for each camera, plus the resistor, capacitor and wires. Some DS3231 boards try to charge their coin cell. For a normal CR2032 cell, remove the charging resistor or diode first ([Arduino forum](https://forum.arduino.cc/t/zs-042-ds3231-rtc-module/268862/1)).

The idea comes from the [Solar Powered Squirrel Kam](https://www.hackster.io/reichley/solar-powered-squirrel-kam-pi-zero-w-updated-797db4), which Sila I. shared.
