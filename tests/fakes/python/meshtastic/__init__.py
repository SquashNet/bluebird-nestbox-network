"""Stand-in for the Meshtastic library and a LoRa board, for tests only. Two programs
that share $FAKE_STATE hear each other: every message is a line in $FAKE_STATE/air.

  FAKE_LORA_PORTS=N     boards found on USB (default 1)
  FAKE_LORA_LOSE="2 5"  the 2nd and 5th message on the air are lost
  FAKE_LORA_FORGETS=1   the board doesn't keep the settings it gets
"""
