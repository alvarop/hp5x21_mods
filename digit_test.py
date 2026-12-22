import time
import machine

digits = [
    [machine.Pin(17, machine.Pin.OUT), machine.Pin(18, machine.Pin.OUT), machine.Pin(19, machine.Pin.OUT), machine.Pin(16, machine.Pin.OUT)],
    [machine.Pin(2, machine.Pin.OUT),  machine.Pin(5, machine.Pin.OUT),  machine.Pin(7, machine.Pin.OUT),  machine.Pin(0, machine.Pin.OUT)],
    [machine.Pin(3, machine.Pin.OUT),  machine.Pin(4, machine.Pin.OUT),  machine.Pin(6, machine.Pin.OUT),  machine.Pin(1, machine.Pin.OUT)],
    [machine.Pin(15, machine.Pin.OUT), machine.Pin(11, machine.Pin.OUT), machine.Pin(10, machine.Pin.OUT), machine.Pin(13, machine.Pin.OUT)],
    [machine.Pin(22, machine.Pin.OUT), machine.Pin(8, machine.Pin.OUT),  machine.Pin(26, machine.Pin.OUT), machine.Pin(9, machine.Pin.OUT)],
    [machine.Pin(21, machine.Pin.OUT), machine.Pin(12, machine.Pin.OUT), machine.Pin(14, machine.Pin.OUT), machine.Pin(20, machine.Pin.OUT)],
]

oe_pin = machine.Pin(27, machine.Pin.OUT)
oe_pin.off()

def set_digit(digit, value):
    if value is None or value > 9:
        value = 0xF
    for idx, bit in enumerate(digits[digit]):
        bit.on() if value & (1 << idx) else bit.off()

def blank_all():
    for i in range(6):
        set_digit(i, None)

blank_all()
time.sleep(0.25)

while True:
    for d in range(6):
        for v in range(10):
            set_digit(d, v)
            time.sleep(0.25)
        set_digit(d, None)
        time.sleep(0.25)
