#!/usr/bin/env python3
"""Route power board v1.2 (placement from place_v12.py). Edits in place; run refill.py afterwards.
- +5V (0.8), top: J2-B -> centred through the J2 pin 2 / 3 gap -> two vias above C2; J3 joins at 45 deg.
  Bottom: vias -> C2 -> C1 -> C3 -> U1 VIN, so the supply passes the caps before the module.
- HV (0.5, 1 mm clearance), bottom only: J2-6 -> U1 HV; U1 HV -> R4 -> TP3 in one straight line; R4 -> R5.
- GND: pours on both sides; every bottom GND pad also gets a stub and via (none under the module).
Usage: route_v12.py board.kicad_pcb"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../hp5x21_interface_v2/gen/route'))
from rlib import Board
from viaplace import via_ok

B = Board(sys.argv[1])
P = B.pad
assert not list(B.b.GetTracks()), 'already routed'

# ---- +5V ----
jb, j3 = P('J2', 'B'), P('J3', 1)
gx = (P('J2', 2)[0] + P('J2', 3)[0]) / 2
c2, c1, c3, vin = P('C2', 1), P('C1', 1), P('C3', 1), P('U1', 1)
v1, v2 = (c2[0], c2[1] - 2.7), (c2[0], c2[1] - 1.6)
ty, by = j3[1] + 1.5, 118.0                 # J3 joins the trunk at ty; the trunk turns at by
B.track('+5V', 0.8, [jb, (gx, jb[1] + gx - jb[0]), (gx, ty), (gx, by), (gx + v1[1] - 1 - by, v1[1] - 1), (v1[0] - 1, v1[1] - 1), v1, v2])
B.track('+5V', 0.8, [j3, (gx - 1.5, j3[1]), (gx, ty)])
for v in (v1, v2):
    B.via('+5V', *v, 0.8, 0.4)
B.track('+5V', 0.8, [v1, v2, c2, c1, c3, vin], 'B')

# ---- HV ----
j6, r4, tp = P('J2', 6), P('R4', 1), P('TP3', 1)
hy = P('U1', 3)[1]
assert abs(hy - r4[1]) < .001 and abs(hy - tp[1]) < .001
hx = 135.2                                  # on the pad's toe, clear of the no-copper area
B.track('/HV', 0.5, [j6, (j6[0], hy - (j6[0] - hx)), (hx, hy), r4, tp], 'B')
B.track('Net-(R4-Pad2)', 0.5, [P('R4', 2), P('R5', 1)], 'B')

# ---- GND stubs + vias, then stitching ----
def gnd(x, y):
    assert via_ok(B.b, 'GND', x, y, 0.8, 0.4) is True, (x, y, via_ok(B.b, 'GND', x, y, 0.8, 0.4, why=True))
    B.via('GND', x, y, 0.8, 0.4)
g2, g1, g3, r5 = P('C2', 2), P('C1', 2), P('C3', 2), P('R5', 2)
B.track('GND', 0.8, [g2, g1, g3], 'B')
for g in (g2, g1, g3):
    gnd(141.1, g[1]); B.track('GND', 0.8, [g, (141.1, g[1])], 'B')
gnd(143.8, r5[1]); B.track('GND', 0.5, [r5, (143.8, r5[1])], 'B')
u2, u4 = P('U1', 2), P('U1', 4)
for x in (u2[0] - 1.9, u2[0] + 1.9):
    gnd(x, 131.4); B.track('GND', 0.8, [(u2[0], 131.4), (x, 131.4)], 'B')
gnd(u4[0] - 1.7, 111.9); B.track('GND', 0.8, [(u4[0], 111.9), (u4[0] - 1.7, 111.9)], 'B')
for x, y in [(105.0, 111.5), (105.0, 130.0), (112.0, 121.0), (115.0, 130.0), (149.0, 130.0), (149.0, 119.0), (130.0, 111.2), (133.5, 131.7)]:
    gnd(x, y)
for r in ('C1', 'C2', 'C3'):                # refs clear of the GND vias
    t = [f for f in B.b.GetFootprints() if f.GetReference() == r][0].Reference()
    p = t.GetPosition(); p.x = 143100000; t.SetPosition(p)
B.save(sys.argv[1])
