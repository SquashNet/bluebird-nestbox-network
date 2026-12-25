"""Tests for src/runtime-log and runtime-log.service with a stand-in
vcgencmd and a fake clock. Nothing here has run on a Pi."""
import os
import unittest

from harness import REPO, ScriptTest


class RuntimeLogTest(ScriptTest):

    def setUp(self):
        super().setUp()
        self.install("runtime-log")
        self.boot_file = self.R + "/var/log/runtime-log/boot-0a1b2c3d.csv"

    def run_logger(self, **env):
        """Runs the logger loop for about a second; each fake one-minute sleep moves the
        fake uptime forward a minute, so every row is one more minute."""
        self.run_for(1.5, "runtime-log", FAKE_SLEEP_REAL="0.05", **env)

    def test_show_without_runs(self):
        self.run_cmd("runtime-log", "show")
        self.assert_rc(0)
        self.assert_has(self.out, "No runs yet.")

    def test_logger_writes_one_row_a_minute_per_boot_file(self):
        self.run_logger()
        rows = self.lines(self.boot_file)
        self.assertEqual("wall_time,uptime_min,throttled", rows[0], "header")
        self.csv_width(self.boot_file, 3)
        self.assertEqual("16,0x0", rows[1].split(",", 1)[1], "first row: 1000 s of uptime is minute 16")
        self.assertEqual("17,0x0", rows[2].split(",", 1)[1], "second row one minute later")
        self.assertGreaterEqual(len(rows), 5, "expected several rows in a second of fake minutes")

    def test_show_reports_minutes_and_undervoltage(self):
        self.run_logger(FAKE_THROTTLED="0x50005")
        self.run_cmd("runtime-log", "show")
        self.assert_rc(0)
        last = self.lines(self.boot_file)[-1].split(",")[1]
        self.assert_has(self.out, "first line")
        self.assert_has(self.out, "  %s  yes" % last)

    def test_show_flags_only_undervoltage_bits(self):
        path = self.R + "/var/log/runtime-log/boot-11111111.csv"
        for value, want in (("0x0", "no"), ("0x1", "yes"), ("0x10000", "yes"), ("0x50005", "yes"),
                            ("0x20000", "no"), ("0x80008", "no"), ("na", "unknown")):
            self.write(path, "wall_time,uptime_min,throttled\n2026-11-04 10:00:00,1,%s\n2026-11-04 10:01:00,2,%s"
                       % (value, value))
            self.run_cmd("runtime-log", "show")
            self.assert_has(self.out, "       2  " + want, "throttled " + value)

    def test_show_lists_runs_by_time(self):
        for boot, day in (("ffff0000", "04"), ("00001111", "06"), ("88882222", "05")):
            self.write(self.R + "/var/log/runtime-log/boot-%s.csv" % boot,
                       "wall_time,uptime_min,throttled\n2026-11-%s 10:00:00,1,0x0" % day)
        self.run_cmd("runtime-log", "show")
        self.assert_rc(0)
        days = [line[8:10] for line in self.out.splitlines() if line.startswith("2026-")]
        self.assertEqual(["04", "05", "06"], days, "oldest run first; the file names are random boot IDs")

    def test_service_unit_runs_the_installed_logger(self):
        unit = os.path.join(REPO, "src/runtime-log.service")
        for want in ("ExecStart=/usr/local/bin/runtime-log", "Restart=on-failure", "WantedBy=multi-user.target"):
            self.file_has(unit, want)


if __name__ == "__main__":
    unittest.main()
