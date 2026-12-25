import os


def findPorts(eliminate_duplicates=False):
    return ["/dev/ttyUSB%d" % n for n in range(int(os.environ.get("FAKE_LORA_PORTS", "1")))]
