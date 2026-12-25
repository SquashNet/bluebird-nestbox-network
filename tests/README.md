# How the scripts are tested

The scripts are tested in three ways, and only the last one, on real Pis, says how a real radio behaves.

| Way | What is real | What it shows |
| --- | --- | --- |
| **Automated tests** (this folder) | The scripts | They do the right thing with made-up answers from the network |
| **Virtual Pis** (December 2026) | The scripts and Raspberry Pi OS | They really start, join, share, recover and stop |
| **Real Pis** | Everything | Range and speed ([results](../docs/results/)) |

## Automated tests

On Linux or on a Pi with Python 3.9 or later, from the main folder of this repo:

```bash
python3 tests/run.py              # everything, in about 2 minutes
python3 tests/run.py nestrelay    # only the files with "nestrelay" in their name
```

They never touch the real network. Each test copies a script into a temporary folder and runs it there ([harness.py](harness.py)). The files in [fakes](fakes/) stand in for `nmcli`, `iw`, `curl` and the other commands. They answer like the real ones and write down every call. Waiting is faked too, so 10 minutes take no time.

**To add a test,** add a method that starts with `test_` to one of the `test_*.py` files. To make a stand-in fail or answer differently, set one of the switches listed in its first lines, such as `FAKE_NM_UP_FAIL`. Never paste a real address.

## Virtual Pis

In December the scripts ran on two virtual Pis with the real Raspberry Pi OS Lite (32-bit) and simulated WiFi radios (`mac80211_hwsim`). A third radio played UCONN-GUEST, UConn's guest WiFi. This found six errors that the automated tests had missed. All are fixed, and the automated tests now cover them:

1. The relay did not rejoin UCONN-GUEST after it had been gone for a few minutes.
2. The relay could not follow UCONN-GUEST to another channel.
3. After such a change, the relay's own network could stay down.
4. `nestrelay status` without `sudo` showed the cameras without their names.
5. A command sent right after the Pi's "connected" message was lost.
6. `wifi-survey test` tried to join only once, so a box could look as if it had no WiFi. Now it tries three times.

A virtual Pi has no range, speed, power use, real radio or camera. So `cam-sizetest` only has its automated tests, and a stand-in camera played the recording in the demo.

The [LoRa script](../docs/lora.md#how-it-was-tested-so-far) and the program of the [wake circuit](../src/wake-circuit/README.md#what-was-checked) ran in simulators of their boards.
