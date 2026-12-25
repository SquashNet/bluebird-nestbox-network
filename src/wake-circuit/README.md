# Wake circuit: ATtiny85 and DS3231

By **Moses C. and Lance M.** It turns a camera back on in the morning, after the Pi has shut itself down for the night. The clock and the chip work with a real Pi, one at a time. **The wake-up itself has only run in a simulator.** Next come the [open points](#open-points) on the real circuit.

A Raspberry Pi can shut down but cannot start itself again. So a small chip that uses almost no power (the ATtiny85) stays awake for it, and a clock with its own coin cell (the DS3231) keeps the time, even with no WiFi.

![Before the Pi shuts down, it tells the clock when to wake it. The chip asks the clock every 8 seconds whether it is time, and then starts the Pi](../../docs/wake-circuit.svg)

1. Before the Pi shuts down, `rtc_alarm.py 6 30` writes the wake time into the clock.
2. The Pi shuts down, and its pin GPIO26 goes low.
3. Every 8 seconds the chip looks at that pin. High means that the Pi is running. Low means that it is off, so the chip asks the clock whether the alarm has gone off. (The team lists the clock board's own alarm pin as a limit, so the chip asks instead.)
4. If it has, the chip pulls the pin GPIO3 low for 0.3 seconds. That starts a Pi that is shut down.
5. After the start, `rtc_alarm.py clear` clears the alarm, so that it does not wake the Pi again after the next shutdown.

How to wire it and put the program on the chip: [build it](build.md).

| File | What it is |
| --- | --- |
| `main.c` | The program on the chip |
| `rtc_alarm.py` | Sets or clears the wake time on the Pi. It takes local time and handles daylight saving |
| `connection_test.py` | Prints a line on the Pi while the chip drives GPIO26 high, to check that wire. Take the line `gpio=26=op,dh` out of `config.txt` while you use it |
| `LED_pi.py`, `LED_attiny.c` | Check the same wire the other way: the chip copies the Pi's signal to leg 6. Typed from the team's slides |

## What was checked

The first three are from the team's slides, which give no dates.

| What | Result | Tried on |
| --- | --- | --- |
| The Pi finds the clock | `i2cdetect` shows 68 | Real Pi (camera15) |
| The chip gets power | 3.3 V, the normal amount | Real chip |
| The Pi reads a signal from the chip (`connection_test.py`) | It printed a line each time the chip switched its pin on | Real Pi and chip |
| The chip reads a signal from the Pi (`LED_pi.py`, `LED_attiny.c`) | It copies the signal. No result from the real chip is noted | Simulator |
| The chip wakes the Pi (`main.c`) | A 0.3 second pulse about every 8 seconds, only when the Pi is off and the alarm has gone off. No pulse while the Pi runs or starts, or if the clock is missing | Simulator |
| The alarm is set right (`rtc_alarm.py`) | In winter, in summer and on both days when the clocks change. The values match what `main.c` reads | A stand-in for the clock |

**GPIO26 is high while the Pi runs,** not low as in the first version. That one used a setting called `gpio-poweroff`, which "also disables the ability to trigger a boot by driving GPIO3 low" ([Raspberry Pi's notes](https://github.com/raspberrypi/firmware/blob/master/boot/overlays/README)). But this is how the circuit wakes the Pi.

## Open points

Try these on the board, in this order. After that, a soldered board replaces the breadboard. The team plans this for winter break.

1. **Does GPIO26 go low after a shutdown?** It should, because the Pi lets go of its pins. Measure pin 37 with a meter.
2. **Does the Pi stay off when no alarm is set?** The chip talks to the clock over the same wire that wakes the Pi, so it might wake it too early. Run `python3 rtc_alarm.py clear`, shut down, and watch for 5 minutes. If the Pi wakes, give the wake signal its own pin (PB4, leg 3) and move the clock to two other Pi pins.
3. **Does it wake at the alarm?** Set an alarm 5 minutes ahead and shut down.
4. **Does the power bank stay on** while the Pi is off? The lab's [may not](../../docs/open-questions.md#before-the-cameras-go-out). This [test](../../docs/field-tests.md#power-bank-auto-off) needs no circuit, so it can come first.
5. **How much does it save?** Measure the current with the Pi off. The Squirrel Kam project saw about 45 mA on an older Zero W that was shut down but still plugged in.

## What it can save

Without this circuit, a Pi that only stops recording from 20:30 to 05:00 still uses about 4.3 to 5.1 Wh every night (computed: 0.10 to 0.12 A × 5 V × 8.5 hours). That current was measured by others on an idle Zero 2 W: Jeff Geerling, and [CNX Software](https://www.cnx-software.com/2021/12/09/raspberry-pi-zero-2-w-power-consumption/), which saw about 187 mA more while it sent over WiFi. The clock needs about 0.11 mA ([datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ds3231.pdf)).

The idea comes from the [Solar Powered Squirrel Kam](https://www.hackster.io/reichley/solar-powered-squirrel-kam-pi-zero-w-updated-797db4), which Sila I. shared.
