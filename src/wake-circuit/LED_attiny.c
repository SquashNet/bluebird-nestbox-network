#include <avr/io.h> // attiny's hardware registers

int main(void) {
    /* REFERENCES
    PB1 - physical chip leg 6 - for output
    PB3 - physical chip leg 2 - for input
    */

    // set PB1 as output
    // DDRB controls whether each PORTB pin is an input or an output
    DDRB |= (1 << PB1);

    // runs as long as the attiny is powered
    for (;;) {
        // check whether PB3 is receiving a HIGH signal
        if (PINB & (1 << PB3)){

            // IF PB3 is HIGH then set our PB1 to HIGH
            // sends a high signal out through PB1
            PORTB |= (1 << PB1);
        } else PORTB &= ~(1 << PB1);
        // otherwise it is low so we set PB1 to low
        // Stops the high signal

    }
}
