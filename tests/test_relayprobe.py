"""Tests for src/relayprobe (the camera Pi side) with stand-in commands.
Nothing here has run on a Pi."""
import os
import unittest

from harness import ScriptTest, free_port

PW = "test-relay-pass"
SPOTS_HEAD = ("time,job,spot,delay_s,seconds,samples,linked_pct,signal_dbm,signal_min_dbm,"
              "signal_max_dbm,link_rate_mbps,ping_loss_pct,ping_ms,speed_mbit,speed_mb,note")


class RelayprobeTest(ScriptTest):

    def install_probe(self):
        """A copy that talks to 127.0.0.1 on a port where nothing listens, so polls fail at once."""
        return self.install("relayprobe", ('RELAY_IP = "192.168.77.1"', 'RELAY_IP = "127.0.0.1"'),
                            ("PORT = 5201", "PORT = %d" % free_port()))

    def camera_pi(self):
        """A camera Pi on its own hotspot that has the nestrelay profile saved."""
        os.environ["FAKE_HOSTNAME"] = "camera10"
        self.nm_seed("rpi10", "wlan0", "ap", "rpi10")
        self.nm_activate("rpi10", "wlan0")
        self.nm_seed("nestrelay", "wlan0", "infrastructure", "nestrelay")

    # ---- usage and setup ----

    def test_usage_without_a_command(self):
        self.install("relayprobe")
        self.run_cmd("relayprobe")
        self.assert_rc(1)
        self.assert_has(self.out, "sudo relayprobe join [MINUTES]")
        self.assert_has(self.out, "sudo relayprobe leave")

    def test_setup_checks_its_password(self):
        self.install("relayprobe")
        self.run_cmd("relayprobe", "setup", PW, FAKE_UID="1000")
        self.assert_rc(1)
        self.assert_has(self.out, "Run it with sudo.")
        self.run_cmd("relayprobe", "setup")
        self.assert_rc(1)
        self.assert_has(self.out, "Give the relay password")
        self.run_cmd("relayprobe", "setup", "short1")
        self.assert_rc(1)
        self.assert_has(self.out, "8 to 63 characters")
        self.log_lacks("connection add")

    def test_setup_saves_a_wpa2_profile_that_never_autostarts(self):
        self.install("relayprobe")
        self.run_cmd("relayprobe", "setup", PW)
        self.assert_rc(0)
        self.assert_has(self.out, "Saved WiFi profile nestrelay (WPA2, doesn't start at boot).")
        self.log_has("nmcli connection add type wifi ifname wlan0 con-name nestrelay ssid nestrelay autoconnect no "
                     "802-11-wireless.cloned-mac-address permanent wifi-sec.key-mgmt wpa-psk wifi-sec.pmf disable "
                     "wifi-sec.psk " + PW)
        self.run_cmd("relayprobe", "setup", PW)
        self.assert_rc(0)
        self.log_has("nmcli connection delete nestrelay")

    # ---- join ----

    def test_join_argument_checks(self):
        self.install("relayprobe")
        for m in ("0", "481", "abc", "-5", "1.5"):
            self.run_cmd("relayprobe", "join", m)
            self.assert_rc(1, "minutes " + m)
            self.assert_has(self.out, "MINUTES must be 1 to 480.")
        self.run_cmd("relayprobe", "join")
        self.assert_rc(1)
        self.assert_has(self.out, "No saved nestrelay network.")
        self.camera_pi()
        self.unit_active("relayprobe-run")
        self.run_cmd("relayprobe", "join")
        self.assert_rc(1)
        self.assert_has(self.out, "Already joined.")
        self.log_lacks("systemd-run")

    def test_join_starts_the_background_worker(self):
        path = self.install("relayprobe")
        self.camera_pi()
        self.run_cmd("relayprobe", "join")
        self.assert_rc(0)
        self.assert_has(self.out, "Joining nestrelay for 90 minutes. Your SSH session drops now.")
        self.log_has("systemd-run --quiet --unit=relayprobe-run --collect --setenv=RELAYPROBE_WORKER=1 %s join 90"
                     % os.path.realpath(path))
        os.remove(self.state + "/systemd/active-relayprobe-run")
        self.run_cmd("relayprobe", "join", "120")
        self.log_has("relayprobe join 120")

    def test_worker_stays_until_time_is_up_then_goes_home(self):
        self.install_probe()
        self.camera_pi()
        self.run_cmd("relayprobe", "join", "1", RELAYPROBE_WORKER="1")
        self.assert_rc(0)
        probe_log = self.R + "/var/log/relayprobe/probe.log"
        link_csv = self.R + "/var/log/relayprobe/link.csv"
        for want in ("Joining nestrelay for 1 minutes (own hotspot: rpi10)", "Joined nestrelay", "Time is up",
                     "Going back to rpi10"):
            self.file_has(probe_log, want)
        self.log_order("nmcli radio wifi on", "nmcli --wait 30 connection up nestrelay",
                       "nmcli connection down nestrelay", "nmcli --wait 30 connection up rpi10")
        self.assertEqual("time,uptime_s,linked,bssid,signal_dbm,tx_rate_mbps,rx_rate_mbps,freq_mhz,ping_ms",
                         self.lines(link_csv)[0], "link.csv header")
        self.csv_width(link_csv, 9)
        self.file_has(link_csv, ",yes,02:00:00:00:aa:01,-52,65.0,72.2,2437.0,")
        self.assertEqual("rpi10", self.active_on("wlan0"), "own hotspot back")
        self.assertFalse(os.path.exists(self.R + "/var/lib/relayprobe/prev"), "prev should be used up")

    def test_worker_gives_up_after_ten_minutes_without_the_relay(self):
        self.install_probe()
        self.camera_pi()
        self.run_cmd("relayprobe", "join", "60", RELAYPROBE_WORKER="1", FAKE_NM_UP_FAIL="nestrelay")
        probe_log = self.R + "/var/log/relayprobe/probe.log"
        self.file_has(probe_log, "Could not join nestrelay (try 3); is the relay Pi running?")
        self.file_has(probe_log, "No relay for 10 minutes")
        self.file_has(probe_log, "Going back to rpi10")
        # 3 first tries, then one every 20 s for 600 s
        n = self.log_count("connection up nestrelay")
        self.assertTrue(30 <= n <= 34, "expected about 33 joins of nestrelay, got %d" % n)
        self.file_has(self.R + "/var/log/relayprobe/link.csv", ",no,,,,,,")
        self.assertEqual("rpi10", self.active_on("wlan0"), "own hotspot back")

    # ---- functions ----

    def test_link_parses_iw_link(self):
        m = self.load("relayprobe")
        self.nm_seed("nestrelay", "wlan0", "infrastructure", "nestrelay")
        self.nm_activate("nestrelay", "wlan0")
        link = m.Link()
        self.assertEqual((True, "02:00:00:00:aa:01", "-52", "65.0", "72.2", "2437.0"),
                         (link.ok, link.bssid, link.sig, link.tx, link.rx, link.freq), "on nestrelay")
        self.nm_seed("Pixel", "wlan0", "infrastructure", "Pixel")
        self.nm_activate("Pixel", "wlan0")
        link = m.Link()
        self.assertEqual((False, "02:00:00:00:aa:01"), (link.ok, link.bssid), "on another network")
        os.remove(self.state + "/nm/active/wlan0")
        link = m.Link()
        self.assertEqual((False, "", ""), (link.ok, link.bssid, link.sig), "not connected")

    def test_stats_gives_count_median_and_range(self):
        m = self.load("relayprobe")
        self.assertEqual((3, "2", "1", "3"), m.stats(["3", "1", "2"]))
        self.assertEqual((4, "2.5", "1", "4"), m.stats(["1", "2", "3", "4"]))
        self.assertEqual((3, "-50", "-54", "-48.5"), m.stats(["-48.5", "-54", "-50"]))
        self.assertEqual((0, "", "", ""), m.stats([]))

    def test_handle_reply_ignores_malformed_jobs(self):
        m = self.load("relayprobe")
        for d in (m.RUN, m.OUT, m.STATE):
            os.makedirs(d, exist_ok=True)
        for answer in ("NONE", "JOB 123 SPOT bad!label 30 0 0", "JOB 124 SPOT P1 5 0 0",
                       "JOB 125 SPOT P1 30 1801 0", "JOB 126 SPOT P1 30 0 21", "JOB 12a SPOT P1 30 0 0"):
            m.handle_reply(answer)
        probe_log = os.path.join(m.OUT, "probe.log")
        self.assertEqual(4, self.read(probe_log).count("Ignored a malformed job"), "malformed jobs logged")
        self.assertFalse(os.path.exists(os.path.join(m.RUN, "stop")), "no stop yet")
        self.assertFalse(os.path.exists(os.path.join(m.OUT, "spots.csv")), "no spot should have run")
        m.handle_reply("JOB 127 LEAVE - 0 0 0")
        self.assertTrue(os.path.exists(os.path.join(m.RUN, "stop")), "LEAVE should ask the worker to stop")
        self.file_has(probe_log, "The relay Pi is stopping")

    # ---- leave, status, show ----

    def test_leave_status_and_show(self):
        self.install("relayprobe")
        self.run_cmd("relayprobe", "leave")
        self.assert_rc(0)
        self.assert_has(self.out, "relayprobe isn't joined; nothing to do.")
        self.unit_active("relayprobe-run")
        self.run_cmd("relayprobe", "leave")
        self.assert_rc(0)
        self.assert_has(self.out, "Leaving nestrelay within a few seconds.")
        self.assertTrue(os.path.exists(self.R + "/run/relayprobe/stop"), "leave should create the stop file")
        self.write(self.R + "/run/relayprobe/end", "2800")
        self.nm_seed("nestrelay", "wlan0", "infrastructure", "nestrelay")
        self.nm_activate("nestrelay", "wlan0")
        self.write(self.R + "/var/lib/relayprobe/outbox", "RESULT camera10 1 P1 x\nRESULT camera10 2 P2 x")
        self.run_cmd("relayprobe", "status")
        self.assert_has(self.out, "Joined: yes, about 30 minutes left")
        self.assert_has(self.out, "Link to the relay Pi: signal -52 dBm, link rate 65.0 Mbit/s, 2437.0 MHz")
        self.assert_has(self.out, "Results waiting to be sent to the relay Pi: 2")
        self.run_cmd("relayprobe", "show")
        self.assert_has(self.out, "No spot results yet.")
        self.write(self.R + "/var/log/relayprobe/spots.csv",
                   SPOTS_HEAD + "\n2026-11-04 10:00:00,101,P1,0,30,15,0,,,,,100,,,,no_link")
        self.run_cmd("relayprobe", "show")
        self.assert_has(self.out, "no_link")
        self.assert_has(self.out, "-")

    def test_leave_and_join_need_root(self):
        self.install("relayprobe")
        for cmd in ("leave", "join"):
            self.run_cmd("relayprobe", cmd, FAKE_UID="1000")
            self.assert_rc(1, cmd)
            self.assert_has(self.out, "Run it with sudo.")


if __name__ == "__main__":
    unittest.main()
