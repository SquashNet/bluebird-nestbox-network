"""Tests for src/loralink with a stand-in Meshtastic library (tests/fakes/python/meshtastic):
two programs in one temp folder play two Pis with a LoRa board each. They show what the script
does with the answers it gets, not how far a real board reaches."""
import os
import subprocess
import unittest

from harness import REPO, ScriptTest

# The same script with shorter waits
FAST = [("GAP = 3 ", "GAP = 0.1 "), ("WAIT = 15 ", "WAIT = 1.5 "), ("RESTART = 20 ", "RESTART = 0 "),
        ("random.uniform(0, 5)", "random.uniform(0, 0.3)"), ("    time.sleep(2)\n", ""),
        ("        time.sleep(1)\n        return plain", "        return plain")]


class LoralinkTest(ScriptTest):

    def setUp(self):
        super().setUp()
        self.install("loralink", *FAST)
        self.log = os.path.join(self.T, "home", "loralink.csv")

    def set_up_boards(self):
        self.run_cmd("loralink", "setup", FAKE_HOSTNAME="camera10")
        self.assert_rc(0)
        link = self.out.split("loralink setup '")[1].split("'")[0]
        self.run_cmd("loralink", "setup", link, FAKE_HOSTNAME="camera11")
        self.assert_rc(0)

    def start_listener(self, *args):
        """camera11 with loralink listen, until the test ends."""
        env = dict(os.environ, FAKE_HOSTNAME="camera11", HOME=os.path.join(self.T, "home11"))
        os.makedirs(env["HOME"], exist_ok=True)
        p = subprocess.Popen(["loralink", "listen"] + list(args), stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, env=env)
        self.addCleanup(p.stdout.close)
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        self.assert_has(p.stdout.readline(), "camera11 is listening")

    def test_usage_and_argument_checks(self):
        self.run_cmd("loralink")
        self.assert_rc(1)
        self.assert_has(self.out, "loralink ping NAME")
        for args, want in ((("ping", "camera11", "0"), "COUNT must be 1 to 500."),
                           (("ping", "camera11", "5", "box/20"), "PLACE:"),
                           (("ping", "a;b"), "NAME is a hostname"),
                           (("listen", "0"), "MINUTES must be 1 to 1440."),
                           (("setup", "hello"), "LINK is the https://meshtastic.org/")):
            self.run_cmd("loralink", *args)
            self.assert_rc(1)
            self.assert_has(self.out, want)

    def test_setup_makes_a_private_channel_and_the_other_board_joins_it(self):
        self.set_up_boards()
        self.assert_has(self.out, "Board ready: name camera11, band US, channel nestbox.")
        for call in ("board owner camera10 ra10", "board config position", "board config lora",
                     "board channel 0 nestbox key of 32 bytes", "board url"):
            self.log_has(call)

    def test_setup_says_when_the_board_forgot_the_settings(self):
        self.run_cmd("loralink", "setup", FAKE_LORA_FORGETS="1")
        self.assert_rc(1)
        self.assert_has(self.out, "The board didn't keep the settings. Run this again.")

    def test_a_board_without_setup_is_refused(self):
        self.run_cmd("loralink", "status", "camera11")
        self.assert_rc(1)
        self.assert_has(self.out, "This board isn't set up yet")

    def test_no_board_on_usb(self):
        self.run_cmd("loralink", "status", "camera11", FAKE_LORA_PORTS="0")
        self.assert_rc(1)
        self.assert_has(self.out, "No LoRa board on USB.")

    def test_ping_counts_lost_messages_and_logs_both_signals(self):
        self.set_up_boards()
        self.start_listener()
        self.run_cmd("loralink", "ping", "camera11", "4", "box20", FAKE_HOSTNAME="camera10", FAKE_LORA_LOSE="4")
        self.assert_rc(0)
        self.assert_has(self.out, "camera11 heard us at -92 dBm (SNR 6.25), we heard it at -92 dBm (SNR 6.25)")
        self.assert_has(self.out, " 2  no answer")
        self.assert_has(self.out, "3 of 4 answered (25% lost).")
        self.file_has(self.log, ",heard,camera11,pong camera10 ")
        self.file_has(self.log, " -92 6.25,-92,6.25,box20")
        self.assertTrue(all(line.endswith(", 0]") for line in self.lines(self.state + "/air")),
                        "pings and answers are not passed on by other boards")

    def test_ping_without_an_answer(self):
        self.set_up_boards()
        self.run_cmd("loralink", "ping", "camera11", "1", FAKE_HOSTNAME="camera10")
        self.assert_rc(1)
        self.assert_has(self.out, "0 of 1 answered (100% lost).")

    def test_status_and_show(self):
        self.set_up_boards()
        self.write(self.R + "/sys/class/thermal/thermal_zone0/temp", "41234")
        self.start_listener()
        for name in ("camera11", "all"):
            self.run_cmd("loralink", "status", name, FAKE_HOSTNAME="camera10")
            self.assert_rc(0)
            self.assertRegex(self.out, r"camera11: up 0h16m, 41 C, .* GB free.*, board 4\.02 V   \(-92 dBm, SNR 6\.25\)")
        self.run_cmd("loralink", "show")
        self.assert_rc(0)
        self.assert_has(self.out, "sent,camera10,status? camera11")

    def test_listen_sends_its_status_on_its_own(self):
        self.set_up_boards()
        self.start_listener("10")
        self.run_cmd("loralink", "status", "all", FAKE_HOSTNAME="camera10")
        self.file_has(os.path.join(self.T, "home11", "loralink.csv"), ",sent,camera11,\"status up 0h16m")

    def test_service_unit_listens_as_the_login_user(self):
        unit = os.path.join(REPO, "src/loralink@.service")
        for want in ("User=%i", "ExecStart=/usr/local/bin/loralink listen 10", "Restart=always",
                     "WantedBy=multi-user.target"):
            self.file_has(unit, want)


if __name__ == "__main__":
    unittest.main()
