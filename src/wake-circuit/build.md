# Build the wake circuit

By **Moses C. and Lance M.** The circuit takes a Pi, about $4 in parts and a breadboard, and the same Pi also puts the program on the chip. The whole circuit has only run in a simulator so far, so go through the [open points](README.md#open-points) afterwards. [How it works](README.md).

## Parts

The chip (ATtiny85) costs about $1, and five clock boards (DS3231) about $14. That makes about $4 for each camera, plus a 10 kΩ resistor, a 0.1 µF capacitor and wires. Some DS3231 boards try to charge their coin cell. For a normal CR2032 cell, remove the charging resistor or diode first ([Arduino forum](https://forum.arduino.cc/t/zs-042-ds3231-rtc-module/268862/1)).

## Wiring

Everything runs on 3.3 V. The Pi's pins are not made for 5 V.

![Pins 1, 3, 5 and 6 of the Pi go to +, D, C and - of the clock, and to legs 8, 5, 7 and 4 of the chip. Pin 37 goes to leg 2. Leg 1 goes to 3.3 V through a 10 kΩ resistor. A 0.1 µF capacitor sits between 3.3 V and ground](wiring.svg)

A dot means that the lines are connected. The pins are not in their real order. The picture is drawn from the table below, and the table comes from the team's own drawing and breadboard map, checked against `main.c`.

| Line | Raspberry Pi | DS3231 | ATtiny85 | To flash: Pi pin |
| --- | --- | --- | --- | --- |
| 3.3 V | pin 1 | + | leg 8 | |
| Ground | pin 6 | - | leg 4 | |
| Data (SDA) | pin 3 (GPIO2) | D | leg 5 (PB0) | 19 instead of 3 |
| Clock (SCL) and wake | pin 5 (GPIO3) | C | leg 7 (PB2) | 23 instead of 5 |
| "The Pi is running" | pin 37 (GPIO26) | | leg 2 (PB3) | |
| Reset | | | leg 1, through a 10 kΩ resistor to 3.3 V | add 22 |
| Only to flash | | | leg 6 (PB1) | add 21 |

On the breadboard, the chip sits across the middle gap in rows 1 to 4, with leg 1 in row 1 on the left. A 0.1 µF capacitor joins 3.3 V and ground close to the chip. The DS3231's + goes straight to 3.3 V, not through the resistor.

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

3. Check that the Pi finds the clock, at address 68:

   ```bash
   sudo apt install -y i2c-tools
   sudo i2cdetect -y 1
   ```

   `UU` in that place is right: the system uses the clock. `68` means that the clock answers, but the first line of step 2 is missing. `--` means that nothing answers: check the wires.

4. Copy `rtc_alarm.py` to the Pi. The library it needs is already there. The first line below sets the next 6:30 as the wake time and shuts down (the lab's cameras restart at 05:00 today, which would be `5 0`). The second is for after every start:

   ```bash
   python3 rtc_alarm.py 6 30 && sudo poweroff
   python3 rtc_alarm.py clear
   ```

The Pi takes its time from the clock at every start, and corrects the clock while it is online. (Read from the system's kernel settings, still to be seen on a board.) To set the clock by hand on a Pi whose time is right, run `sudo apt install -y util-linux-extra`, then `sudo hwclock -w`.

## Put the program on the chip

A Pi can do this, with no other programmer. The `avrdude` line fits the team's wires, but it was not tried with a chip yet.

1. Shut the Pi down and unplug it. Change the wires as in the last column of the [wiring table](#wiring), and start the Pi again.
2. Turn on SPI, the bus for this job, install the tools, build `main.c` (or the test, `LED_attiny.c`) and put it on the chip:

   ```bash
   sudo raspi-config nonint do_spi 0
   sudo apt install -y gcc-avr avr-libc avrdude
   avr-gcc -mmcu=attiny85 -Os -o main.elf main.c
   avr-objcopy -O ihex main.elf main.hex
   sudo avrdude -c linuxspi -P /dev/spidev0.0:/dev/gpiochip0 -p t85 -U flash:w:main.hex
   ```

3. Shut the Pi down, unplug it, and put the wires back.
