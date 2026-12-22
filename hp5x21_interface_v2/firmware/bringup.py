"""Interface v2 bring-up. Run with nothing on A4J1 and no radio fitted:

    mpremote run bringup.py

Takes a few seconds. Always ends with A4_EN low and ~OE high.
"""
import os
import time
import machine
from machine import ADC, Pin

A4_EN, OE_N, LED = 2, 3, 1
BUS = range(4, 28)
results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print("%-4s %s %s" % ("ok" if ok else "FAIL", name, detail))


def rail(adc, n=64):
    # 10k/10k dividers, 3.3 V reference
    return sum(adc.read_u16() for _ in range(n)) / n / 65535 * 3.3 * 2


en = Pin(A4_EN, Pin.IN, None)
oe = Pin(OE_N, Pin.IN, None)
vbus = ADC(Pin(42))
a4 = ADC(Pin(43))

print(os.uname().machine, os.uname().version)
print("id", machine.unique_id().hex(), "freq", machine.freq())

# External resistors, before anything is driven
time.sleep_ms(5)
check("A4_EN held low by R12", en.value() == 0)
oe.init(Pin.IN, Pin.PULL_DOWN)
time.sleep_ms(5)
check("~OE held high by R17", oe.value() == 1)
oe.init(Pin.OUT, value=1)

v = rail(vbus)
check("+5V", 4.4 < v < 5.5, "%.2f V" % v)
a4_idle = rail(a4)
check("+5V_A4 off", a4_idle < 0.5, "%.2f V" % a4_idle)

# Shifter bus: pull-ups on, drive one pin low at a time
pins = {g: Pin(g, Pin.IN, Pin.PULL_UP) for g in BUS}
time.sleep_ms(2)
low = [g for g in BUS if not pins[g].value()]
check("GPIO4-27 not stuck low", not low, str(low) if low else "")
shorts, stuck = set(), []
for g in BUS:
    pins[g].init(Pin.OUT, value=0)
    time.sleep_us(200)
    if pins[g].value():
        stuck.append(g)
    for h in BUS:
        if h != g and h not in low and not pins[h].value():
            shorts.add((min(g, h), max(g, h)))
    pins[g].init(Pin.IN, Pin.PULL_UP)
    time.sleep_us(200)
check("GPIO4-27 not stuck high", not stuck, str(stuck) if stuck else "")
check("GPIO4-27 no shorts between pins", not shorts, str(sorted(shorts)) if shorts else "")

# Load switch: only if nothing else is feeding +5V_A4
if a4_idle < 0.5:
    try:
        t0 = time.ticks_us()
        en.init(Pin.OUT, value=1)
        ramp = []
        while time.ticks_diff(time.ticks_us(), t0) < 30000:
            ramp.append((time.ticks_diff(time.ticks_us(), t0), rail(a4, 4)))
        final, v = rail(a4), rail(vbus)
        up = next((t for t, x in ramp if x > 0.9 * final), 0)
        check("+5V_A4 on", final > 4.4, "%.2f V, 90%% after %.1f ms" % (final, up / 1000))
        check("+5V with switch on", v > 4.4, "%.2f V, drop across switch %.0f mV" % (v, (v - final) * 1000))
    finally:
        en.init(Pin.OUT, value=0)
    time.sleep_ms(500)
    off = rail(a4)
    print("     +5V_A4 500 ms after off: %.2f V" % off)
else:
    print("SKIP load switch: +5V_A4 is already powered")

led = Pin(LED, Pin.OUT)
print("     blinking LED (D2)")
for _ in range(10):
    led.toggle()
    time.sleep_ms(150)
led.off()

bad = [n for n, ok in results if not ok]
print("ALL PASS" if not bad else "FAILED: " + ", ".join(bad))
