"""Tests for the demo scripts in src/demo, with stand-in nmcli, systemctl, getent,
rclone and rpicam-hello. The card and the Pi are two temp folders. Nothing here
has run on a Pi."""
import os
import re
import shutil
import unittest

from harness import REPO, SCRIPTS, ScriptTest


class DemoTest(ScriptTest):

    def setUp(self):
        super().setUp()
        self.card = os.path.join(self.T, "card")
        shutil.copytree(os.path.join(REPO, "src/demo"), self.card)
        for name in ("nestrelay", "relayprobe", "speedcheck", "cmdlisten"):
            shutil.copy(os.path.join(REPO, SCRIPTS[name]), self.card)
        os.environ["NESTBOX_TEST_ROOT"] = self.R
        os.environ["SUDO_USER"] = "camera10"
        self.conf = self.R + "/etc/nestbox-demo.conf"
        self.card_signin = os.path.join(self.card, "rclone.conf")
        self.pi_signin = self.R + os.environ["HOME"] + "/.config/rclone/rclone.conf"
        camera = os.path.join(self.T, "bin/rpicam-hello")
        self.write(camera, "#!/bin/sh\necho '0 : imx708_wide_noir [4608x2592 10-bit RGGB]'")
        os.chmod(camera, 0o755)

    def install_sh(self, command):
        self.run_cmd("bash", os.path.join(self.card, "install.sh"), command)

    def test_check_leaves_the_dropbox_sign_in_on_the_card(self):
        self.write(self.conf, "ROLE=camera\nUSER_NAME=camera10")
        self.write(self.card_signin, "[dropbox]\ntype = dropbox")
        self.install_sh("check")
        self.assert_rc(0)
        self.file_has(self.card_signin, "[dropbox]", "the sign-in on the card")
        self.assertFalse(os.path.exists(self.pi_signin), "check wrote the sign-in to the Pi")
        self.assert_has(self.out, "the Dropbox sign-in is still on the card")

    def test_camera_setup_moves_the_dropbox_sign_in_to_the_pi(self):
        self.nm_seed("rpi10", "wlan0", "ap", "rpi10")
        self.nm_activate("rpi10", "wlan0")
        self.nm_seed("nestrelay", "wlan0", "infrastructure", "nestrelay")
        self.write(self.card_signin, "[dropbox]\r\ntype = dropbox\r")
        self.install_sh("camera")
        self.assert_rc(0)
        self.assertEqual("[dropbox]\ntype = dropbox", self.read(self.pi_signin))
        self.assertEqual(0o600, os.stat(self.pi_signin).st_mode & 0o777, "only the user may read it")
        self.assertFalse(os.path.exists(self.card_signin), "the sign-in should be gone from the card")
        self.assert_has(self.out, "camera found: imx708_wide_noir")
        self.assert_has(self.out, "rclone remote 'dropbox' is set up for camera10")
        self.file_has(self.conf, "HOTSPOT=rpi10")

    def test_a_missing_sign_in_names_the_step_that_makes_it(self):
        self.write(self.conf, "ROLE=camera\nUSER_NAME=camera10\nDROPBOX_REMOTE=dropbox")
        steps = re.split(r"\nSTEP (\d)\. ", self.read(os.path.join(self.card, "README.txt")))
        makes_it = [n for n, text in zip(steps[1::2], steps[2::2]) if "rclone.exe config create" in text]
        self.assertEqual(1, len(makes_it), "one step of README.txt should make the sign-in")
        self.install_sh("check")
        self.assert_has(self.out, "copy rclone.conf from the laptop into this folder (README step %s)" % makes_it[0])
        self.run_cmd("bash", os.path.join(self.card, "final-demo"), "dropbox")
        self.assert_has(self.out, "copy rclone.conf onto the card (README step %s)" % makes_it[0])
        self.assertIn("(the Dropbox sign-in, step %s)" % makes_it[0], steps[0], "the list of files at the top")

    def test_upload_error_names_a_page_that_has_the_help(self):
        self.write(self.conf, "ROLE=camera\nDROPBOX_REMOTE=onedrive")     # the stand-in rclone knows only onedrive
        self.run_cmd("bash", os.path.join(self.card, "final-demo"), "dropbox")
        self.assert_has(self.out, "upload failed")
        page = re.search(r"'([^']+)' in (docs/\S+\.md)", self.out)
        self.assertIsNotNone(page, "the error should name a heading and a page:\n" + self.out)
        self.file_has(os.path.join(REPO, page.group(2)), "\n## %s\n" % page.group(1), "help page")


if __name__ == "__main__":
    unittest.main()
