"""Stand-in for the Picamera2 library, for tests only. No camera is used.

It records what cam-sizetest asks for in $FAKE_LOG and, when recording stops,
writes FAKE_CLIP_BYTES bytes (default 7500) to the clip file, so the size and
MB per hour arithmetic can be checked.
"""
import os


def _log(text):
    with open(os.environ["FAKE_LOG"], "a") as f:
        f.write("picamera2 " + text + "\n")


class Picamera2:
    def __init__(self):
        self._path = None
        _log("open")

    def create_video_configuration(self, main=None, controls=None):
        _log("video_configuration main=%r controls=%r" % (main, controls))
        return {"main": main, "controls": controls}

    def configure(self, config):
        _log("configure")

    def start_recording(self, encoder, output):
        self._path = output
        _log("start_recording bitrate=%r output=%s" % (encoder.bitrate, output))

    def stop_recording(self):
        with open(self._path, "wb") as f:
            f.write(b"\0" * int(os.environ.get("FAKE_CLIP_BYTES", "7500")))
        _log("stop_recording")

    def close(self):
        _log("close")
