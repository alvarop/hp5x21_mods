#!/usr/bin/env python3
"""Stage 2: U1 (RP2354B) breakout. Edits the board in place.
- Signals: 0.15 mm stubs straight out of the pins; the top row runs in lanes centred between the decoupling
  caps (45 deg jogs), ending past the cap row. The router continues them at 0.2 mm.
- +3V3 pins: 0.2 mm trace to their own decoupling cap, via just inside the pin ring (never in a pad).
- Cap GND pads (and caps without a pin trace): via just outside the pad.
XIN/XOUT and USB_DP/DM are left for the crystal / USB stages."""
import sys
from rlib import Board
from viaplace import place_near_pad, via_ok

B = Board(sys.argv[1])
SIG, PWR = 0.15, 0.2
pin = lambda n: B.pad('U1', n)
netof = lambda n: [p.GetNetname() for p in B.b.FindFootprintByReference('U1').Pads() if p.GetNumber() == str(n)][0]

# ---- top row (pads at y=124.6, outer end 124.2); caps C17/C8/C15 pad edges at y 123.44 .. 121.86 ----------
Y_JOG, Y_END = 124.1, 121.35
lanes = {
    # right of C15 (pad edge 149.92): keep 0.4 pitch, shifted +0.15
    4: 150.19, 3: 150.59, 2: 150.99, 1: 151.39,
    # between C8 (147.92) and C15 (149.36): four lanes centred in the 1.44 mm gap
    9: 148.2215, 8: 148.4985, 7: 148.7755, 6: 149.0525,
    # between C17 (145.92) and C8 (147.36)
    14: 146.2215, 13: 146.4985, 12: 146.7755, 11: 147.0525,
    # left of C17 (pad edge 145.36): shifted -0.15
    16: 145.09, 17: 144.69, 18: 144.29, 19: 143.89, 20: 143.49,
}
for n, xl in lanes.items():
    x, y = pin(n)
    B.track(netof(n), SIG, [(x, y), (x, Y_JOG), (xl, Y_JOG - abs(xl - x)), (xl, Y_END)])

# ---- left row (pads at x=142.54, outer end 142.14): straight 0.15 stubs ------------------------------
for n in (21, 22, 23, 25, 26, 27, 28, 33, 34, 35, 36, 37, 38, 39, 40):
    x, y = pin(n)
    B.track(netof(n), SIG, [(x, y), (141.75, y)])

# ---- right row: A4_EN, ~OE stubs; QSPI_SS -> R6 -------------------------------------------------------
for n in (79, 80):
    x, y = pin(n)
    B.track(netof(n), SIG, [(x, y), (153.25, y)])
x, y = pin(75); rx, ry = B.pad('R6', 1)
B.track('/QSPI_SS', SIG, [(x, y), (rx - abs(ry - y), y), (rx, ry)])

# ---- bottom row: ADC sense pins to their filter caps ---------------------------------------------------
x, y = pin(53); cx, cy = B.pad('C56', 1)               # VBUS_SNS -> C56, approached from the left
B.track('/VBUS_SNS', SIG, [(x, y), (x, cy), (cx, cy)])
x, y = pin(54); cx, cy = B.pad('C57', 1)               # A4_SNS -> C57, passes above C56
yh = 135.16
B.track('/A4_SNS', SIG, [(x, y), (x, 134.9), (x + (yh - 134.9), yh), (cx - 0.29, yh), (cx, yh + 0.29), (cx, cy)])

# ---- +3V3 pins: pin -> own cap, via just inside the pin ring -----------------------------------------
def inward(n, dist=0.725):
    x, y = pin(n)
    if y < 125: return x, y + dist
    if y > 134: return x, y - dist
    if x < 143: return x + dist, y
    return x - dist, y

def via_in(n, xy=None):
    vx, vy = xy or inward(n)
    assert via_ok(B.b, '+3V3', vx, vy), (n, vx, vy)
    B.via('+3V3', vx, vy)
    B.track('+3V3', PWR, [pin(n), (vx, vy)] if xy is None else [pin(n), (pin(n)[0], vy), (vx, vy)])

for n, cap in ((5, 'C15'), (15, 'C17'), (41, 'C18')):          # cap straight out from the pin
    B.track('+3V3', PWR, [pin(n), B.pad(cap, 1)])
    via_in(n)
x, y = pin(76); cx, cy = B.pad('C14', 1)                       # 76 -> C14 (45 deg up-right)
B.track('+3V3', PWR, [(x, y), (cx - abs(cy - y), y), (cx, cy)]); via_in(76)
x, y = pin(69); cx, cy = B.pad('C12', 1)                       # 68+69 -> C12
B.track('+3V3', PWR, [pin(68), pin(69)])
B.track('+3V3', PWR, [(x, y), (cx - abs(cy - y), y), (cx, cy)])
via_in(69, (inward(69)[0], (pin(68)[1] + pin(69)[1]) / 2))
x, y = pin(60); cx, cy = B.pad('C20', 1)                       # 59+60 -> C20
B.track('+3V3', PWR, [pin(59), pin(60)])
B.track('+3V3', PWR, [(x, y), (x, cy - (cx - x)), (cx, cy)])
via_in(60, ((pin(59)[0] + pin(60)[0]) / 2, inward(60)[1]))
x, y = pin(50); cx, cy = B.pad('C16', 1)                       # 50 -> C16; via at C16 (51's ring stub is in the way inside)
B.track('+3V3', PWR, [(x, y), (x, cy - (x - cx)), (cx, cy)])
place_near_pad(B, 'C16', 1, ['W'], stub=PWR)
for n in (24, 29, 64):                                         # C21 / C13 not in line with their pins: via each
    via_in(n)
place_near_pad(B, 'C21', 1, ['W', 'SW'], stub=PWR)
place_near_pad(B, 'C13', 1, ['N', 'S'], stub=PWR)

# ---- GND vias next to every decoupling-cap GND pad ----------------------------------------------------
for cap in ('C17', 'C8', 'C15', 'C21'):
    place_near_pad(B, cap, 2, ['N'])
for cap in ('C18', 'C16', 'C11', 'C56', 'C57', 'C20'):
    place_near_pad(B, cap, 2, ['S'])
for cap in ('C12', 'C14'):
    place_near_pad(B, cap, 2, ['E', 'NE', 'SE', 'N', 'S'])
for cap in ('C13', 'C10'):
    place_near_pad(B, cap, 2, ['W'])
B.save(sys.argv[1])
print('stage 2 done')
