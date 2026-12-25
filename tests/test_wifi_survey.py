"""Tests for src/wifi-survey with stand-in iw, nmcli, ping and curl.
The outbound SSH and NTP checks are pointed at 127.0.0.1 in the test copy,
so no test reaches the internet. Nothing here has run on a Pi."""
import os
import unittest

from harness import ScriptTest

WORKER = {"FAKE_SYSTEMD_RUN_EXEC": "^wifi-survey-"}


class WifiSurveyTest(ScriptTest):

    SUBS = (('SSH_CHECK = ("github.com", 22)', 'SSH_CHECK = ("127.0.0.1", 9)'),
            ('NTP_CHECK = ("pool.ntp.org", 123)', 'NTP_CHECK = ("127.0.0.1", 9)'))

    def setUp(self):
        super().setUp()
        self.install("wifi-survey", *self.SUBS)
        self.scan_csv = self.R + "/var/log/wifi-survey/scan.csv"
        self.test_csv = self.R + "/var/log/wifi-survey/test.csv"

    def ready_pi(self):
        self.nm_seed("rp14", "wlan0", "ap", "rp14")
        self.nm_activate("rp14", "wlan0")
        self.nm_seed("UCONN-GUEST", "wlan0", "infrastructure", "UCONN-GUEST")

    def test_usage_without_a_command(self):
        self.run_cmd("wifi-survey")
        self.assert_rc(1)
        self.assert_has(self.out, "sudo wifi-survey scan SITE")
        self.assert_has(self.out, "wifi-survey show")

    def test_site_label_checks(self):
        for args, want in ((["scan"], "Give a site label"),
                           (["scan", "box 92"], "must not contain spaces or commas"),
                           (["scan", "box,92"], "must not contain spaces or commas")):
            self.run_cmd("wifi-survey", *args)
            self.assert_rc(1, " ".join(args))
            self.assert_has(self.out, want)
        self.run_cmd("wifi-survey", "scan", "box92", FAKE_UID="1000")
        self.assert_rc(1)
        self.assert_has(self.out, "Run it with sudo.")

    def test_verdict_thresholds(self):
        m = self.load("wifi-survey", *self.SUBS)
        for dbm, want in (("", "not heard"), (-60, "very good"), (-67, "very good"), (-68, "okay"), (-70, "okay"),
                          (-71, "weak, unreliable"), (-80, "weak, unreliable"), (-81, "very weak, may not join")):
            self.assertEqual(want, m.verdict(dbm), "verdict for %s" % dbm)

    def test_scan_parses_iw_scan_and_logs_csv(self):
        self.run_cmd("wifi-survey", "scan", "HBH-07")
        self.assert_rc(0)
        rows = self.lines(self.scan_csv)
        self.assertEqual("time,site,round,ssid,bssid,channel,signal_dbm", rows[0], "scan.csv header")
        self.csv_width(self.scan_csv, 7)
        # 4 fresh networks per round, 3 rounds; OldNet was last seen 26.7 s ago and is skipped
        self.assertEqual(12, len(rows) - 1, "rows")
        self.file_has(self.scan_csv, ',"HBH-07",1,"UCONN-GUEST",02:00:00:00:aa:01,6,-63')
        self.file_has(self.scan_csv, ',"HBH-07",3,"UCONN-GUEST",02:00:00:00:aa:02,11,-78')
        self.file_has(self.scan_csv, ',"HBH-07",2,"Field Station",02:00:00:00:cc:01,6,-85')
        self.assert_lacks(self.read(self.scan_csv), "OldNet", "a network last seen over 20 s ago should be skipped")
        self.assert_has(self.out, "Networks heard: 4")
        self.assert_has(self.out, "Verdict: strongest UCONN-GUEST signal -63 dBm, very good.")
        self.assert_has(self.out, "Next: sudo wifi-survey test HBH-07")

    def test_scan_falls_back_to_networkmanager_when_iw_is_busy(self):
        self.run_cmd("wifi-survey", "scan", "box92", FAKE_IW_SCAN_FAIL="1")
        self.assert_rc(0)
        self.log_has("nmcli device wifi rescan ifname wlan0")
        self.log_has("iw dev wlan0 scan dump")
        self.assert_has(self.out, "Verdict: strongest UCONN-GUEST signal -63 dBm")

    def test_scan_suggests_the_join_test_for_a_very_weak_signal(self):
        """Boxes 3 and 92 joined at -83 and -87 dBm, so a very weak signal is worth a try."""
        weak = os.path.join(self.T, "weak-scan.txt")
        self.write(weak, "BSS 02:00:00:00:aa:01(on wlan0)\n\tfreq: 2437.0\n\tsignal: -87.00 dBm\n\tSSID: UCONN-GUEST")
        self.run_cmd("wifi-survey", "scan", "box92", FAKE_IW_SCAN=weak)
        self.assert_rc(0)
        self.assert_has(self.out, "signal -87 dBm, very weak, may not join.")
        self.assert_has(self.out, "Next: sudo wifi-survey test box92")

    def test_scan_quotes_labels_that_look_like_formulas(self):
        self.run_cmd("wifi-survey", "scan", "-box92")
        self.file_has(self.scan_csv, ",\"'-box92\",1,")

    def test_test_worker_joins_checks_and_goes_back(self):
        self.ready_pi()
        self.run_cmd("wifi-survey", "test", "box92", **WORKER)
        self.assert_rc(0)
        self.log_has("systemd-run --quiet --unit=wifi-survey-")
        self.csv_width(self.test_csv, 15)
        self.file_has(self.test_csv, ',"box92",yes,')
        self.file_has(self.test_csv, ",02:00:00:00:aa:01,-52,65.0,192.168.50.23/24,0,2.050,204,yes,no,no,")
        self.log_has("ping -c 20 -i 0.5 -W 2 -q 192.168.50.1")
        self.log_order("nmcli --wait 45 connection up UCONN-GUEST", "nmcli connection down UCONN-GUEST",
                       "nmcli --wait 30 connection up rp14")
        self.assert_has(self.unit_output("wifi-survey-"), "signal -52 dBm (very good)")

    def test_test_worker_records_a_failed_join(self):
        self.ready_pi()
        self.run_cmd("wifi-survey", "test", "box92", FAKE_NM_UP_FAIL="UCONN-GUEST", **WORKER)
        self.csv_width(self.test_csv, 15)
        self.file_has(self.test_csv, ',"box92",no,')
        self.assert_has(self.unit_output("wifi-survey-"), "Joining UCONN-GUEST (try 3)")
        self.log_has("nmcli --wait 30 connection up rp14")

    def test_show(self):
        self.run_cmd("wifi-survey", "show")
        self.assert_has(self.out, "No results yet.")
        self.run_cmd("wifi-survey", "scan", "HBH-07")
        self.run_cmd("wifi-survey", "show")
        self.assert_has(self.out, "Latest scan rows for UCONN-GUEST:")
        self.assert_has(self.out, "02:00:00:00:aa:01")
        self.assert_lacks(self.out, "UCONN-SECURE")


if __name__ == "__main__":
    unittest.main()
