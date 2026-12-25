from gpiozero import DigitalInputDevice
from time import sleep

# put whatever GPIO pin the Attiny is on
signal = DigitalInputDevice(26)

while True:
    if signal.value == 1:
        print("Attiny signal connected")
    sleep(0.5)
