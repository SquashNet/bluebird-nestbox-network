"""Tests for src/speedcheck with a stand-in curl (no network is used).
The fake download runs at 20 Mbit/s and the fake upload at 8 Mbit/s, so the
expected numbers below are worked out from those rates, not measured.
Nothing here has run on a Pi."""
import os
import unittest

from harness import ScriptTest

HEADER = ("time,label,network,run,ntp_synced,internet,bssid,signal_dbm,tx_rate_mbps,freq_mhz,server,"
          "latency_ms,down_mbit,down_mb,up_mbit,up_mb,status")
WORKER = {"FAKE_SYSTEMD_RUN_EXEC": "^speedcheck-"}


class SpeedcheckTest(ScriptTest):

    def setUp(self):
        super().setUp()
        self.path = self.install("speedcheck")
        self.csv = self.R + "/var/log/speedcheck/results.csv"

    def ready_pi(self):
        self.nm_seed("rp14", "wlan0", "ap", "rp14")
        self.nm_activate("rp14", "wlan0")
        self.nm_seed("UCONN-GUEST", "wlan0", "infrastructure", "UCONN-GUEST")

    def test_usage_without_a_command(self):
        self.run_cmd("speedcheck")
        self.assert_rc(1)
        self.assert_has(self.out, "sudo speedcheck run LABEL [N] [--via NET]")

    def test_run_argument_checks(self):
        self.ready_pi()
        for args, want in ((["run"], "Give a label"),
                           (["run", "lab 2"], "Label: up to 32 letters, numbers, - and _."),
                           (["run", "x" * 33], "Label: up to 32 letters"),
                           (["run", "lab", "2", "3"], "Too many values."),
                           (["run", "lab", "--via"], "--via needs a network name.")):
            self.run_cmd("speedcheck", *args)
            self.assert_rc(1, " ".join(args))
            self.assert_has(self.out, want)
        for n in ("0", "11", "x", "1.5"):
            self.run_cmd("speedcheck", "run", "lab", n)
            self.assert_rc(1, "N " + n)
            self.assert_has(self.out, "N must be 1 to 10.")
        self.run_cmd("speedcheck", "run", "lab", FAKE_UID="1000")
        self.assert_rc(1)
        self.assert_has(self.out, "Run it with sudo.")
        self.run_cmd("speedcheck", "run", "lab", "--via", "Pixel")
        self.assert_rc(1)
        self.assert_has(self.out, "No saved WiFi profile named Pixel.")
        self.log_lacks("systemd-run")

    def test_run_starts_the_background_worker(self):
        self.ready_pi()
        self.run_cmd("speedcheck", "run", "lab", "3")
        self.assert_rc(0)
        self.assert_has(self.out, "Reconnect to the Pi's hotspot in about 4 minutes")
        self.log_has("systemd-run --quiet --unit=speedcheck-")
        self.log_has("--setenv=SPEEDCHECK_WORKER=1 %s run lab 3 --via UCONN-GUEST" % os.path.realpath(self.path))

    def test_worker_logs_a_full_result(self):
        self.ready_pi()
        self.run_cmd("speedcheck", "run", "lab", "2", **WORKER)
        self.assert_rc(0)
        self.assertEqual(HEADER, self.lines(self.csv)[0], "CSV header")
        self.csv_width(self.csv, 17)
        # 20 Mbit/s for 14.95 s after the 0.05 s set-up: 37375000 bytes, 20.0 Mbit/s.
        # Upload: the 1 MB probe takes 1 s at 8 Mbit/s, so the main upload is 10 MB: 8.0 Mbit/s.
        # Latency: connect 0.020870 s minus name lookup 0.004121 s = 16.7 ms.
        self.file_has(self.csv, ",lab,UCONN-GUEST,1,yes,204,02:00:00:00:aa:01,-52,65.0,2437.0,EWR,16.7,20.0,37.4,8.0,10.0,ok")
        self.file_has(self.csv, ",lab,UCONN-GUEST,2,yes,204,")
        self.assert_has(self.unit_output("speedcheck-"),
                        "lab (UCONN-GUEST): download 20.0 Mbit/s, upload 8.0 Mbit/s, latency 16.7 ms, "
                        "signal -52 dBm, server EWR, ok")
        self.log_order("nmcli --wait 45 connection up UCONN-GUEST", "systemctl restart systemd-timesyncd.service",
                       "generate_204", "__down?bytes=0", "__down?bytes=50000000", "__up",
                       "nmcli connection down UCONN-GUEST", "nmcli --wait 30 connection up rp14")
        upfile = self.R + "/var/tmp/speedcheck-up.bin"
        self.assertLess(os.stat(upfile).st_blocks, 100, "the upload file should be sparse (nothing written to the card)")

    def test_worker_without_open_internet(self):
        self.ready_pi()
        self.run_cmd("speedcheck", "run", "lab", FAKE_HTTP_CODE="302", **WORKER)
        self.csv_width(self.csv, 17)
        self.file_has(self.csv, ",lab,UCONN-GUEST,0,yes,302,,,,,,,,,,,no_internet")
        self.log_lacks("__down")

    def test_worker_join_failure(self):
        self.ready_pi()
        self.run_cmd("speedcheck", "run", "lab", FAKE_NM_UP_FAIL="UCONN-GUEST", **WORKER)
        self.csv_width(self.csv, 17)
        self.file_has(self.csv, ",lab,UCONN-GUEST,0,no,,,,,,,,,,,,join_failed")

    def test_download_failure_is_recorded(self):
        self.ready_pi()
        self.run_cmd("speedcheck", "run", "lab", FAKE_DOWN_FAIL="1", **WORKER)
        self.csv_width(self.csv, 17)
        self.file_has(self.csv, ",EWR,16.7,,,8.0,10.0,down_failed_7_http000")

    def test_slow_upload_that_times_out_still_counts(self):
        self.ready_pi()
        # 0.3 Mbit/s: the 1 MB probe hits its 20 s limit after about 747750 bytes
        self.run_cmd("speedcheck", "run", "lab", FAKE_UP_MBIT="0.3", **WORKER)
        self.file_has(self.csv, ",0.3,0.7,ok")

    def test_here_tests_the_current_network(self):
        self.nm_seed("Pixel", "wlan0", "infrastructure", "Pixel")
        self.nm_activate("Pixel", "wlan0")
        self.run_cmd("speedcheck", "here", "phone")
        self.assert_rc(0)
        self.assert_has(self.out, "Testing on Pixel: about 30 s...")
        self.assert_has(self.out, "phone (Pixel): download 20.0 Mbit/s, upload 8.0 Mbit/s")
        self.file_has(self.csv, ",phone,Pixel,1,,204,02:00:00:00:aa:01,")
        self.log_lacks("connection up")

    def test_here_without_internet_says_so(self):
        self.nm_seed("rp14", "wlan0", "ap", "rp14")
        self.nm_activate("rp14", "wlan0")
        self.run_cmd("speedcheck", "here", "box92", FAKE_HTTP_CODE="000")
        self.assert_rc(1)
        self.assert_has(self.out, "No open internet here (HTTP 000; 204 means open).")
        self.csv_width(self.csv, 17)
        self.file_has(self.csv, ",box92,rp14,0,,000,,,,,,,,,,,no_internet")

    def test_setup_creates_the_profile_and_prints_the_mac(self):
        self.run_cmd("speedcheck", "setup")
        self.assert_rc(0)
        self.log_has("nmcli connection add type wifi ifname wlan0 con-name UCONN-GUEST ssid UCONN-GUEST "
                     "autoconnect no 802-11-wireless.cloned-mac-address permanent")
        self.assert_has(self.out, "MAC address to register for UCONN-GUEST: 02:00:00:00:00:01")
        self.assert_has(self.out, "Warning: that MAC looks randomized.")

    def test_show(self):
        self.run_cmd("speedcheck", "show")
        self.assert_has(self.out, "No results yet.")
        self.write(self.csv, HEADER + "\n2026-11-04 10:00:00,lab,UCONN-GUEST,0,yes,302,,,,,,,,,,,no_internet")
        self.run_cmd("speedcheck", "show")
        self.assert_has(self.out, "no_internet")
        self.assert_has(self.out, "-")


if __name__ == "__main__":
    unittest.main()
