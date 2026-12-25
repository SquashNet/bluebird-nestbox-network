"""Tests for src/cam-sizetest with a stand-in picamera2 library (no camera).
The fake writes FAKE_CLIP_BYTES bytes when recording stops, so the arithmetic
can be checked; the numbers are made up, not a measurement.
Nothing here has run on a Pi."""
import unittest

from harness import ScriptTest


class CamSizetestTest(ScriptTest):

    def setUp(self):
        super().setUp()
        self.install("cam-sizetest")
        self.csv = self.R + "/var/tmp/cam-sizetest.csv"

    def test_records_with_a_fixed_frame_rate_and_logs_mb_per_hour(self):
        # 0.001 minutes = 0.06 s. 7500 bytes in 0.06 s = 7500 x 8 / 0.06 = 1,000,000 bit/s,
        # and 7500 / 1e6 x 60 / 0.001 = 450 MB per hour (the 1,000,000 bit/s target).
        self.run_cmd("cam-sizetest", "0.001", "2", FAKE_CLIP_BYTES="7500")
        self.assert_rc(0)
        self.log_has("video_configuration main={'size': (640, 480)} controls={'FrameDurationLimits': (500000, 500000)}")
        self.log_has("start_recording bitrate=1000000 output=%s/var/tmp/cam-sizetest-2fps.h264" % self.R)
        self.log_order("picamera2 start_recording", "picamera2 stop_recording", "picamera2 close")
        rows = self.lines(self.csv)
        self.assertEqual("time,minutes,fps,target_bps,bytes,actual_bps,MB_per_hour", rows[0], "header")
        self.assertEqual("0.001,2,1000000,7500,1000000,450.0", rows[-1].split(",", 1)[1], "row")
        self.assert_has(self.out, "about 450.0 MB per hour (actual 1.00 Mbit/s against a 1.00 Mbit/s target)")

    def test_thirty_fps_sets_the_matching_frame_time(self):
        self.run_cmd("cam-sizetest", "0.001", "30", "2000000")
        self.assert_rc(0)
        self.log_has("'FrameDurationLimits': (33333, 33333)")
        self.log_has("start_recording bitrate=2000000 output=%s/var/tmp/cam-sizetest-30fps.h264" % self.R)
        self.assertEqual(2, len(self.lines(self.csv)), "header plus one row")

    def test_rejects_zero_values(self):
        self.run_cmd("cam-sizetest", "0", "2")
        self.assert_rc(1)
        self.assert_has(self.out, "MINUTES, FPS and BITRATE must all be above 0.")
        self.log_lacks("start_recording")


if __name__ == "__main__":
    unittest.main()
