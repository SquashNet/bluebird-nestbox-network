#!/usr/bin/env python3
"""
Set or clear the DS3231 daily wake alarm.

The DS3231 keeps time in UTC (set by `hwclock -w`), but you give this script a
LOCAL wake time. It converts to UTC for you, including daylight saving changes,
because it works out the next occurrence of that local time each time it runs.

Usage:
    rtc_alarm.py 6 30          Wake at the next 06:30 LOCAL time (24-hour clock).
                               Run just before shutdown.
    rtc_alarm.py --utc 11 30   Same, but the time you give is already UTC.
    rtc_alarm.py clear         Clear the alarm flag. Run after boot so the ATtiny
                               stops trying to wake the Pi.

The Pi's timezone must be set correctly (check with `timedatectl`; change with
`sudo timedatectl set-timezone America/New_York`).

The ATtiny85 polls the alarm flag while the Pi is halted and wakes the Pi when
it is set.
"""
import sys
import time
from datetime import datetime, timedelta, timezone

ADDR = 0x68   # DS3231 I2C address

# Convert a normal number (e.g. 30) to the BCD format the DS3231 uses (0x30)
bcd = lambda n: ((n // 10) << 4) | (n % 10)

def local_to_utc(hour, minute, now=None):
    """Return (utc_hour, utc_minute, local_target) for the next local hour:minute.

    "Next" means the soonest time after now. Using the real calendar date for that
    moment means the right UTC offset (daylight saving or not) is applied.
    """
    now = now or datetime.now()                       # naive local time
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)                   # already passed today: use tomorrow
    # mktime treats the naive time as local and handles daylight saving for that date
    utc = datetime.fromtimestamp(time.mktime(target.timetuple()), timezone.utc)
    return utc.hour, utc.minute, target

def set_daily_wake(hour, minute):
    """Program Alarm 1 with a UTC hour and minute, and clear any old flag."""
    from smbus2 import SMBus   # imported here so the time conversion works without the library
    # Bus 1 is the Pi's main I2C bus (GPIO2/GPIO3).
    # force=True is needed because the kernel RTC driver has claimed the DS3231
    # (it shows as UU in i2cdetect); without it, writes fail with "Device or resource busy".
    with SMBus(1, force=True) as b:
        # Alarm 1 registers, starting at 0x07: seconds, minutes, hours, day/date.
        #   seconds = 0, minutes and hours as given (24-hour mode, bit 6 = 0)
        #   Day/date = 0x80: bit 7 is a mask bit, and setting it ignores the
        #   day/date, so the alarm matches hours:minutes:seconds every day.
        b.write_i2c_block_data(ADDR, 0x07, [bcd(0), bcd(minute), bcd(hour), 0x80])

        # Control register (0x0E): 0x05 = INTCN (bit 2) + A1IE (bit 0), i.e.
        # alarm interrupt enabled. The flag in the status register is set when
        # the alarm matches, and that flag is what the ATtiny reads.
        b.write_byte_data(ADDR, 0x0E, 0x05)

        # Status register (0x0F): writing 0 clears the alarm flags (A1F, A2F)
        # and the oscillator-stopped flag, so a stale flag can't wake the Pi
        # the moment it halts.
        b.write_byte_data(ADDR, 0x0F, 0x00)

def clear_flag():
    from smbus2 import SMBus
    with SMBus(1, force=True) as b:
        b.write_byte_data(ADDR, 0x0F, 0x00)   # clear Alarm 1 flag (A1F) and the others

def usage():
    print(__doc__)
    sys.exit(1)

def main(args):
    if args == ["clear"]:
        clear_flag()
        return

    use_utc = False
    if args and args[0] == "--utc":
        use_utc = True
        args = args[1:]
    if len(args) != 2:
        usage()
    try:
        hour, minute = int(args[0]), int(args[1])
    except ValueError:
        usage()
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        print("Hour must be 0-23 and minute 0-59.")
        sys.exit(1)

    if use_utc:
        utc_hour, utc_minute = hour, minute
        print(f"Alarm set for {utc_hour:02d}:{utc_minute:02d} UTC daily")
    else:
        utc_hour, utc_minute, target = local_to_utc(hour, minute)
        print(f"Wake at {target:%Y-%m-%d %H:%M} local "
              f"= alarm {utc_hour:02d}:{utc_minute:02d} UTC")
    set_daily_wake(utc_hour, utc_minute)

if __name__ == "__main__":
    main(sys.argv[1:])
