"""Shared helpers for the script tests. Each test_*.py file builds on ScriptTest.

Nothing here touches the real system. Every test runs in a fresh temp folder:
  - copies of the scripts are made with their system paths (/var/log, /var/lib,
    /run, /var/tmp, /sys/class/net, /proc/uptime) moved into that folder, and
    with sleep(), the hostname and the user id taken from tests/fakes/python
    (a fake clock, FAKE_HOSTNAME and FAKE_UID);
  - stand-in (fake) versions of nmcli, iw, ip, curl, systemd-run and the other
    commands the scripts call come first on PATH; they print realistic output
    and write each call to a log file the tests read.
These are stand-ins: a passing test says the script logic does what it should
with this fake output. It says nothing about how a real Pi behaves.
"""
import importlib.machinery
import importlib.util
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest

TESTS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TESTS)
FAKES = os.path.join(TESTS, "fakes")
FAKES_PY = os.path.join(FAKES, "python")
FIXTURES = os.path.join(TESTS, "fixtures")

# Where each script lives in the repo
SCRIPTS = {
    "nestrelay": "src/nestrelay",
    "relayprobe": "src/relayprobe",
    "cmdlisten": "src/cmdlisten",
    "speedcheck": "src/speedcheck",
    "uploadtest": "src/uploadtest",
    "wifi-survey": "src/wifi-survey",
    "runtime-log": "src/runtime-log",
    "cam-sizetest": "src/cam-sizetest",
    "loralink": "src/loralink",
}
CLEARED = ("NESTRELAY_WORKER", "RELAYPROBE_WORKER", "UPLOADTEST_WORKER", "UPLOADTEST_USER",
           "SPEEDCHECK_WORKER", "WIFI_SURVEY_WORKER", "SUDO_USER")

