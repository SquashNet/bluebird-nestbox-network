from gpiozero import LED # gives Pi control over a GPIO pin
from time import sleep

# set up GPIO 26 as output
# should connect to PB3 on attiny
p = LED(26)

while True:
    # Send a HIGH signal to attiny
    p.on()
    sleep(1) # pause for 1s

    # Send LOW signal
    p.off()
    sleep(1)
