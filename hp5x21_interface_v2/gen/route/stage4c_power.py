#!/usr/bin/env python3
"""Stage 4c: power. Edits the board in place.
Widths: 0.8 mm on the A4 current path (VBUS -> F1 -> +5V -> U3 -> JP1 -> J2), 0.5 mm branches, 0.3 mm small
loads; narrower only where a pin cannot take it (J1 0.3, U3 0.28). Constant width otherwise.
- VBUS: J1's four VBUS pins pair up between the rows, drop to a B.Cu trunk along the bottom edge, up at D1;
  F.Cu D1 -> between the D5/D6 pads -> F1. U4's VBUS via joins on B.Cu.
- +5V: F1 -> C30 -> TP1 (F.Cu); D5 anode; R33, R13; B.Cu trunk to U3 VIN (two vias) + VBIAS.
- +5V_SW: U3 VOUT -> JP1. +5V_A4: JP1 -> J2 pins 3/C (F.Cu, no vias). B.Cu bus under the shifters feeds
  VCCA (pin 1 + cap), J4, TP2/R15. D6 / C35 / R34 hang off a B.Cu spur back to JP1.
- +5V_LDO: D5/D6 cathodes -> C1 -> U2 VIN. U2 tab (+3V3) gets three vias; pin 2 joins the tab."""
import sys
from rlib import Board
from viaplace import via_ok, place_near_pad

B = Board(sys.argv[1])
b = B.b
P = B.pad
BIG, MID, SM = 0.8, 0.5, 0.3


def via(net, x, y, d=0.45, drill=0.25):
    ok = via_ok(b, net, x, y, d, drill)
    assert ok, (net, x, y, via_ok(b, net, x, y, d, drill, why=True))
    B.via(net, x, y, d, drill)


def pvia(net, x, y):            # power via
    via(net, x, y, 0.6, 0.3)


# ================================ VBUS =================================================================
B.track('/VBUS', 0.3, [P('J1', 'A9'), P('J1', 'B4')])
B.track('/VBUS', 0.3, [P('J1', 'A4'), P('J1', 'B9')])
via('/VBUS', 172.25, 133.6); via('/VBUS', 169.75, 133.6)
# B.Cu trunk along the bottom edge (clear of the J1 shell tabs and the D+ jumper)
B.track('/VBUS', 0.6, [(169.75, 133.6), (169.75, 134.3), (170.15, 134.7), (170.15, 137.4), (170.65, 137.9), (172.45, 137.9),
                       (177.35, 137.9), (177.85, 137.4), (177.85, 135.9)], 'B')
B.track('/VBUS', 0.6, [(172.25, 133.6), (172.25, 134.6), (171.95, 134.9), (171.95, 137.4), (172.45, 137.9)], 'B')
B.track('/VBUS', 0.3, [(171.0, 128.5), (176.95, 128.5), (177.85, 129.4), (177.85, 135.9)], 'B')   # U4 VBUS via, north of the J1 shell
pvia('/VBUS', 177.85, 135.9); pvia('/VBUS', 177.85, 136.75)
d1 = P('D1', 1)
B.track('/VBUS', BIG, [(177.85, 135.9), (178.6, 135.9)]); B.track('/VBUS', BIG, [(177.85, 136.75), (178.6, 136.75)])
B.track('/VBUS', BIG, [(180.6, 136.0), (180.6, 130.0), (181.85, 128.75)])          # D1 -> between D5/D6 -> F1

# ================================ +5V ==================================================================
f2, c30, tp1 = P('F1', 2), P('C30', 1), P('TP1', 1)
B.track('+5V', BIG, [c30, (f2[0], c30[1]), f2])
B.track('+5V', BIG, [f2, (f2[0], 130.45), P('D5', 2)])
B.track('+5V', MID, [(f2[0], 127.0), tp1, (175.9, 127.0)])
pvia('+5V', 175.9, 126.7); pvia('+5V', 175.9, 127.4)
B.track('+5V', MID, [(175.9, 126.7), (175.9, 127.4)])
r33 = P('R33', 1); B.track('+5V', SM, [r33, (r33[0], 126.5), (r33[0] + 0.5, 127.0)])
r13 = P('R13', 1); B.track('+5V', SM, [(c30[0], c30[1] - 0.725), (c30[0], 124.6), (r13[0] - 0.41, 124.6), (r13[0], 124.19), r13])
# B.Cu trunk to U3: VIN (pins 1/2) via two power vias west of the pins; VBIAS (pin 4) via its own via
u1, u2_, u4 = P('U3', 1), P('U3', 2), P('U3', 4)
B.track('+5V', 0.28, [u1, u2_])
pvia('+5V', 173.75, 113.25); pvia('+5V', 173.75, 112.6)
B.track('+5V', MID, [u1, (173.75, 113.25), (173.75, 112.6)])
via('+5V', 174.37, 115.25); B.track('+5V', SM, [u4, (174.37, 115.25)])
B.track('+5V', BIG, [(175.9, 127.4), (175.9, 125.9), (172.9, 122.9), (172.9, 114.1), (173.75, 113.25), (173.75, 112.6)], 'B')
B.track('+5V', SM, [(174.37, 115.25), (173.67, 115.25), (172.9, 114.48)], 'B')