if FAKES_PY not in sys.path:
    sys.path.insert(0, FAKES_PY)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class ScriptTest(unittest.TestCase):
    """Fresh temp folder, fake system paths and fake state for each test."""

    maxDiff = None

    def setUp(self):
        self._saved_env = dict(os.environ)
        for k in list(os.environ):
            if k.startswith("FAKE_") or k in CLEARED:
                del os.environ[k]
        self.T = tempfile.mkdtemp(prefix="nestbox-test.")
        self.addCleanup(shutil.rmtree, self.T, ignore_errors=True)
        self.R = R = os.path.join(self.T, "root")
        for d in ("bin", "tmp", "home", "state/nm/profiles", "state/nm/active", "state/iw",
                  "state/systemd", "root/var/log", "root/var/lib/NetworkManager", "root/run",
                  "root/var/tmp", "root/sys/class/net/wlan0/statistics",
                  "root/sys/class/net/wlan0/phy80211", "root/proc/sys/kernel/random"):
            os.makedirs(os.path.join(self.T, d), exist_ok=True)
        self.write(R + "/sys/class/net/wlan0/address", "02:00:00:00:00:01")
        self.write(R + "/sys/class/net/wlan0/phy80211/name", "phy0")
        self.write(R + "/sys/class/net/wlan0/statistics/tx_bytes", "12000000")
        self.write(R + "/sys/class/net/wlan0/statistics/rx_bytes", "34000000")
        self.write(R + "/proc/uptime", "1000.00 3000.00")
        self.write(R + "/proc/sys/kernel/random/boot_id", "0a1b2c3d-1111-2222-3333-444455556666")
        for name in os.listdir(FAKES):       # copies: an upload through a browser loses the executable flag
            if name != "python":
                os.chmod(shutil.copy(os.path.join(FAKES, name), os.path.join(self.T, "bin")), 0o755)
        self.state = os.path.join(self.T, "state")
        self.fake_log = os.path.join(self.T, "fake.log")
        open(self.fake_log, "w").close()
        os.environ.update({
            "FAKE_STATE": self.state, "FAKE_LOG": self.fake_log,
            "FAKE_SYSFS": R + "/sys/class/net", "FAKE_UPTIME_FILE": R + "/proc/uptime",
            "FAKE_IW_LIST": os.path.join(FIXTURES, "iw-list-p2p.txt"),
            "FAKE_IW_SCAN": os.path.join(FIXTURES, "iw-scan.txt"),
            "TMPDIR": os.path.join(self.T, "tmp"), "HOME": os.path.join(self.T, "home"),
            "PATH": os.pathsep.join([os.path.join(self.T, "bin"), self._saved_env.get("PATH", "")]),
            "PYTHONPATH": FAKES_PY, "PYTHONDONTWRITEBYTECODE": "1",
        })
        self.out, self.rc = "", None

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._saved_env)

    # ---- Files ----

    @staticmethod
    def write(path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text + "\n")

    @staticmethod
    def read(path):
        with open(path) as f:
            return f.read().rstrip("\n")

    def lines(self, path):
        return self.read(path).splitlines()

    # ---- Script copies ----

    def install(self, name, *subs):
        """Copies a script into $T/bin with its system paths moved under the temp
        folder. Extra (old, new) text pairs can follow, for example
        ('PORT = 5201', 'PORT = 5301'); each must be found in the script."""
        with open(os.path.join(REPO, SCRIPTS[name])) as f:
            text = f.read()
        R = self.R
        for old, new in (('"/var/log/', '"%s/var/log/' % R),
                         ('"/var/lib/', '"%s/var/lib/' % R),
                         ('"/run/', '"%s/run/' % R),
                         ('"/var/tmp/', '"%s/var/tmp/' % R),
                         ('"/sys/class/net/', '"%s/sys/class/net/' % R),
                         ('"/sys/class/thermal/', '"%s/sys/class/thermal/' % R),
                         ('"/proc/uptime"', '"%s/proc/uptime"' % R),
                         ('"/proc/sys/kernel/random/boot_id"', '"%s/proc/sys/kernel/random/boot_id"' % R),
                         ("    time.sleep(seconds)", "    __import__('nestbox_fakes').sleep(seconds)"),
                         ("socket.gethostname()", "__import__('nestbox_fakes').hostname()"),
                         ("os.geteuid()", "__import__('nestbox_fakes').geteuid()")):
            text = text.replace(old, new)
        for old, new in subs:
            self.assertIn(old, text, "install %s: text to replace not found" % name)
            text = text.replace(old, new)
        dst = os.path.join(self.T, "bin", name)
        with open(dst, "w") as f:
            f.write(text)
        os.chmod(dst, 0o755)
        return dst

    def load(self, name, *subs):
        """Installs a copy and imports it as a module, so single functions can be tested."""
        path = self.install(name, *subs)
        modname = "nestbox_" + name.replace("-", "_") + "_" + os.path.basename(self.T).replace(".", "_")
        loader = importlib.machinery.SourceFileLoader(modname, path)
        spec = importlib.util.spec_from_loader(modname, loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        return mod

    # ---- Fake state ----

    def nm_seed(self, name, ifname, mode, ssid):
        """Seeds a NetworkManager profile in the fake."""
        self.write(os.path.join(self.state, "nm/profiles", name),
                   "ifname=%s\nmode=%s\nssid=%s" % (ifname, mode, ssid))

    def nm_activate(self, name, dev):
        """Marks a profile as the active connection of a device."""
        self.write(os.path.join(self.state, "nm/active", dev), name)

    def active_on(self, dev):
        return self.read(os.path.join(self.state, "nm/active", dev))

    def unit_active(self, unit):
        """Marks a systemd unit as running in the fake."""
        open(os.path.join(self.state, "systemd", "active-" + unit), "w").close()

    def unit_output(self, prefix):
        """What units started by the fake systemd-run printed."""
        folder = os.path.join(self.state, "systemd")
        return "".join(self.read(os.path.join(folder, n)) + "\n"
                       for n in sorted(os.listdir(folder)) if n.startswith("output-" + prefix))

    # ---- Running ----

    def run_cmd(self, *cmd, timeout=60, **env):
        """Runs a command; output (stdout and stderr) goes to self.out, the exit status to self.rc."""
        full_env = dict(os.environ)
        full_env.update(env)
        p = subprocess.run(list(cmd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           env=full_env, timeout=timeout)
        self.out, self.rc = p.stdout, p.returncode
        return p

    def run_for(self, seconds, *cmd, **env):
        """Runs a command that loops forever, stops it after SECONDS, and returns its output."""
        full_env = dict(os.environ)
        full_env.update(env)
        p = subprocess.Popen(list(cmd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             env=full_env)
        try:
            out, _ = p.communicate(timeout=seconds)
        except subprocess.TimeoutExpired:
            p.kill()
            out, _ = p.communicate()
        return out

    # ---- Assertions ----

    def assert_rc(self, want, what="exit status"):
        self.assertEqual(want, self.rc, "%s: expected %s, got %s. Output: %s" % (what, want, self.rc, self.out))

    def assert_has(self, text, want, what="output"):
        self.assertIn(want, text, "%s: [%s] not found" % (what, want))

    def assert_lacks(self, text, unwanted, what="output"):
        self.assertNotIn(unwanted, text, "%s: [%s] should not appear" % (what, unwanted))

    def call_log(self):
        return self.read(self.fake_log).splitlines()

    def log_has(self, text, what="call log"):
        self.assertTrue(any(text in line for line in self.call_log()),
                        "%s: no call with [%s] in:\n%s" % (what, text, "\n".join(self.call_log())))

    def log_lacks(self, text, what="call log"):
        self.assertFalse(any(text in line for line in self.call_log()),
                         "%s: unexpected call with [%s]" % (what, text))

    def log_count(self, text):
        """How many logged calls contain this text."""
        return sum(text in line for line in self.call_log())

    def log_count_start(self, text):
        """How many logged calls start with this text (the command itself, not a wrapper)."""
        return sum(line.startswith(text) for line in self.call_log())

    def log_order(self, *texts):
        """The calls containing these texts happened in this order (first match of each)."""
        lines, prev = self.call_log(), -1
        for t in texts:
            n = next((i for i, line in enumerate(lines) if t in line), None)
            self.assertIsNotNone(n, "call log: no call with [%s] in:\n%s" % (t, "\n".join(lines)))
            self.assertGreater(n, prev, "call log: [%s] (line %d) should come after line %d" % (t, n, prev))
            prev = n

    def file_has(self, path, text, what="file"):
        self.assertTrue(os.path.isfile(path), "%s %s: missing" % (what, path))
        content = self.read(path)
        self.assertIn(text, content, "%s %s: [%s] not found in:\n%s" % (what, path, text, content))

    def csv_width(self, path, n):
        """Every line of a CSV file must have N comma separated fields."""
        bad = ["%d: %d fields: %s" % (i + 1, len(line.split(",")), line)
               for i, line in enumerate(self.lines(path)) if len(line.split(",")) != n]
        self.assertEqual([], bad, "%s rows without %d fields" % (path, n))
