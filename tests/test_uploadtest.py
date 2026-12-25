"""Tests for src/uploadtest with stand-in commands (no OneDrive, no WiFi).
Nothing here has run on a Pi."""
import os
import unittest

from harness import ScriptTest

HEADER = ("time,host,label,network,run,late_s,ntp_synced,internet,bssid,signal_dbm,tx_rate_mbps,freq_mhz,"
          "bytes,seconds,MB_per_s,Mbit_per_s,status")
WORKER = {"FAKE_SYSTEMD_RUN_EXEC": "^uploadtest-"}


class UploadtestTest(ScriptTest):

    def setUp(self):
        super().setUp()
        self.path = self.install("uploadtest")
        self.csv = self.R + "/var/log/uploadtest/results.csv"
        self.testfile = self.R + "/var/tmp/uploadtest.bin"

    def ready_pi(self):
        """A Pi on its own hotspot with the test file made and the UCONN-GUEST profile saved."""
        os.environ["SUDO_USER"] = "camera14"
        self.nm_seed("rp14", "wlan0", "ap", "rp14")
        self.nm_activate("rp14", "wlan0")
        self.nm_seed("UCONN-GUEST", "wlan0", "infrastructure", "UCONN-GUEST")
        with open(self.testfile, "wb") as f:
            f.write(b"\0" * 200000)

    def last_row(self):
        return self.lines(self.csv)[-1].split(",")

    def test_usage_without_a_command(self):
        self.run_cmd("uploadtest")
        self.assert_rc(1)
        self.assert_has(self.out, "sudo uploadtest run LABEL [HH:MM] [N] [--via NET]")

    def test_run_argument_checks(self):
        self.ready_pi()
        cases = [(["run"], "Give a label"),
                 (["run", "box 92"], "Label: letters, numbers, - and _ only."),
                 (["run", "box,92"], "Label: letters, numbers, - and _ only."),
                 (["run", "lab", "14:30", "3", "extra"], "Too many values."),
                 (["run", "lab", "--via"], "--via needs a network name."),
                 (["run", "lab", "--via="], "--via needs a network name.")]
        cases += [(["run", "lab", t], "Start time must look like 14:30.")
                  for t in ("24:00", "9:30", "14:3", "14-30", "1430")]
        cases += [(["run", "lab", "", n], "Number of runs must be a whole number above 0.")
                  for n in ("0", "00", "000", "x", "1.5", "-1")]
        for args, want in cases:
            self.run_cmd("uploadtest", *args)
            self.assert_rc(1, " ".join(args))
            self.assert_has(self.out, want)
        self.log_lacks("systemd-run")

    def test_run_preconditions(self):
        self.ready_pi()
        self.run_cmd("uploadtest", "run", "lab", FAKE_UID="1000")
        self.assert_rc(1)
        self.assert_has(self.out, "Run it with sudo.")
        del os.environ["SUDO_USER"]
        self.run_cmd("uploadtest", "run", "lab")
        self.assert_rc(1)
        self.assert_has(self.out, "Run it with sudo from your normal login")
        os.environ["SUDO_USER"] = "camera14"
        self.run_cmd("uploadtest", "run", "lab", "--via", "nestrelay")
        self.assert_rc(1)
        self.assert_has(self.out, "No saved WiFi profile named nestrelay. For a relay network, run: "
                                  "sudo uploadtest addnet nestrelay")
        os.remove(self.testfile)
        self.run_cmd("uploadtest", "run", "lab")
        self.assert_rc(1)
        self.assert_has(self.out, "No test file. Run: sudo uploadtest prep")
        self.log_lacks("systemd-run")

    def test_run_starts_the_background_worker(self):
        self.ready_pi()
        self.nm_seed("nestrelay", "wlan0", "infrastructure", "nestrelay")
        self.run_cmd("uploadtest", "run", "relay2A", "15:10", "1", "--via", "nestrelay")
        self.assert_rc(0)
        self.assert_has(self.out, "Test 'relay2A' started")
        self.assert_has(self.out, "uploading through nestrelay")
        self.log_has("--setenv=UPLOADTEST_WORKER=1 --setenv=UPLOADTEST_USER=camera14 %s run relay2A 15:10 1 "
                     "--via nestrelay" % os.path.realpath(self.path))
        self.run_cmd("uploadtest", "run", "directA", "", "1", "--via=nestrelay")
        self.assert_rc(0)
        self.log_has("uploadtest run directA  1 --via nestrelay")

    def test_worker_logs_each_run_to_csv(self):
        self.ready_pi()
        self.run_cmd("uploadtest", "run", "1pi", "", "3", **WORKER)
        self.assert_rc(0)
        rows = self.lines(self.csv)
        self.assertEqual(HEADER, rows[0], "CSV header")
        self.csv_width(self.csv, 17)
        self.assertEqual(3, sum(r.endswith(",ok") for r in rows), "rows with status ok")
        self.file_has(self.csv, ",camera14,1pi,UCONN-GUEST,1,0,yes,204,02:00:00:00:aa:01,-52,65.0,2437.0,200000,")
        self.file_has(self.csv, ",camera14,1pi,UCONN-GUEST,3,0,yes,204,")
        # bytes / seconds: 200000 B in about 0.3 s is well above 0
        for r in rows[1:]:
            f = r.split(",")
            self.assertTrue(float(f[14]) > 0 and float(f[15]) > 0, "MB_per_s and Mbit_per_s should be above 0: " + r)
        self.assertEqual(3, self.log_count_start("rclone copyto %s onedrive:uploadtest/camera14-1pi-" % self.testfile),
                         "uploads")
        self.assertEqual(3, self.log_count_start("rclone deletefile onedrive:uploadtest/camera14-1pi-"), "deletes")
        self.log_has("runuser -u camera14 -- env HOME=%s rclone copyto" % os.environ["HOME"])
        self.log_order("nmcli radio wifi on", "nmcli --wait 45 connection up UCONN-GUEST",
                       "systemctl restart systemd-timesyncd.service", "curl -s -o /dev/null -w %{http_code}",
                       "rclone copyto", "nmcli connection down UCONN-GUEST", "nmcli --wait 30 connection up rp14")
        self.assertEqual("rp14", self.active_on("wlan0"), "own hotspot back")

    def test_worker_through_the_relay_network(self):
        self.ready_pi()
        self.nm_seed("nestrelay", "wlan0", "infrastructure", "nestrelay")
        self.run_cmd("uploadtest", "run", "relayA", "", "1", "--via", "nestrelay", **WORKER)
        self.file_has(self.csv, ",camera14,relayA,nestrelay,1,0,yes,204,")
        self.log_has("nmcli --wait 45 connection up nestrelay")
        self.log_has("nmcli connection down nestrelay")

    def test_worker_instant_upload_logs_no_inf(self):
        # An upload that ends within 0.05 s is logged as 0.0 seconds; the speed columns
        # must stay empty then, not hold "inf" from dividing by zero
        self.ready_pi()
        self.run_cmd("uploadtest", "run", "tiny", "", "1", FAKE_RCLONE_SECS="0", **WORKER)
        row = self.last_row()
        self.assert_lacks(",".join(row), "inf", "speed columns")
        if row[13] == "0.0":
            self.assertEqual(["", "", "ok"], row[14:17], "MB_per_s, Mbit_per_s and status")

    def test_worker_join_failure_row(self):
        self.ready_pi()
        self.run_cmd("uploadtest", "run", "box92", "", "1", FAKE_NM_UP_FAIL="UCONN-GUEST", **WORKER)
        self.csv_width(self.csv, 17)
        self.file_has(self.csv, ",camera14,box92,UCONN-GUEST,0,0,no,,,,,,0,,,,join_failed")
        self.assertEqual(3, self.log_count("connection up UCONN-GUEST"), "join tries")
        self.log_lacks("rclone copyto")
        self.log_has("nmcli --wait 30 connection up rp14")

    def test_worker_rclone_failure_row(self):
        self.ready_pi()
        self.run_cmd("uploadtest", "run", "lab", "", "1", FAKE_RCLONE_RC="7", **WORKER)
        self.csv_width(self.csv, 17)
        self.file_has(self.csv, ",,,rclone_failed_7")
        self.log_lacks("rclone deletefile")

    def test_worker_records_lateness_and_clock_sync(self):
        self.ready_pi()
        self.run_cmd("uploadtest", "run", "late", "00:00", "1", FAKE_NTP="no", **WORKER)
        row = self.last_row()
        self.assertRegex(row[5], r"^[0-9]+$", "late_s should be whole seconds")
        self.assertEqual("no", row[6], "ntp_synced when the clock never synced")
        self.assert_has(self.unit_output("uploadtest-"), "Start time 00:00 passed")

    def test_worker_keeps_an_old_csv_with_other_columns(self):
        self.ready_pi()
        self.write(self.csv, "time,host,label,run,bytes,seconds,MB_per_s,status\nold,row")
        self.run_cmd("uploadtest", "run", "lab", "", "1", **WORKER)
        old = [n for n in os.listdir(os.path.dirname(self.csv)) if n.startswith("results-old-")]
        self.assertTrue(old, "old results file should be kept")
        self.assertEqual(HEADER, self.lines(self.csv)[0], "new header")

    def test_prep_makes_file_profile_and_prints_the_mac(self):
        os.environ["SUDO_USER"] = "camera14"
        self.run_cmd("uploadtest", "prep", "x")
        self.assert_rc(1)
        self.assert_has(self.out, "Size must be a whole number of MB")
        self.write(self.R + "/sys/class/net/wlan0/address", "00:00:00:00:00:10")
        self.run_cmd("uploadtest", "prep", "1")
        self.assert_rc(0)
        self.assertEqual(1048576, os.path.getsize(self.testfile), "test file bytes (1 MiB)")
        self.log_has("nmcli connection add type wifi ifname wlan0 con-name UCONN-GUEST ssid UCONN-GUEST "
                     "autoconnect no 802-11-wireless.cloned-mac-address permanent")
        self.assert_has(self.out, "MAC address to register for UCONN-GUEST: 00:00:00:00:00:10")
        self.assert_lacks(self.out, "looks randomized")
        self.assert_has(self.out, "rclone remote 'onedrive' found for camera14. Ready.")
        self.run_cmd("uploadtest", "prep", "1")
        self.assert_has(self.out, "WiFi profile UCONN-GUEST already exists.")
        self.write(self.R + "/sys/class/net/wlan0/address", "02:00:00:00:00:01")
        self.run_cmd("uploadtest", "prep", "1")
        self.assert_has(self.out, "Warning: that MAC looks randomized.")

    def test_addnet_checks_and_commands(self):
        self.run_cmd("uploadtest", "addnet")
        self.assert_rc(1)
        self.assert_has(self.out, "Give the network name")
        self.run_cmd("uploadtest", "addnet", "my net")
        self.assert_rc(1)
        self.assert_has(self.out, "Network name: letters, numbers, dot, - and _ only.")
        self.run_cmd("uploadtest", "addnet", "nestrelay", "short1")
        self.assert_rc(1)
        self.assert_has(self.out, "A WPA2 password must be 8 to 63 characters.")
        self.run_cmd("uploadtest", "addnet", "nestrelay", "test-relay-pass")
        self.assert_rc(0)
        self.assert_has(self.out, "Saved WiFi profile nestrelay (WPA2, doesn't start at boot).")
        self.log_order("nmcli connection add type wifi ifname wlan0 con-name nestrelay ssid nestrelay autoconnect no "
                       "802-11-wireless.cloned-mac-address permanent",
                       "nmcli connection modify nestrelay wifi-sec.key-mgmt wpa-psk wifi-sec.pmf disable "
                       "wifi-sec.psk test-relay-pass")
        self.run_cmd("uploadtest", "addnet", "OpenNet")
        self.assert_rc(0)
        self.assert_has(self.out, "Saved WiFi profile OpenNet (open network, doesn't start at boot).")
        self.run_cmd("uploadtest", "addnet", "nestrelay", "test-relay-pass")
        self.log_has("nmcli connection delete nestrelay")

    def test_show(self):
        self.run_cmd("uploadtest", "show")
        self.assert_has(self.out, "No results yet.")
        self.write(self.csv, HEADER + "\n2026-11-04 10:00:00,camera14,1pi,UCONN-GUEST,1,0,yes,204,02:00:00:00:aa:01,"
                                      "-52,65.0,2437,104857600,52.4,2.00,16.0,ok")
        self.run_cmd("uploadtest", "show")
        self.assert_has(self.out, "MB_per_s")
        self.assert_has(self.out, "16.0")


if __name__ == "__main__":
    unittest.main()
