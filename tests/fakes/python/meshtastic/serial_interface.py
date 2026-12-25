import json
import os
import threading
import time
from types import SimpleNamespace

from nestbox_fakes import hostname, log_call
from pubsub import pub

STATE = os.environ["FAKE_STATE"]
AIR = os.path.join(STATE, "air")


class Node:
    """The board's settings. They are kept in $FAKE_STATE/board-HOSTNAME."""

    def __init__(self):
        self.path = os.path.join(STATE, "board-" + hostname())
        saved = {"name": "Meshtastic 0011", "region": 0, "channel": "", "key": ""}
        if os.path.exists(self.path):
            with open(self.path) as f:
                saved = json.load(f)
        self.name = saved["name"]
        self.localConfig = SimpleNamespace(lora=SimpleNamespace(region=saved["region"]),
                                           position=SimpleNamespace(gps_mode=1))
        settings = SimpleNamespace(name=saved["channel"], psk=bytes.fromhex(saved["key"]))
        self.channels = [SimpleNamespace(role=1, settings=settings)]

    def _sendAdmin(self, what):
        log_call("board", what.split())

    def beginSettingsTransaction(self):
        self._sendAdmin("begin")

    def setOwner(self, long_name, short_name):
        self.name = long_name
        self._sendAdmin("owner %s %s" % (long_name, short_name))

    def writeConfig(self, name):
        self._sendAdmin("config %s" % name)

    def writeChannel(self, index):
        self._sendAdmin("channel %d %s key of %d bytes"
                        % (index, self.channels[0].settings.name, len(self.channels[0].settings.psk)))

    def setURL(self, url):
        name, key = url.split("#")[1].split("-")
        self.channels[0].settings.name, self.channels[0].settings.psk = name, bytes.fromhex(key)
        self.localConfig.lora.region = 1
        self._sendAdmin("url")

    def getURL(self):
        return "https://meshtastic.org/e/#%s-%s" % (self.channels[0].settings.name,
                                                    self.channels[0].settings.psk.hex())

    def commitSettingsTransaction(self):
        self._sendAdmin("commit")
        if os.environ.get("FAKE_LORA_FORGETS") != "1":
            with open(self.path, "w") as f:
                json.dump({"name": self.name, "region": self.localConfig.lora.region,
                           "channel": self.channels[0].settings.name,
                           "key": self.channels[0].settings.psk.hex()}, f)


class SerialInterface:

    def __init__(self, devPath=None, portNumber=None):
        self.localNode = Node()
        self.open = True
        open(AIR, "a").close()
        self.seen = os.path.getsize(AIR)
        threading.Thread(target=self.listen, daemon=True).start()

    def getLongName(self):
        return self.localNode.name

    def getMyNodeInfo(self):
        return {"deviceMetrics": {"voltage": 4.02}}

    def sendData(self, data, portNum, hopLimit=None):
        with open(AIR, "a") as f:
            f.write(json.dumps([hostname(), self.localNode.getURL(), data.decode(), hopLimit]) + "\n")

    def listen(self):
        while self.open:
            with open(AIR) as f:
                f.seek(self.seen)
                new = f.readline()
            if not new.endswith("\n"):
                time.sleep(0.02)
                continue
            with open(AIR) as f:
                number = f.read(self.seen).count("\n") + 1
            self.seen += len(new)
            sender, url, text, hops = json.loads(new)
            if (sender == hostname() or url != self.localNode.getURL()      # a board can't read another channel
                    or str(number) in os.environ.get("FAKE_LORA_LOSE", "").split()):
                continue
            pub.sendMessage("meshtastic.receive.text", interface=self, packet={
                "fromId": "!" + sender, "decoded": {"text": text}, "rxRssi": -92, "rxSnr": 6.25})

    def close(self):
        self.open = False
