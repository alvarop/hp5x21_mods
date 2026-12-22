"""Count each digit 0-9 in turn on interface v2 (0xF blanks a digit).

If the A4 card is already powered (plugged into a counter), the load switch
stays off.
"""
import time
from machine import ADC, Pin

digits = [[Pin("IO%d_%s" % (d, b), Pin.OUT, value=1) for b in "ABCD"] for d in range(6)]
oe = Pin("OE_N", Pin.OUT, value=1)
a4_en = Pin("A4_EN", Pin.OUT, value=0)
a4 = ADC(Pin("A4_SNS"))


def a4_volts():
    return a4.read_u16() / 65535 * 3.3 * 2


def set_digit(d, value):
    for i, pin in enumerate(digits[d]):
        pin.value((value >> i) & 1)


time.sleep_ms(500)  # let +5V_A4 decay after a reset
v = a4_volts()
if v < 4.4:
    if v > 1.0:
        raise SystemExit("+5V_A4 at %.2f V: neither off nor powered" % v)
    a4_en.on()
    time.sleep_ms(50)
print("+5V_A4 %.2f V" % a4_volts())
if a4_volts() < 4.4:
    a4_en.off()
    raise SystemExit("+5V_A4 did not come up")

try:
    oe.off()
    while True:
        for d in range(6):
            for v in range(10):
                set_digit(d, v)
                time.sleep(0.25)
            set_digit(d, 0xF)
finally:
    oe.on()
    a4_en.off()
