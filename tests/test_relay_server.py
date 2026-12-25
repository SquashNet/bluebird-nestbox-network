"""Runs the nestrelay spot server (its real code) on 127.0.0.1 and talks to it with
relayprobe's own functions: poll for a job, run a spot, send the result, speed test,
refused results, and a full "nestrelay spot" round trip. Signal, ping and link
values come from the stand-in iw and ping, so these tests check the two scripts
agree with each other, not radio performance. Nothing here has run on a Pi."""
import os
import subprocess
import time
import unittest

from harness import ScriptTest, free_port


class RelayServerTest(ScriptTest):

    def setUp(self):
        super().setUp()
        self.port = free_port()
        self.install("nestrelay", ('RELAY_ADDR = "192.168.77.1/24"', 'RELAY_ADDR = "127.0.0.1/24"'),
                     ("PORT = 5201", "PORT = %d" % self.port))
        out = open(os.path.join(self.T, "server.out"), "w")
        env = dict(os.environ, NESTRELAY_WORKER="1")
        self.server = subprocess.Popen(["nestrelay", "server"], stdout=out, stderr=subprocess.STDOUT, env=env)
        self.addCleanup(out.close)
        self.addCleanup(self.stop_server)
        for _try in range(50):
            if "listening on 127.0.0.1:%d" % self.port in self.read(out.name):
                break
            time.sleep(0.1)
        self.assert_has(self.read(out.name), "listening", "server output")
        os.environ["FAKE_HOSTNAME"] = "camera10"
        self.nm_seed("nestrelay", "wlan0", "infrastructure", "nestrelay")
        self.nm_activate("nestrelay", "wlan0")
        self.probe = self.load("relayprobe", ('RELAY_IP = "192.168.77.1"', 'RELAY_IP = "127.0.0.1"'),
                               ("PORT = 5201", "PORT = %d" % self.port), ("SPEED_SECS = 5", "SPEED_SECS = 1"))
        for d in (self.probe.OUT, self.probe.STATE, self.probe.RUN):
            os.makedirs(d, exist_ok=True)
        self.NR = self.R + "/run/nestrelay"
        self.NO = self.R + "/var/log/nestrelay"

    def stop_server(self):
        if self.server.poll() is None:
            self.server.kill()
        self.server.wait()

    def queue_job(self, host, kind, label, secs, delay, slot):
        """Queues a job the way nestrelay's write_job does."""
        job_id = "%d%02d" % (time.time() * 1000, slot)
        self.write("%s/jobs/%s/%s.job" % (self.NR, host, job_id),
                   "%s %s %s %s %s %s %d" % (job_id, kind, label, secs, delay, slot, time.time()))
        return job_id

    def test_poll_with_no_job_answers_none_and_marks_the_camera_seen(self):
        p = self.probe
        self.assertEqual("NONE", p.tcp_line("POLL camera10"), "poll answer")
        self.assertTrue(self.read(self.NR + "/seen/camera10"), "poll should record camera10 as seen")
        self.assertEqual("ERR bad request", p.tcp_line("POLL camera/10"), "hostname with a slash")
        self.assertEqual("ERR bad request", p.tcp_line("HELLO camera10"), "unknown command")

    def test_spot_job_runs_and_its_result_reaches_the_relay(self):
        p = self.probe
        job_id = self.queue_job("camera10", "SPOT", "P1-10m", 10, 0, 0)
        answer = p.tcp_line("POLL camera10")
        self.assertEqual("JOB %s SPOT P1-10m 10 0 0" % job_id, answer, "job handed out")
        self.assertTrue(os.path.exists("%s/jobs/camera10/%s.sent" % (self.NR, job_id)),
                        "server should mark the job sent")
        p.handle_reply(answer)
        spots = self.NO + "/spots.csv"
        self.assertTrue(os.path.exists(spots), "relay got no result:\n" + self.read(p.OUT + "/probe.log"))
        self.csv_width(spots, 21)
        self.csv_width(p.OUT + "/spots.csv", 16)
        self.file_has(spots, ",camera10,P1-10m,%s,0,10," % job_id)
        self.file_has(spots, ",100,-52,-52,-52,,,,65,0,")
        self.assertEqual("", self.read(p.STATE + "/outbox"), "outbox should be empty after the relay confirmed")
        self.assertTrue(os.path.exists("%s/jobs/camera10/%s.done" % (self.NR, job_id)),
                        "server should mark the job done")
        self.file_has(self.NO + "/speed.csv", "time,camera,ip,bytes,seconds,Mbit_per_s")
        self.file_has(self.NO + "/speed.csv", ",camera10,127.0.0.1,")
        mbit = self.lines(spots)[-1].split(",")[17]
        self.assertGreater(float(mbit), 0, "speed_mbit should be above 0")
        # Sending the same result again is accepted once, not written twice
        self.assertEqual("OK", p.tcp_line("RESULT camera10 %s P1-10m 2026-11-04T10:00:00,0,10,5,100,-52,-52,-52,65,"
                                          "0,2.1,9.9,1.2," % job_id), "repeat result")
        self.assertEqual(2, len(self.lines(spots)), "rows in the relay's spots.csv")

    def test_refused_and_unsent_results(self):
        p = self.probe
        outbox = p.STATE + "/outbox"
        self.write(outbox, "RESULT camera10 123 P1 not,a,valid,payload")
        p.send_outbox()
        self.file_has(p.OUT + "/probe.log", "The relay Pi refused a result (ERR bad result), dropped it")
        self.assertEqual("", self.read(outbox), "a refused result should be dropped")
        self.stop_server()
        self.write(outbox, "RESULT camera10 124 P1 2026-11-04T10:00:00,0,10,5,100,-52,-52,-52,65,0,2.1,9.9,1.2,")
        p.send_outbox()
        self.assertEqual(1, len(self.lines(outbox)), "results kept while the relay is away")

    def test_leave_job_stops_the_camera_pi(self):
        p = self.probe
        self.queue_job("camera10", "LEAVE", "-", 0, 0, 0)
        p.handle_reply(p.tcp_line("POLL camera10"))
        self.assertTrue(os.path.exists(p.RUN + "/stop"), "LEAVE should create the stop file")

    def test_stale_job_expires(self):
        self.write(self.NR + "/jobs/camera10/100000000000000.job", "100000000000000 SPOT P1 10 0 0 1000")
        self.assertEqual("NONE", self.probe.tcp_line("POLL camera10"), "job older than 10 minutes")
        self.assertTrue(os.path.exists(self.NR + "/jobs/camera10/100000000000000.expired"),
                        "old job should be marked expired")

    def test_nestrelay_spot_prints_the_camera_result(self):
        # The relay side looks running to "nestrelay spot"
        self.write(self.state + "/iw/if-uap0", "type=__ap")
        self.write(self.state + "/nm/profiles/nestrelay-ap", "ifname=uap0\nmode=ap\nssid=nestrelay\nband=bg\nchannel=6")
        self.nm_activate("nestrelay-ap", "uap0")
        self.write(self.NR + "/apif", "uap0")
        self.unit_active("nestrelay-server")
        self.write(self.NR + "/seen/camera10", "%d" % time.time())
        spot = subprocess.Popen(["nestrelay", "spot", "camera10", "P2-20m", "10"], stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, env=dict(os.environ, FAKE_SLEEP_REAL="0.2"))
        answer = ""
        for _try in range(40):
            answer = self.probe.tcp_line("POLL camera10")
            if answer.startswith("JOB"):
                break
            time.sleep(0.1)
        self.assert_has(answer, "SPOT P2-20m 10 0 0", "job from nestrelay spot")
        self.probe.handle_reply(answer)
        out = spot.communicate(timeout=60)[0]
        self.assert_has(out, "camera10 at P2-20m: camera hears relay -52 dBm (-52 to -52), relay hears camera ? dBm, "
                             "linked 100% of the time")
        self.assert_has(out, "signal very good; link rate 65 Mbit/s; ping loss 0%")


if __name__ == "__main__":
    unittest.main()
