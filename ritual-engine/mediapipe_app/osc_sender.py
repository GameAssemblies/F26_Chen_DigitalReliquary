"""OSC transport contract for Ritual Engine."""

from pythonosc.udp_client import SimpleUDPClient


class RitualOscSender:
    def __init__(self, host: str, port: int):
        self.client = SimpleUDPClient(host, int(port))

    def send(self, features: dict[str, float], diagnostics: dict[str, float]):
        for name, value in features.items():
            self.client.send_message(f"/ritual/{name}", float(value))
        for name, value in diagnostics.items():
            self.client.send_message(f"/ritual/{name}", float(value))

