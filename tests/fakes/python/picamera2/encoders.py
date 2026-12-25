"""Stand-in for picamera2.encoders, for tests only."""


class H264Encoder:
    def __init__(self, bitrate=None):
        self.bitrate = bitrate
