#!/usr/bin/env python3
"""Route power board v1.1 (placement from gen_pcb.py). Edits the board in place. Usage: route_v11.py board.kicad_pcb
- +5V (0.8): J2-B -> 45 deg into the J2 pin 1 / 2 gap -> straight down to U1 VIN; J3 pin 1 straight across into VIN.
  Bottom: VIN -> C3 -> C1 -> C2 through their +5V pads, and back C2 -> C1 -> C3 -> U1 GND through their GND pads.
- HV (0.5, 1 mm clearance): U1 VOUT -> 45 deg -> up into J2-6; VOUT -> TP3 straight across. Bottom: VOUT -> R4 -> R5 -> U1 GND
  in one straight column.
- GND: THT pads sit in the pours on both layers; stitching vias tie the two pours together."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../hp5x21_interface_v2/gen/route'))
from rlib import Board
from viaplace import via_ok

B = Board(sys.argv[1])
P = B.pad
VIN, GND2, VOUT, GND4 = P('U1', 1), P('U1', 2), P('U1', 3), P('U1', 4)

# ---- +5V ------------------------------------------------------------------------------------------------
jb = P('J2', 'B')
gap_x = (P('J2', 1)[0] + P('J2', 2)[0]) / 2                     # centre of the J2 pin 1 / 2 gap
assert abs(gap_x - VIN[0]) < 0.005, (gap_x, VIN)
B.track('+5V', 0.8, [jb, (gap_x, jb[1] + (jb[0] - gap_x)), VIN])
B.track('+5V', 0.8, [P('J3', 1), VIN])
c3, c1, c2 = P('C3', 1), P('C1', 1), P('C2', 1)
B.track('+5V', 0.8, [VIN, (c3[0], VIN[1] + (c3[0] - VIN[0])), c3, c1, c2], 'B')
g3, g1, g2 = P('C3', 2), P('C1', 2), P('C2', 2)
B.track('GND', 0.8, [g2, g1, g3, (GND2[0], g3[1] + (g3[0] - GND2[0])), GND2], 'B')

# ---- HV -------------------------------------------------------------------------------------------------
j6 = P('J2', 6)
B.track('/HV', 0.5, [VOUT, (j6[0], VOUT[1] - (j6[0] - VOUT[0])), j6])
B.track('/HV', 0.5, [VOUT, P('TP3', 1)])
B.track('/HV', 0.5, [VOUT, P('R4', 1)], 'B')
B.track('Net-(R4-Pad2)', 0.5, [P('R4', 2), P('R5', 1)], 'B')
B.track('GND', 0.8, [P('R5', 2), GND4], 'B')

# ---- GND stitching --------------------------------------------------------------------------------------
for x, y in [(104.5, 112.0), (104.5, 130.0), (112.0, 121.0), (127.0, 130.0), (127.0, 124.0),
             (142.0, 130.0), (149.5, 130.0), (149.5, 112.0), (128.0, 112.0)]:
    assert via_ok(B.b, 'GND', x, y, 0.8, 0.4) is True, (x, y, via_ok(B.b, 'GND', x, y, 0.8, 0.4, why=True))
    B.via('GND', x, y, 0.8, 0.4)

B.save(sys.argv[1])
print('routed')
