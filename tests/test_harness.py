"""Checks the test harness itself: copies of the scripts must not point at real
system paths, every script must compile, the assertions must catch mismatches,
and the fakes must refuse input the real commands refuse."""
import os
import py_compile
import re
import unittest

from harness import REPO, SCRIPTS, ScriptTest

SYSTEM_PATH = re.compile(r"""["'](/var/log|/var/lib|/var/tmp|/run/|/sys/class|/proc/uptime|/proc/sys)""")


class HarnessTest(ScriptTest):

    def test_every_script_is_python_and_compiles(self):
        for name, rel in SCRIPTS.items():
            path = os.path.join(REPO, rel)
            with open(path) as f:
                self.assertEqual("#!/usr/bin/env python3", f.readline().strip(), name + " shebang")
            py_compile.compile(path, cfile=os.path.join(self.T, name + ".pyc"), doraise=True)

    def test_copies_point_only_into_the_temp_folder(self):
        for name in SCRIPTS:
            path = self.install(name)
            with open(path) as f:
                code = [line for line in f if not line.lstrip().startswith("#")]
            # Drop every path inside the temp folder, then look for system paths
            inside = re.compile(re.escape(self.R) + r"""[^"'\s]*""")
            left = [line.strip() for line in code if SYSTEM_PATH.search(inside.sub("", line))]
            self.assertEqual([], left, name + " copy still has system paths")

    def test_copies_use_the_fake_clock_host_and_user(self):
        for name in ("nestrelay", "relayprobe", "speedcheck", "uploadtest"):
            with open(self.install(name)) as f:
                text = f.read()
            self.assert_has(text, "__import__('nestbox_fakes').sleep(seconds)", name)
            self.assert_lacks(text, "os.geteuid()", name)

    def test_assertions_catch_mismatches(self):
        with self.assertRaises(AssertionError):
            self.assert_has("abc", "x")
        with self.assertRaises(AssertionError):
            self.log_has("no such call")
        with self.assertRaises(AssertionError):
            self.assert_lacks("abc", "b")
        self.assert_has("abc", "b")

    def test_fake_nmcli_refuses_what_nmcli_refuses(self):
        base = ["nmcli", "connection", "add", "type", "wifi", "ifname", "wlan0", "con-name", "x", "ssid", "x"]
        for extra, rc, what in ((["wifi-sec.pskk", "secret123"], 2, "unknown property"),
                                (["802-11-wireless.mode", "access-point"], 2, "bad mode"),
                                (["802-11-wireless.channel", "6"], 2, "channel without band"),
                                (["wifi-sec.key-mgmt", "wpa-psk", "wifi-sec.psk", "short"], 2, "password under 8")):
            self.run_cmd(*(base + extra))
            self.assert_rc(rc, what)
        self.run_cmd("nmcli", "connection", "up", "nothing-saved")
        self.assert_rc(10, "unknown profile")

    def test_fake_sleep_moves_the_fake_clock(self):
        import nestbox_fakes
        nestbox_fakes.sleep(60)
        nestbox_fakes.sleep(5)
        self.assertEqual("1065", self.read(self.R + "/proc/uptime").split(".")[0], "uptime after sleeping 65 s")


if __name__ == "__main__":
    unittest.main()
