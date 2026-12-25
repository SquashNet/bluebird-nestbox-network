"""Shared pieces of the stand-in commands, for tests only.

The scripts' test copies call sleep(), hostname() and geteuid() from here instead
of the real ones (tests/harness.py makes that swap), and the fake commands in
tests/fakes use log_call() to write each call to $FAKE_LOG.
"""
import os
import time


def log_call(name, args):
    """Writes one call to the call log the tests read: the command and its arguments."""
    with open(os.environ["FAKE_LOG"], "a") as f:
        f.write(" ".join([name] + list(args)) + "\n")


def sleep(seconds):
    """Returns at once (or after FAKE_SLEEP_REAL real seconds) and moves the fake clock
    in FAKE_UPTIME_FILE (the copy of /proc/uptime the scripts read) forward by the
    seconds asked for, so loops that wait for minutes finish in a moment."""
    n = max(int(seconds), 0)
    path = os.environ.get("FAKE_UPTIME_FILE", "")
    if path and os.path.isfile(path):
        with open(path) as f:
            parts = f.read().split()
        up = int(float(parts[0])) if parts else 0
        idle = parts[1] if len(parts) > 1 else "0.00"
        with open(path + ".tmp", "w") as f:
            f.write("%d.00 %s\n" % (up + n, idle))
        os.replace(path + ".tmp", path)
    real = os.environ.get("FAKE_SLEEP_REAL", "")
    if real:
        time.sleep(float(real))


def hostname():
    """FAKE_HOSTNAME, or camera14."""
    return os.environ.get("FAKE_HOSTNAME", "camera14")


def geteuid():
    """FAKE_UID, or 0 as under sudo, so tests can check both the root and the
    "Run it with sudo." paths."""
    return int(os.environ.get("FAKE_UID", "0"))
