"""Tests for src/nestrelay (the relay Pi side) with stand-in commands.
Nothing here has run on a Pi."""
import os
import stat
import time
import unittest
from datetime import datetime, timedelta

from harness import FIXTURES, ScriptTest

PW = "test-relay-pass"
SPOTS_HEAD = ("time,camera,spot,job,delay_s,seconds,samples,linked_pct,cam_hears_relay_dbm,"
              "cam_min_dbm,cam_max_dbm,relay_hears_cam_dbm,relay_min_dbm,relay_max_dbm,"
              "link_rate_mbps,ping_loss_pct,ping_ms,speed_mbit,speed_mb,camera_time,note")
LINKS_HEAD = ("time,kind,name,mac,ip,signal_dbm,tx_rate_mbps,rx_rate_mbps,inactive_ms,"
              "tx_retries,tx_failed,channel,note")


class NestrelayTest(ScriptTest):

    def setUp(self):
        super().setUp()
        self.log_file = self.R + "/var/log/nestrelay/relay.log"

    def fake_running_relay(self):
        """The state a running relay with a phone uplink leaves behind."""
        R, S = self.R, self.state
        self.nm_seed("rp14", "wlan0", "ap", "rp14")
        self.nm_seed("Pixel", "wlan0", "infrastructure", "Pixel")
        self.nm_activate("Pixel", "wlan0")
        self.write(S + "/iw/if-uap0", "type=__ap\nused")
        self.write(R + "/sys/class/net/uap0/address", "02:00:00:00:00:00")
        self.write(S + "/nm/profiles/nestrelay-ap", "ifname=uap0\nmode=ap\nssid=nestrelay\nband=bg\nchannel=6")
        self.nm_activate("nestrelay-ap", "uap0")
        for d in ("run/nestrelay/jobs", "run/nestrelay/seen", "var/lib/nestrelay"):
            os.makedirs(os.path.join(R, d), exist_ok=True)
        self.write(R + "/run/nestrelay/apif", "uap0")
        self.write(R + "/run/nestrelay/uplink", "Pixel")
        self.write(R + "/var/lib/nestrelay/prev", "rp14")
        self.unit_active("nestrelay-log")
        self.unit_active("nestrelay-server")

    def seen_now(self, host):
        """A camera Pi that polled the relay just now."""
        self.write(self.R + "/run/nestrelay/seen/" + host, "%d" % time.time())

    def own_hotspot(self):
        self.nm_seed("rp14", "wlan0", "ap", "rp14")
        self.nm_activate("rp14", "wlan0")

    def stations(self):
        self.write(self.state + "/iw/stations-uap0", self.read(os.path.join(FIXTURES, "station-dump-uap0.txt")))
        self.write(self.R + "/var/lib/NetworkManager/dnsmasq-uap0.leases",
                   self.read(os.path.join(FIXTURES, "dnsmasq-uap0.leases")))

    # ---- usage and argument checks ----

    def test_usage_without_a_command(self):
        self.install("nestrelay")
        self.run_cmd("nestrelay")
        self.assert_rc(1)
        self.assert_has(self.out, "nestrelay check")
        self.assert_has(self.out, "sudo nestrelay start UPLINK PASSWORD")
        self.assert_lacks(self.out, "/usr/local/bin/nestrelay")

    def test_start_needs_root(self):
        self.install("nestrelay")
        self.run_cmd("nestrelay", "start", "none", PW, FAKE_UID="1000")
        self.assert_rc(1)
        self.assert_has(self.out, "Run it with sudo.")
        self.log_lacks("systemd-run")

    def test_start_argument_errors(self):
        self.install("nestrelay")
        self.nm_seed("Pixel", "wlan0", "infrastructure", "Pixel")
        self.run_cmd("nestrelay", "start")
        self.assert_rc(1)
        self.assert_has(self.out, "Usage: sudo nestrelay start UPLINK PASSWORD")
        self.run_cmd("nestrelay", "start", "none")
        self.assert_rc(1)
        self.assert_has(self.out, "Usage:")
        for ch in ("0", "12", "14", "x", "1.5"):
            self.run_cmd("nestrelay", "start", "none", PW, ch)
            self.assert_rc(1, "channel " + ch)
            self.assert_has(self.out, "CHANNEL must be 1 to 11")
        self.run_cmd("nestrelay", "start", "none", "short1")
        self.assert_rc(1)
        self.assert_has(self.out, "8 to 63 characters")
        self.run_cmd("nestrelay", "start", "none", "p" * 64)
        self.assert_rc(1)
        self.assert_has(self.out, "8 to 63 characters")
        self.run_cmd("nestrelay", "start", "Pixel", PW, "6")
        self.assert_rc(1)
        self.assert_has(self.out, "A channel can only be given with 'none'")
        self.run_cmd("nestrelay", "start", "NoSuchPhone", PW)
        self.assert_rc(1)
        self.assert_has(self.out, "No saved WiFi profile named NoSuchPhone")
        self.log_lacks("systemd-run")

    def test_start_refuses_when_already_running(self):
        self.install("nestrelay")
        self.fake_running_relay()
        self.run_cmd("nestrelay", "start", "none", PW)
        self.assert_rc(1)
        self.assert_has(self.out, "The relay is already running")

    def test_uconn_guest_uplink_prints_its_reminder(self):
        self.install("nestrelay")
        self.nm_seed("UCONN-GUEST", "wlan0", "infrastructure", "UCONN-GUEST")
        self.run_cmd("nestrelay", "start", "UCONN-GUEST", PW)
        self.assert_rc(0)
        self.assert_has(self.out, "relaying UCONN-GUEST needs the relay Pi's MAC address registered with UConn")

    def test_start_keeps_password_off_the_command_line(self):
        self.install("nestrelay")
        self.run_cmd("nestrelay", "start", "none", PW, "3")
        self.assert_rc(0)
        self.assert_has(self.out, "Relay starting on channel 3 with no uplink")
        self.log_has("--setenv=NESTRELAY_WORKER=1")
        self.log_has(" start none - 3")
        self.log_lacks(PW, "the background job's command line")
        pw_file = self.R + "/var/lib/nestrelay/pw"
        self.file_has(pw_file, PW)
        self.assertEqual(0o600, stat.S_IMODE(os.stat(pw_file).st_mode), "password file mode")

    # ---- start none: the relay network alone on wlan0 ----

    def test_start_none_runs_the_expected_commands(self):
        self.install("nestrelay")
        self.own_hotspot()
        self.run_cmd("nestrelay", "start", "none", PW, FAKE_SYSTEMD_RUN_EXEC=r"^nestrelay-[0-9]+$")
        self.assert_rc(0)
        self.log_has("nmcli connection add type wifi ifname wlan0 con-name nestrelay-ap autoconnect no "
                     "ssid nestrelay 802-11-wireless.mode ap 802-11-wireless.band bg "
                     "802-11-wireless.channel 6 wifi-sec.key-mgmt wpa-psk wifi-sec.proto rsn "
                     "wifi-sec.pairwise ccmp wifi-sec.group ccmp wifi-sec.pmf disable wifi-sec.psk %s "
                     "ipv4.method shared ipv4.addresses 192.168.77.1/24 ipv6.method disabled" % PW)
        self.log_order("nmcli radio wifi on", "nmcli connection add", "nmcli --wait 30 connection up nestrelay-ap",
                       "iw dev wlan0 set power_save off", "systemd-run --quiet --unit=nestrelay-log",
                       "systemd-run --quiet --unit=nestrelay-server")
        self.log_lacks("interface add")
        self.log_lacks("curl")
        self.file_has(self.log_file, "Relay up: nestrelay on channel 6 at 192.168.77.1, no uplink")
        self.assertEqual("rp14", self.read(self.R + "/var/lib/nestrelay/prev"), "saved own hotspot")
        self.assertEqual("wlan0", self.read(self.R + "/run/nestrelay/apif"), "relay interface")
        self.assertEqual("none", self.read(self.R + "/run/nestrelay/uplink"), "uplink file")
        self.assertFalse(os.path.exists(self.R + "/var/lib/nestrelay/pw"),
                         "the password file should be deleted once read")
        self.assertEqual("nestrelay-ap", self.active_on("wlan0"), "active on wlan0")

    def test_start_none_failure_goes_back_to_own_hotspot(self):
        self.install("nestrelay")
        self.own_hotspot()
        self.run_cmd("nestrelay", "start", "none", PW, FAKE_SYSTEMD_RUN_EXEC=r"^nestrelay-[0-9]+$",
                     FAKE_NM_UP_FAIL="nestrelay-ap")
        self.file_has(self.log_file, "The relay network did not start")
        self.file_has(self.log_file, "Going back to rp14")
        self.log_has("nmcli --wait 30 connection up rp14")
        self.log_lacks("unit=nestrelay-log")
        self.assertFalse(os.path.exists(self.R + "/run/nestrelay/apif"), "apif should be removed after a failed start")

    # ---- start UPLINK: client on wlan0, relay network on uap0 ----

    def start_pixel(self, **env):
        self.install("nestrelay")
        self.own_hotspot()
        self.nm_seed("Pixel", "wlan0", "infrastructure", "Pixel")
        return self.run_cmd("nestrelay", "start", "Pixel", PW, FAKE_SYSTEMD_RUN_EXEC=r"^nestrelay-[0-9]+$", **env)

    def test_start_uplink_runs_the_expected_commands(self):
        self.start_pixel(FAKE_UPLINK_FREQ="2462")
        self.assert_rc(0)
        self.assert_has(self.out, "Relay starting through Pixel")
        self.log_order("nmcli --wait 45 connection up Pixel", "iw dev wlan0 set power_save off",
                       "nmcli device set wlan0 autoconnect no",
                       "iw dev wlan0 interface add uap0 type __ap addr 02:00:00:00:00:00", "ip link set uap0 down",
                       "ip link set uap0 address 02:00:00:00:00:00", "nmcli device set uap0 managed yes",
                       "nmcli device set uap0 autoconnect no", "nmcli connection add type wifi ifname uap0",
                       "nmcli --wait 30 connection up nestrelay-ap", "iw dev uap0 set power_save off",
                       "--interface wlan0 http://connectivitycheck.gstatic.com/generate_204", "unit=nestrelay-log")
        self.log_has("ifname uap0 con-name nestrelay-ap autoconnect no ssid nestrelay 802-11-wireless.mode ap "
                     "802-11-wireless.band bg 802-11-wireless.channel 11 ")
        self.file_has(self.log_file, "Uplink Pixel joined on channel 11, address 192.168.50.23/24")
        self.file_has(self.log_file, "Relay up: nestrelay on channel 11 at 192.168.77.1, uplink Pixel, "
                                     "internet check HTTP 204")
        self.assertEqual("uap0", self.read(self.R + "/run/nestrelay/apif"), "relay interface")
        self.assertEqual("Pixel", self.active_on("wlan0"), "uplink stays on wlan0")
        self.assertEqual("nestrelay-ap", self.active_on("uap0"), "relay network on uap0")

    def test_start_uplink_rejoins_when_adding_uap0_drops_it(self):
        self.start_pixel(FAKE_IW_ADD_DROPS_UPLINK="1")
        self.file_has(self.log_file, "The uplink dropped when uap0 was added; rejoining")
        self.assertEqual(2, self.log_count("connection up Pixel"), "joins of the uplink")
        self.file_has(self.log_file, "Relay up: nestrelay on channel 6")

    def test_start_uplink_on_5ghz_is_refused(self):
        self.start_pixel(FAKE_UPLINK_FREQ="5180")
        self.file_has(self.log_file, "The uplink isn't on a 2.4 GHz channel")
        self.log_lacks("interface add")
        self.log_has("nmcli --wait 30 connection up rp14")

    def test_start_uplink_that_never_joins_goes_back(self):
        self.start_pixel(FAKE_NM_UP_FAIL="Pixel")
        self.assertEqual(3, self.log_count("connection up Pixel"), "tries")
        self.file_has(self.log_file, "Could not join Pixel")
        self.file_has(self.log_file, "Going back to rp14")
        self.log_lacks("interface add")

    def test_start_uplink_when_uap0_cannot_be_added(self):
        self.start_pixel(FAKE_IW_ADD_FAIL="1")
        self.file_has(self.log_file, "Could not add uap0")
        self.log_has("nmcli --wait 30 connection up rp14")
        self.log_lacks("con-name nestrelay-ap")

    def test_start_uplink_relay_network_fails_and_cleans_up(self):
        self.start_pixel(FAKE_NM_UP_FAIL="nestrelay-ap")
        self.file_has(self.log_file, "The relay network did not start")
        self.log_order("iw dev wlan0 interface add uap0", "iw dev uap0 del", "nmcli --wait 30 connection up rp14")
        self.assertFalse(os.path.exists(self.state + "/iw/if-uap0"), "uap0 should be deleted")

    # ---- check: can this radio be a client and an AP at once? ----

    def check(self, fixture):
        self.install("nestrelay")
        os.environ["FAKE_IW_LIST"] = os.path.join(FIXTURES, fixture)
        self.run_cmd("nestrelay", "check")

    def test_check_managed_and_ap_combination(self):
        self.check("iw-list-sta-ap.txt")
        self.assert_rc(0)
        self.assert_has(self.out, "#{ managed } <= 1, #{ AP } <= 1, total <= 2, #channels <= 1")
        self.assert_has(self.out, "Yes: one combination allows a client (managed) and an AP at the same time.")

    def test_check_p2p_firmware_combinations(self):
        self.check("iw-list-p2p.txt")
        self.assert_rc(0)
        self.assert_has(self.out, "#{ managed } <= 1, #{ AP } <= 1, #{ P2P-client } <= 1, "
                                  "#{ P2P-device } <= 1, total <= 4, #channels <= 1")
        self.assert_has(self.out, "#{ AP } <= 4, total <= 4, #channels <= 1, STA/AP BI must match")
        self.assert_has(self.out, "Yes:")

    def test_check_without_an_ap_combination(self):
        self.check("iw-list-no-ap.txt")
        self.assert_rc(1)
        self.assert_has(self.out, "#{ managed } <= 1, #{ P2P-device } <= 1, #{ P2P-client, P2P-GO } <= 1, "
                                  "total <= 3, #channels <= 1")
        self.assert_has(self.out, "No combination allows a client and an AP together")
        self.assert_lacks(self.out, "Yes:")

    def test_check_without_any_combinations(self):
        self.check("iw-list-none.txt")
        self.assert_rc(1)
        self.assert_has(self.out, "iw list shows no interface combinations")

    def test_check_judges_wlan0_radio_not_a_usb_adapter(self):
        # With a USB WiFi adapter plugged in, "iw list" shows two radios. The relay is
        # always built on wlan0's radio, so check must judge that radio only.
        self.check("iw-list-two-radios.txt")
        self.assert_rc(1)
        self.assert_has(self.out, "No combination allows a client and an AP together")
        self.assert_lacks(self.out, "Yes:")
        self.log_has("iw phy phy0 info")

    def test_check_uses_iw_list_when_the_radio_name_is_unknown(self):
        os.remove(self.R + "/sys/class/net/wlan0/phy80211/name")
        self.check("iw-list-sta-ap.txt")
        self.assert_rc(0)
        self.assert_has(self.out, "Yes:")
        self.log_has("iw list")

    # ---- uplink channel and relay address ----

    def test_uplink_channel_from_link_frequency(self):
        m = self.load("nestrelay")
        self.nm_seed("Pixel", "wlan0", "infrastructure", "Pixel")
        self.nm_activate("Pixel", "wlan0")
        for f, want in ((2412, 1), (2417, 2), (2437, 6), (2462, 11), (2472, 13), (2484, 14), (5180, 0), (5745, 0)):
            os.environ["FAKE_UPLINK_FREQ"] = str(f)
            os.environ.pop("FAKE_IW_FREQ_INT", None)
            self.assertEqual(want, m.uplink_channel(), "channel for freq: %d.0" % f)
            os.environ["FAKE_IW_FREQ_INT"] = "1"
            self.assertEqual(want, m.uplink_channel(), "channel for freq: %d" % f)
        os.remove(self.state + "/nm/active/wlan0")
        self.assertEqual(0, m.uplink_channel(), "channel when not connected")

    def test_relay_mac_is_local_and_differs_from_wlan0(self):
        m = self.load("nestrelay")
        for mac, want in (("02:00:00:00:00:01", "02:00:00:00:00:00"), ("00:00:00:00:00:10", "02:00:00:00:00:11"),
                          ("02:00:00:00:00:ff", "02:00:00:00:00:fe")):
            self.write(self.R + "/sys/class/net/wlan0/address", mac)
            self.assertEqual(want, m.relay_mac(), "relay address for " + mac)

    def test_client_rows_join_leases_and_station_dump(self):
        m = self.load("nestrelay")
        self.write(self.state + "/iw/if-uap0", "type=__ap")
        self.stations()
        self.assertEqual([["02:00:00:00:00:02", "camera10", "192.168.77.23", "-48", "65.0", "72.2", "1210", "12", "0"],
                          ["02:00:00:00:00:03", "", "192.168.77.57", "-71", "26.0", "39.0", "50", "3", "1"]],
                         m.client_rows("uap0"))

    # ---- spot ----

    def test_spot_argument_checks(self):
        self.install("nestrelay")
        self.fake_running_relay()
        for args, want in ((["spot"], "Usage: sudo nestrelay spot CAMERA|all LABEL"),
                           (["spot", "camera10"], "Usage:"),
                           (["spot", "camera 10", "P1"], "CAMERA is a hostname like camera10, or all."),
                           (["spot", "camera10", "P 1"], "LABEL: up to 32 letters"),
                           (["spot", "camera10", "x" * 33], "LABEL: up to 32 letters"),
                           (["spot", "camera10", "P1", "9"], "SECONDS must be 10 to 300."),
                           (["spot", "camera10", "P1", "301"], "SECONDS must be 10 to 300."),
                           (["spot", "camera10", "P1", "30", "--in", "1801"], "--in must be 0 to 1800 seconds."),
                           (["spot", "camera10", "P1", "30", "--in"], "--in needs a number of seconds."),
                           (["spot", "camera10", "P1", "30", "extra"], "Too many values.")):
            self.run_cmd("nestrelay", *args)
            self.assert_rc(1, " ".join(args))
            self.assert_has(self.out, want)
        self.run_cmd("nestrelay", "spot", "camera10", "P1", FAKE_UID="1000")
        self.assert_rc(1)
        self.assert_has(self.out, "Run it with sudo.")

    def test_spot_needs_a_running_relay_and_server(self):
        self.install("nestrelay")
        self.run_cmd("nestrelay", "spot", "camera10", "P1")
        self.assert_rc(1)
        self.assert_has(self.out, "The relay isn't running.")
        self.fake_running_relay()
        os.remove(self.state + "/systemd/active-nestrelay-server")
        self.run_cmd("nestrelay", "spot", "camera10", "P1")
        self.assert_rc(1)
        self.assert_has(self.out, "The spot test server isn't running")
        self.unit_active("nestrelay-server")
        self.run_cmd("nestrelay", "spot", "all", "P1")
        self.assert_rc(1)
        self.assert_has(self.out, "No camera Pi has checked in during the last 30 s.")

    def test_spot_queues_a_job_and_reports_no_result(self):
        self.install("nestrelay")
        self.fake_running_relay()
        self.seen_now("camera10")
        self.run_cmd("nestrelay", "spot", "camera10", "P1-10m", "20", "--in", "5")
        self.assert_rc(0)
        self.assert_has(self.out, "Asked camera10 to measure at P1-10m: 20 s of signal and ping")
        self.assert_has(self.out, "It starts in 5 s")
        self.assert_has(self.out, "camera10 at P1-10m: no result yet.")
        folder = self.R + "/run/nestrelay/jobs/camera10"
        jobs = [n for n in os.listdir(folder) if n.endswith(".job")]
        self.assertEqual(1, len(jobs), "one job file")
        job_id, kind, label, secs, delay, slot, created = self.read(os.path.join(folder, jobs[0])).split()
        self.assertRegex(job_id, r"^[0-9]{15}$", "job id should be 15 digits")
        self.assertEqual("SPOT P1-10m 20 5 0", " ".join([kind, label, secs, delay, slot]), "job fields")
        self.assertRegex(created, r"^[0-9]+$", "job creation time")

    def test_spot_all_gives_each_camera_pi_its_own_slot(self):
        self.install("nestrelay")
        self.fake_running_relay()
        self.seen_now("camera10")
        self.seen_now("camera11")
        self.write(self.R + "/run/nestrelay/seen/camera12", "1000")
        self.run_cmd("nestrelay", "spot", "all", "P0-1m")
        self.assert_rc(0)
        self.assert_has(self.out, "Asked camera10 camera11 to measure")
        slots = []
        for host in ("camera10", "camera11"):
            folder = self.R + "/run/nestrelay/jobs/" + host
            job = next(n for n in os.listdir(folder) if n.endswith(".job"))
            slots.append(self.read(os.path.join(folder, job)).split()[5])
        self.assertEqual(["0", "1"], slots, "speed test slots")
        self.assertFalse(os.path.isdir(self.R + "/run/nestrelay/jobs/camera12"),
                         "camera12 checked in long ago and should get no job")

    # ---- results, show, status ----

    def test_print_result_words(self):
        m = self.load("nestrelay")
        self.write(self.R + "/var/log/nestrelay/spots.csv", "\n".join([
            SPOTS_HEAD,
            "2026-11-04 10:00:00,camera10,A,101,0,30,15,100,-60,-62,-58,-55,-57,-53,65,0,2.1,18.4,11.5,2026-11-04T10:00:00,",
            "2026-11-04 10:01:00,camera10,B,102,0,30,15,100,-69,-70,-68,,,,52,3,2.4,12.1,7.6,2026-11-04T10:01:00,",
            "2026-11-04 10:02:00,camera10,C,103,0,30,15,80,-75,-79,-72,,,,26,10,4.0,,,2026-11-04T10:02:00,speed_failed",
            "2026-11-04 10:03:00,camera10,D,104,0,30,15,40,-85,-88,-82,,,,6.5,60,9.9,,,2026-11-04T10:03:00,",
            "2026-11-04 10:04:00,camera10,E,105,0,30,15,0,,,,,,,,100,,,,2026-11-04T10:04:00,no_link"]))

        def words(job_id):
            import contextlib
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                found = m.print_result(job_id)
            return found, buf.getvalue()

        self.assert_has(words("101")[1], "signal very good; link rate 65 Mbit/s; ping loss 0%, 2.1 ms; "
                                         "speed to relay 18.4 Mbit/s")
        self.assert_has(words("101")[1], "camera hears relay -60 dBm (-62 to -58), relay hears camera -55 dBm, "
                                         "linked 100% of the time")
        self.assert_has(words("102")[1], "signal okay")
        self.assert_has(words("102")[1], "relay hears camera ? dBm")
        self.assert_has(words("103")[1], "signal not good")
        self.assert_has(words("103")[1], "note: speed_failed")
        self.assert_has(words("104")[1], "signal unusable")
        self.assert_has(words("105")[1], "camera10 at E: no link to the relay during the 30 s measurement")
        self.assertFalse(words("999")[0], "an unknown job id should fail")

    def test_results_table(self):
        self.install("nestrelay")
        self.run_cmd("nestrelay", "results")
        self.assert_has(self.out, "No spot results yet.")
        self.write(self.R + "/var/log/nestrelay/spots.csv", SPOTS_HEAD + "\n" +
                   "2026-11-04 10:00:00,camera10,P1,101,0,30,15,100,-60,-62,-58,,,,65,0,2.1,18.4,11.5,2026-11-04T10:00:00,")
        self.run_cmd("nestrelay", "results")
        self.assert_rc(0)
        for want in ("cam_dBm", "camera10", "-60", "18.4"):
            self.assert_has(self.out, want)

    def test_show_summarises_recent_link_rows(self):
        self.install("nestrelay")
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        old = (datetime.now() - timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M:%S")
        self.write(self.R + "/var/log/nestrelay/links.csv", "\n".join([
            LINKS_HEAD,
            old + ",client,camera10,02:00:00:00:00:02,192.168.77.23,-30,65.0,72.2,10,0,0,6,",
            now + ",client,camera10,02:00:00:00:00:02,192.168.77.23,-50,65.0,72.2,10,0,0,6,",
            now + ",client,camera10,02:00:00:00:00:02,192.168.77.23,-54,58.5,72.2,10,0,0,6,",
            now + ",client,camera10,02:00:00:00:00:02,192.168.77.23,-52,65.0,72.2,10,0,0,6,",
            now + ",uplink,Pixel,02:00:00:00:aa:01,192.168.50.23,-61,65.0,72.2,,,,6,",
            now + ",client,,02:00:00:00:00:03,192.168.77.57,,,,,,,6,"]))
        self.run_cmd("nestrelay", "show", "10")
        self.assert_rc(0)
        self.assert_has(self.out, "client  camera10           -52 dBm (-54 to -50), link rate 65 Mbit/s, 3 of 3 samples")
        self.assert_has(self.out, "uplink  Pixel              -61 dBm (-61 to -61)")
        self.assert_has(self.out, "client  02:00:00:00:00:03  no signal reading in 1 samples")
        self.run_cmd("nestrelay", "show", "0")
        self.assert_rc(1)
        self.assert_has(self.out, "MINUTES must be a whole number above 0.")

    def test_status_of_a_running_relay(self):
        self.install("nestrelay")
        self.fake_running_relay()
        self.seen_now("camera10")
        self.stations()
        self.run_cmd("nestrelay", "status")
        self.assert_rc(0)
        for want in ("network Pixel", "frequency 2437.0 MHz", "ssid nestrelay", "type AP", "channel 6 (2437 MHz)",
                     "devices connected: 2",
                     "camera10         192.168.77.23   02:00:00:00:00:02  signal -48 dBm",
                     "camera Pis running relayprobe (checked in within 30 s): camera10",
                     "link log: active, spot test server: active",
                     "wlan0 traffic since boot: sent 12 MB, received 34 MB"):
            self.assert_has(self.out, want)

    def test_status_without_sudo_takes_names_from_the_link_log(self):
        self.install("nestrelay")
        self.fake_running_relay()
        self.stations()
        os.remove(self.R + "/var/lib/NetworkManager/dnsmasq-uap0.leases")      # only root can read it
        self.write(self.R + "/var/log/nestrelay/links.csv", LINKS_HEAD + "\n2026-12-17 14:00:05,client,camera10,"
                   "02:00:00:00:00:02,192.168.77.23,-48,65.0,72.2,1210,12,0,6,")
        self.run_cmd("nestrelay", "status", FAKE_UID="1000")
        self.assert_rc(0)
        self.assert_has(self.out, "camera10         192.168.77.23   02:00:00:00:00:02  signal -48 dBm")

    # ---- stop ----

    def test_stop_sends_camera_pis_home_and_restores(self):
        self.install("nestrelay")
        self.fake_running_relay()
        self.seen_now("camera10")
        self.run_cmd("nestrelay", "stop", FAKE_SYSTEMD_RUN_EXEC="^nestrelay-stop-")
        self.assert_rc(0)
        self.assert_has(self.out, "Stopping.")
        for want in ("Sending camera Pis back to their hotspots: camera10", "1 camera Pi(s) didn't hear it",
                     "Going back to rp14", "Relay stopped"):
            self.file_has(self.log_file, want)
        self.log_order("systemctl stop nestrelay-log.service nestrelay-server.service",
                       "nmcli connection down nestrelay-ap", "iw dev uap0 del",
                       "nmcli device set wlan0 autoconnect yes", "nmcli --wait 30 connection up rp14")
        self.assertFalse(os.path.exists(self.R + "/run/nestrelay/apif"), "apif should be gone")
        self.assertFalse(os.path.exists(self.R + "/var/lib/nestrelay/prev"), "prev should be used up")
        self.assertEqual("rp14", self.active_on("wlan0"), "own hotspot back on wlan0")

    # ---- worker-only commands ----

    def test_service_commands_need_the_worker_flag(self):
        self.install("nestrelay")
        self.run_cmd("nestrelay", "logloop")
        self.assert_rc(1)
        self.assert_has(self.out, "This runs as the nestrelay-log service.")
        self.run_cmd("nestrelay", "server")
        self.assert_rc(1)
        self.assert_has(self.out, "This runs as the nestrelay-server service.")

    def test_logloop_logs_links_and_rejoins_a_lost_uplink(self):
        self.install("nestrelay")
        self.fake_running_relay()
        self.stations()
        open(self.state + "/iw/link-down-wlan0", "w").close()
        self.run_for(4, "nestrelay", "logloop", FAKE_SLEEP_REAL="0.05", NESTRELAY_WORKER="1")
        links = self.R + "/var/log/nestrelay/links.csv"
        self.assertEqual(LINKS_HEAD, self.lines(links)[0], "links.csv header")
        self.csv_width(links, 13)
        self.file_has(links, ",uplink,Pixel,,,,,,,,,,down")
        self.file_has(self.log_file, "Uplink Pixel lost for 30 s; trying to rejoin")
        self.file_has(self.log_file, "Uplink rejoined on channel 6")
        self.file_has(links, ",uplink,Pixel,02:00:00:00:aa:01,192.168.50.23,-52,65.0,72.2,,,,6,")
        self.file_has(links, ",client,camera10,02:00:00:00:00:02,192.168.77.23,-48,65.0,72.2,1210,12,0,6,")
        self.file_has(links, ",client,,02:00:00:00:00:03,192.168.77.57,-71,26.0,39.0,50,3,1,6,")
        self.assertEqual(6, sum(line.endswith(",down") for line in self.lines(links)), "down rows before the rejoin")

    def test_logloop_follows_the_uplink_to_another_channel(self):
        self.install("nestrelay")
        self.fake_running_relay()
        open(self.state + "/iw/link-down-wlan0", "w").close()
        self.run_for(4, "nestrelay", "logloop", FAKE_SLEEP_REAL="0.05", NESTRELAY_WORKER="1",
                     FAKE_NM_ONE_CHANNEL="1", FAKE_NM_AP_ONCE="1", FAKE_NM_WIFI="other,Pixel",
                     FAKE_UPLINK_FREQ="2412")
        self.file_has(self.log_file, "Relay network back on channel 1")
        self.log_order("nmcli --wait 30 connection up Pixel", "iw dev uap0 del",
                       "nmcli --wait 45 connection up Pixel", "iw dev wlan0 interface add uap0 type __ap",
                       "nmcli connection modify nestrelay-ap 802-11-wireless.channel 1",
                       "nmcli --wait 30 connection up nestrelay-ap")

    def test_logloop_starts_a_stopped_relay_network_again(self):
        self.install("nestrelay")
        self.fake_running_relay()
        os.remove(self.state + "/nm/active/uap0")
        self.run_for(4, "nestrelay", "logloop", FAKE_SLEEP_REAL="0.05", NESTRELAY_WORKER="1",
                     FAKE_NM_AP_ONCE="1")
        self.file_has(self.log_file, "Relay network back on channel 6")
        self.assertEqual("nestrelay-ap", self.active_on("uap0"), "relay network")
        self.log_lacks("connection up Pixel")

    def test_logloop_keeps_the_relay_network_up_while_the_uplink_is_gone(self):
        self.install("nestrelay")
        self.fake_running_relay()
        open(self.state + "/iw/link-down-wlan0", "w").close()
        self.run_for(4, "nestrelay", "logloop", FAKE_SLEEP_REAL="0.05", NESTRELAY_WORKER="1",
                     FAKE_NM_UP_FAIL="Pixel", FAKE_NM_WIFI="other")
        self.file_has(self.log_file, "Uplink rejoin failed: Pixel is not on the air")
        self.log_lacks("iw dev uap0 del")
        self.assertEqual("nestrelay-ap", self.active_on("uap0"), "relay network still up")


if __name__ == "__main__":
    unittest.main()