# ================================ +5V_SW / +5V_A4 ======================================================
u7, u8 = P('U3', 7), P('U3', 8)
B.track('/+5V_SW', 0.28, [u7, u8])
B.track('/+5V_SW', MID, [u8, (u8[0], 112.0), (u8[0] - 0.35, P('JP1', 1)[1]), P('JP1', 1)])
jp2, j3, jc = P('JP1', 2), P('J2', '3'), P('J2', 'C')
B.track('/+5V_A4', BIG, [jp2, (jp2[0], 109.4), (jp2[0] - 2.26, 109.4 - 2.26), j3])
B.track('/+5V_A4', BIG, [j3, jc])
# B.Cu bus under the shifters, from J2 pin 3 (through-hole) west to IC3
BUS_Y = 109.5
B.track('/+5V_A4', BIG, [j3, (j3[0], BUS_Y - 0.8), (j3[0] - 0.8, BUS_Y), (130.175, BUS_Y)], 'B')
for ic, cap in (('IC1', 'C50'), ('IC2', 'C52'), ('IC3', 'C54')):
    p1, c1 = P(ic, 1), P(cap, 1)
    B.track('/+5V_A4', 0.4, [p1, (p1[0], c1[1] - 0.4), (p1[0] + 0.4, c1[1]), c1])
    vx = c1[0] + 0.635
    via('/+5V_A4', vx, c1[1]); B.track('/+5V_A4', 0.4, [c1, (vx, c1[1])])
    B.track('/+5V_A4', MID, [(vx, c1[1]), (vx, BUS_Y + 0.8), (vx + 0.8, BUS_Y)], 'B')
j4 = P('J4', 1)
B.track('/+5V_A4', BIG, [j4, (j4[0], BUS_Y + 0.8), (j4[0] + 0.8, BUS_Y)], 'B')
tp2, r15 = P('TP2', 1), P('R15', 1)
via('/+5V_A4', 171.2, 116.6)
B.track('/+5V_A4', SM, [tp2, (170.4, tp2[1]), (169.2, 115.4), r15])
B.track('/+5V_A4', MID, [(171.2, 116.6), (171.2, BUS_Y + 0.8), (172.0, BUS_Y)], 'B')
# D6 anode, C35, R34: B.Cu spur up the east side to a via next to JP1 pin 2
d6, c35, r34 = P('D6', 2), P('C35', 1), P('R34', 1)
via('/+5V_A4', d6[0], 134.35); B.track('/+5V_A4', MID, [d6, (d6[0], 134.35)])
via('/+5V_A4', 178.7, 118.05); B.track('/+5V_A4', MID, [(178.7, 118.05), (r34[0], 117.44), r34])
via('/+5V_A4', 178.2, 110.6); B.track('/+5V_A4', MID, [(178.2, 110.6), (177.95, jp2[1]), jp2])
B.track('/+5V_A4', MID, [(d6[0], 134.35), (178.7, 134.1), (178.7, 118.05), (178.2, 117.55), (178.2, 110.6)], 'B')
B.track('/+5V_A4', MID, [c35, (c35[0] + 0.6, r34[1]), r34])

# ================================ +5V_LDO, U2 ==========================================================
B.track('/+5V_LDO', BIG, [P('D5', 1), P('D6', 1)])
B.track('/+5V_LDO', BIG, [P('D5', 1), (182.25, 130.6), (182.85, 130.0), (P('U2', 3)[0], 130.0)])
u2 = b.FindFootprintByReference('U2')
tab = max([p for p in u2.Pads() if p.GetNumber() == '2'], key=lambda p: p.GetSize().x * p.GetSize().y)
tx, ty = tab.GetPosition().x / 1e6, tab.GetPosition().y / 1e6
tb = tab.GetBoundingBox()
pin2 = min([p for p in u2.Pads() if p.GetNumber() == '2'], key=lambda p: p.GetSize().x * p.GetSize().y)
B.track('+3V3', BIG, [(pin2.GetPosition().x / 1e6, pin2.GetPosition().y / 1e6), (tx, ty)])   # pin 2 -> tab
yv = tb.GetTop() / 1e6 - 0.45
for dx in (-1.0, 0.0, 1.0):
    pvia('+3V3', tx + dx, yv)
    B.track('+3V3', MID, [(tx + dx, yv), (tx + dx, tb.GetTop() / 1e6 + 0.3)])
place_near_pad(B, 'U2', 1, ['N', 'E', 'NE'])
B.save(sys.argv[1])
print('stage 4c done')
