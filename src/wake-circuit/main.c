/*
 * ATtiny85 wake-up helper for a Raspberry Pi Zero 2 W + DS3231 RTC
 *
 * What it does:
 *   - Sleeps in power-down mode and wakes every 8 seconds (watchdog timer).
 *   - If the Pi is halted, reads the DS3231 status register over I2C.
 *   - If the Alarm 1 flag (A1F) is set, holds the SCL line low for ~300 ms.
 *     SCL is wired to Pi pin 5 (GPIO3), and grounding GPIO3 wakes a halted Pi.
 *
 * Pins (ATtiny85 physical pin in brackets):
 *   PB0 [5] - I2C SDA (same row as Pi pin 3 and DS3231 D)
 *   PB2 [7] - I2C SCL (same row as Pi pin 5 and DS3231 C), also the wake line
 *   PB3 [2] - "Pi running" input from Pi pin 37 (GPIO26). It is high while the Pi
 *             runs, because /boot/firmware/config.txt has the line: gpio=26=op,dh
 *             It falls low when the Pi halts. Don't use the gpio-poweroff overlay for
 *             this: with it, a halted Pi can no longer be woken through GPIO3.
 *   PB1, PB4 unused
 *
 * Clock: factory default 1 MHz (no fuse changes needed).
 */

#define F_CPU 1000000UL          // Must match the real clock for the delays below
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/sleep.h>
#include <avr/wdt.h>
#include <util/delay.h>

#define SDA    PB0               // I2C data
#define SCL    PB2               // I2C clock (also used as the wake line)
#define RUNNING PB3              // High while the Pi runs, low when it has halted
#define T      _delay_us(5)      // Short pause between bus edges (~tens of kHz at 1 MHz)

/*
 * Open-drain emulation. The PORTB bits for SDA and SCL are kept at 0, so:
 *   DDRB bit = 1 -> pin is an output driving LOW
 *   DDRB bit = 0 -> pin is an input (released); the pull-ups pull the line HIGH
 * The pins never drive high, so the ATtiny can't fight the Pi or the DS3231,
 * and both pins stay high-impedance whenever the ATtiny isn't using the bus.
 */
static inline void sda_lo(void)  { DDRB |=  (1 << SDA); }   // pull SDA low
static inline void sda_rel(void) { DDRB &= ~(1 << SDA); }   // release SDA
static inline void scl_lo(void)  { DDRB |=  (1 << SCL); }   // pull SCL low
static inline void scl_rel(void) { DDRB &= ~(1 << SCL); }   // release SCL
static inline uint8_t sda_rd(void) { return PINB & (1 << SDA); }   // read SDA level

/* START condition: SDA falls while SCL is high. */
static void i2c_start(void) {
    sda_rel(); scl_rel(); T;     // make sure both lines are high first
    sda_lo(); T;                 // SDA falls while SCL high = START
    scl_lo(); T;                 // pull SCL low, ready to clock bits
}

/* STOP condition: SDA rises while SCL is high. */
static void i2c_stop(void) {
    sda_lo(); T;
    scl_rel(); T;                // SCL high
    sda_rel(); T;                // SDA rises while SCL high = STOP
}

/* Send one byte, MSB first. Returns 1 if the device acknowledged, 0 if not. */
static uint8_t i2c_write(uint8_t b) {
    for (uint8_t i = 0; i < 8; i++) {
        if (b & 0x80) sda_rel(); else sda_lo();   // set the data bit while SCL is low
        T; scl_rel(); T;                          // clock it in
        scl_lo();
        b <<= 1;
    }
    sda_rel(); T;                // release SDA so the device can ACK
    scl_rel(); T;                // 9th clock: device pulls SDA low to acknowledge
    uint8_t ack = !sda_rd();     // SDA low = ACK
    scl_lo(); T;
    return ack;
}

/* Read one byte and answer with NACK (used for the last/only byte). */
static uint8_t i2c_read_nack(void) {
    uint8_t b = 0;
    sda_rel();                   // device drives SDA while we clock
    for (uint8_t i = 0; i < 8; i++) {
        T; scl_rel(); T;         // clock high: data bit is valid
        b = (b << 1) | (sda_rd() ? 1 : 0);
        scl_lo();
    }
    sda_rel(); T;                // leave SDA high = NACK (tells the DS3231 we're done)
    scl_rel(); T;
    scl_lo(); T;
    return b;
}

/*
 * Read the DS3231 status register (address 0x0F).
 * Bit 0 is A1F (Alarm 1 flag), set when the alarm time matches.
 * Returns the register value, or -1 if the DS3231 didn't respond.
 */
static int16_t rtc_status(void) {
    i2c_start();
    if (!i2c_write(0x68 << 1)) { i2c_stop(); return -1; }   // DS3231 address 0x68, write mode
    i2c_write(0x0F);                                        // set register pointer to status
    i2c_start();                                            // repeated START to switch to reading
    i2c_write((0x68 << 1) | 1);                             // DS3231 address, read mode
    uint8_t s = i2c_read_nack();
    i2c_stop();
    return s;
}

/* The watchdog interrupt exists only to wake the chip, so the handler is empty. */
ISR(WDT_vect) {}

/* Sleep in power-down mode for about 8 seconds, woken by the watchdog timer. */
static void sleep_8s(void) {
    cli();
    wdt_reset();
    MCUSR &= ~(1 << WDRF);                          // clear any watchdog-reset flag
    WDTCR |= (1 << WDCE) | (1 << WDE);              // unlock watchdog configuration
    WDTCR = (1 << WDIE) | (1 << WDP3) | (1 << WDP0);// 8 s timeout, interrupt only (no reset)
    sei();
    set_sleep_mode(SLEEP_MODE_PWR_DOWN);            // lowest-power sleep
    sleep_enable();
    sleep_cpu();                                    // sleeps here until the watchdog fires
    sleep_disable();
}

int main(void) {
    PORTB &= ~((1 << SDA) | (1 << SCL));   // keep output latches low (see open-drain note)
    DDRB = 0;                              // all pins start as inputs (released)
    ADCSRA = 0;                            // ADC off to save power

    for (;;) {
        sleep_8s();                                  // wake every ~8 seconds

        if (PINB & (1 << RUNNING)) continue;         // Pi is running: stay off the I2C bus

        int16_t s = rtc_status();                    // read DS3231 status register
        if (s >= 0 && (s & 0x01)) {                  // A1F set: the alarm has fired
            scl_lo();                                // hold SCL (GPIO3) low...
            _delay_ms(300);                          // ...for 300 ms to wake the Pi
            scl_rel();                               // release the line
        }
        // The Pi clears A1F after it boots. If the wake pulse didn't work, the
        // flag is still set and we'll try again on the next wake-up.
    }
}
