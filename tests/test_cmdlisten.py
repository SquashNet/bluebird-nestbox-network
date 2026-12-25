"""Tests for src/cmdlisten against a small local stand-in for ntfy.sh
(no internet). The stand-in streams a few commands, then closes the stream, and
records every reply the Pi posts. Nothing here has run on a Pi. An earlier version
of the script did, on November 11 and 17 (docs/results)."""
import http.server
import os
import threading
import unittest

from harness import ScriptTest, free_port

COMMANDS = ["", "ping", "reboot", "status", "home"]


class FakeNtfy(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port):
        self.replies, self.streams = [], 0
        self.streams_at_reply = []   # how many times the Pi was listening when each reply came
        super().__init__(("127.0.0.1", port), Handler)


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        # /TOPIC/raw: one line per message; the first stream sends the commands
        self.server.streams += 1
        self.send_response(200)
        self.end_headers()
        if self.server.streams == 1:
            self.wfile.write("".join(c + "\n" for c in COMMANDS).encode())

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        self.server.replies.append((self.path, body))
        self.server.streams_at_reply.append(self.server.streams)
        self.send_response(200)
        self.end_headers()


class CmdlistenTest(ScriptTest):

    def setUp(self):
        super().setUp()
        port = free_port()
        self.ntfy = FakeNtfy(port)
        threading.Thread(target=self.ntfy.serve_forever, daemon=True).start()
        self.addCleanup(self.ntfy.server_close)
        self.addCleanup(self.ntfy.shutdown)
        self.install("cmdlisten", ('NTFY = "https://ntfy.sh"', 'NTFY = "http://127.0.0.1:%d"' % port))
        os.environ["FAKE_HOSTNAME"] = "camera11"
        self.nm_seed("rpi11", "wlan0", "ap", "rpi11")
        self.nm_seed("nestrelay", "wlan0", "infrastructure", "nestrelay")
        self.nm_activate("nestrelay", "wlan0")

    def test_usage_without_a_topic(self):
        self.run_cmd("cmdlisten")
        self.assert_rc(1)
        self.assert_has(self.out, "Commands: ping, status, home (back to the hotspot), shutdown.")

    def test_runs_only_listed_commands_and_replies_on_the_reply_topic(self):
        self.run_for(3, "cmdlisten", "nestbox-test", "rpi11", FAKE_SLEEP_REAL="0.2")
        replies = [body for path, body in self.ntfy.replies]
        self.assertTrue(all(path == "/nestbox-test-reply" for path, _ in self.ntfy.replies), "reply topic")
        text = "\n".join(replies)
        self.assert_has(text, "camera11 ")
        for want in (": connected", ": pong", ": ignored: reboot", ", network nestrelay, clock synced yes",
                     ": going back to rpi11"):
            self.assert_has(text, want, "replies")
        self.assertGreaterEqual(self.ntfy.streams, 2, "it reconnects after the stream closes")
        self.log_has("nmcli --wait 30 connection up rpi11")
        self.log_lacks("poweroff")

    def test_says_connected_only_once_it_is_listening(self):
        self.run_for(2, "cmdlisten", "nestbox-test", "rpi11", FAKE_SLEEP_REAL="0.2")
        self.assert_has(self.ntfy.replies[0][1], ": connected")
        self.assertEqual(self.ntfy.streams_at_reply[0], 1, "a command sent right after it would be lost")

    def test_shutdown_powers_off(self):
        COMMANDS.append("shutdown")
        self.addCleanup(COMMANDS.pop)
        self.run_for(3, "cmdlisten", "nestbox-test", "rpi11", FAKE_SLEEP_REAL="0.2")
        self.assert_has("\n".join(b for _, b in self.ntfy.replies), ": shutting down")
        self.log_has("systemctl poweroff")


if __name__ == "__main__":
    unittest.main()
