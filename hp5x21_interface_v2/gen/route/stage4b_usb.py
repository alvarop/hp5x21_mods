#!/usr/bin/env python3
"""Stage 4b: USB. Edits the board in place.
U4 (USBLC6 flow-through ESD) is turned 180 deg (rot -90): its D- line is then on the west column, D+ on the
east, so the pair leaves U4 to the north and turns west with D+ north / D- south, matching R7 (D+) above R8
(D-): no crossover on the MCU side.
J1's two pad rows carry D+/D- in opposite order, so one crossover is inherent. It is done under the
receptacle: D+ hops on B.Cu (A6 via north of the row, B6 via south of the row, one via at U4 pin 6).
D- stays on F.Cu (B7 -> A7 diagonal between the rows, A7 -> U4 pin 4).
CC1 hops under on B.Cu to R10, CC2 goes south-east to R11. U4 GND / VBUS pins: one via each.
No other signals between the J1 pins or under U4."""
import sys
from rlib import Board
from viaplace import via_ok

B = Board(sys.argv[1])
b = B.b
b.FindFootprintByReference('U4').SetOrientationDegrees(-90)
P = lambda r, n: B.pad(r, n)
near = lambda a, e: abs(a[0] - e[0]) < 0.01 and abs(a[1] - e[1]) < 0.01
assert near(P('U4', 4), (170.05, 129.637)) and near(P('U4', 6), (171.95, 129.637)), (P('U4', 4), P('U4', 6))
W = 0.2           # USB pair
S = 0.15          # CC, breakout


def via(net, x, y):
    assert via_ok(b, net, x, y), (net, x, y, via_ok(b, net, x, y, why=True))
    B.via(net, x, y)


# ---- U4 flow-through: pin 3 <-> 4 (D-), 1 <-> 6 (D+) under the body ---------------------------------
B.track('/USB_D-', W, [P('U4', 3), P('U4', 4)])
B.track('/USB_D+', W, [P('U4', 1), P('U4', 6)])

# ---- J1 side ---------------------------------------------------------------------------------------
a6, a7, b6, b7 = P('J1', 'A6'), P('J1', 'A7'), P('J1', 'B6'), P('J1', 'B7')
u4, u6 = P('U4', 4), P('U4', 6)
# D-: A7 up, 45 deg to U4 pin 4 (west column); B7 joins A7 with a short diagonal between the rows
B.track('/USB_D-', W, [a7, (a7[0], 131.5), (u4[0], 131.5 - (a7[0] - u4[0])), u4])
B.track('/USB_D-', W, [b7, (b7[0], 133.85), (a7[0], 133.35), a7])
# D+: A6 -> via north of the row -> B.Cu 45 deg -> via under U4 pin 6 ; B6 -> via south of the row -> B.Cu
va = (a6[0], 131.85)
vu = (u6[0], va[1] - (u6[0] - va[0]))           # exactly 45 deg from va
assert vu[1] > u6[1] + 0.6625 + 0.1 + 0.225 - 1e-6, vu
via('/USB_D+', *va); B.track('/USB_D+', W, [a6, va])
via('/USB_D+', *vu); B.track('/USB_D+', W, [vu, u6])
B.track('/USB_D+', W, [va, vu], 'B')
vb = (b6[0], 135.3)
via('/USB_D+', *vb); B.track('/USB_D+', W, [b6, vb])
B.track('/USB_D+', W, [vb, (b6[0], va[1] - (b6[0] - va[0]))], 'B')      # meets the A6->U4 jumper on its 45 deg line

# ---- J1 GND pads -> shell tabs (through-hole, on both planes) ----------------------------------------
for pad, sy in (('A1', 131.9), ('A12', 131.9), ('B12', 135.4), ('B1', 135.4)):
    x, y = P('J1', pad)
    B.track('GND', 0.3, [(x, y), (x, sy)])

# ---- CC1: A5 -> via -> B.Cu -> via -> R10 ; CC2: B5 -> R11 --------------------------------------------
a5 = P('J1', 'A5'); r10 = P('R10', 1)
v1, v2 = (a5[0], 131.45), (r10[0] + 0.69, r10[1])
via('/CC1', *v1); via('/CC1', *v2)
B.track('/CC1', S, [a5, v1])
B.track('/CC1', S, [v1, (v1[0], 130.4), (v1[0] - 1.1, 129.3), (v2[0] + 0.2, 129.3), v2], 'B')
B.track('/CC1', S, [v2, r10])
b5 = P('J1', 'B5'); r11 = P('R11', 1)
B.track('/CC2', S, [b5, (b5[0], r11[1] - 1.0), (b5[0] + 1.0, r11[1]), r11])

# ---- U4 GND (north) and VBUS (under the body) ---------------------------------------------------------
g = P('U4', 2); via('GND', g[0], 126.37); B.track('GND', W, [g, (g[0], 126.37)])
v = P('U4', 5); via('/VBUS', v[0], 128.5); B.track('/VBUS', W, [v, (v[0], 128.5)])

# ---- MCU side: U4 north pins -> west -> down into R7 (D+) / R8 (D-) ------------------------------------
u1, u3 = P('U4', 1), P('U4', 3)
r7, r8 = P('R7', 1), P('R8', 1)
YP, YM = 125.75, 126.20                         # D+ north, D- south, 0.25 mm gap
XM = 157.25                                     # D- runs down between R7 and C19
B.track('/USB_D+', W, [u1, (u1[0], YP + 0.4), (u1[0] - 0.4, YP), (r7[0] + 0.45, YP), (r7[0], YP + 0.45), r7])
B.track('/USB_D-', W, [u3, (u3[0], YM + 0.45), (u3[0] - 0.45, YM), (XM + 0.45, YM), (XM, YM + 0.45),
                        (XM, r8[1] - (XM - r8[0])), r8])

# ---- R7/R8 -> U1 pins 67 (DP) / 66 (DM), DP above DM; C12's pin trace moves out of the way ----
for t in list(b.GetTracks()):                   # drop pin 69 -> C12 (it crossed the pair); C12 gets its own via
    if t.GetClass() != 'PCB_VIA' and t.GetNetname() == '+3V3':
        s, e = (t.GetStart().x / 1e6, t.GetStart().y / 1e6), (t.GetEnd().x / 1e6, t.GetEnd().y / 1e6)
        if {tuple(round(c, 2) for c in s), tuple(round(c, 2) for c in e)} & {(153.12, 130.1), (153.77, 129.45)}:
            b.Remove(t)
from viaplace import place_near_pad
place_near_pad(B, 'C12', 1, ['N', 'NW', 'W'], stub=0.2)
p67, p66 = P('U1', 67), P('U1', 66)
r7b, r8b = P('R7', 2), P('R8', 2)
# same escape as the RPi reference (0.15 mm, it threads past the copied +1V1 route); DP turns up before C12
B.track('/USB_DP', S, [p67, (152.89, p67[1]), (153.565, 130.225), (r7b[0] - 0.725, 130.225), r7b])
B.track('/USB_DM', S, [p66, (152.3615, 131.275), (152.94, 131.275), (153.54, 130.675), (155.3, 130.675), (155.475, r8b[1]), r8b])
B.save(sys.argv[1])
print('stage 4b done')
