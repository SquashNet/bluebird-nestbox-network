"""Stand-in for the pubsub library the Meshtastic library uses, for tests only."""


class pub:
    listeners = {}

    @classmethod
    def subscribe(cls, function, topic):
        cls.listeners.setdefault(topic, []).append(function)

    @classmethod
    def sendMessage(cls, topic, **kwargs):
        for function in cls.listeners.get(topic, []):
            function(**kwargs)
