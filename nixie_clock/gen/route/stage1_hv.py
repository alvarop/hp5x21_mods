#!/usr/bin/env python3
"""Stage 1, 170 V: every cathode from its tube pin to its transistor, the anodes, the supply trunk and the bleeder.
All at 1 mm from everything. Five cathodes per tube run on F.Cu to transistor row 1; the other five wrap around the
pin circle on B.Cu to row 2. V2/V4 are the mirror image of V1/V3. Usage: stage1_hv.py board (edits in place)"""
import sys
from rlib import Board
from layout import Q, DIGIT, TUBE_X, TUBE_Y, ROW1_Y, ROW2_Y
B = Board(sys.argv[1]); W = 0.25
dest = {(t, p): x for x, y, row, t, p in Q.values()}
MIR = {1: 11, 2: 10, 3: 9, 4: 8, 5: 7, 6: 6, 7: 5, 8: 4, 9: 3, 10: 2, 11: 1}
C1Y = ROW1_Y + 0.94; C2Y = ROW2_Y + 0.94; VY = C2Y + 1.18

# paths for V1, relative to the tube centre; the last point's x is the transistor's
F = {10: [(-4.07, -2.35), (-6.75, -5.03)], 11: [(-2.35, -4.07), (-3.25, -4.97)], 1: [(2.35, -4.07), (0.25, -6.17)],
     2: [(4.07, -2.35), (4.6, -2.88), (4.6, -6.3), (3.75, -7.15)], 3: [(4.7, 0), (7.25, -2.55)]}
BK = {9: [(-4.7, 0), (-5.9, 0), (-6.4, -0.5), (-6.4, -3.33), (-1.5, -8.23)],
      8: [(-4.07, 2.35), (-7.15, 2.35), (-7.65, 1.85), (-7.65, -3.85), (-5.0, -6.5)],
      7: [(-2.35, 4.07), (-2.85, 4.57), (-8.4, 4.57), (-8.9, 4.07), (-8.9, -5.6), (-8.5, -6.0)],
      4: [(4.07, 2.35), (6.6, 2.35), (7.1, 1.85), (7.1, -2.63), (2.0, -7.73)],
      5: [(2.35, 4.07), (2.85, 4.57), (7.85, 4.57), (8.35, 4.07), (8.35, -3.15), (5.5, -6.0)]}
for t, cx in TUBE_X.items():
    m = 1 if t in (1, 3) else -1
    for layer, table in (('F', F), ('B', BK)):
        for p, pts in table.items():
            pin = p if m == 1 else MIR[p]
            net = f'/T{t}_K{DIGIT[pin]}'
            x = dest[(t, pin)]
            path = [(round(cx + m * a, 4), round(TUBE_Y + b, 4)) for a, b in pts]
            hx, hy = B.pad(f'V{t}', pin)
            assert abs(hx - path[0][0]) < 0.02 and abs(hy - path[0][1]) < 0.02, (net, hx, hy, path[0])
            assert abs(path[-1][0] - x) < 0.001, (net, path[-1], x)
            if layer == 'F':
                B.track(net, W, path + [(x, C1Y)])
            else:
                B.track(net, W, path + [(x, VY)], 'B'); B.via(net, x, VY); B.track(net, W, [(x, VY), (x, C2Y)])
    # anode: resistor to pin 6 along the front edge
    rx, ry = B.pad(f'R4{t}', 2); a = 1 if rx < cx else -1; px, py = B.pad(f'V{t}', 6)
    B.track(f'/ANODE{t}', W, [(rx, ry), (rx, 62.4), (rx + a * 1.5, 63.9), (px - a * 1.1, 63.9), (px, 62.8), (px, py)])

T = 0.5                                      # +170V
TY = 49.5                                    # trunk on In2
ux, uy = B.pad('U7', 3); bx, by = B.pad('R45', 1); ax, ay = B.pad('R41', 1)
fy = 27.4                                    # straight out of the module pad, then split: bleeder / trunk
B.track('+170V', T, [(ux, uy), (ux, fy), (bx, round(fy + bx - ux, 4)), (bx, by)])
B.track('+170V', T, [(ux, fy), (1.6, round(fy + ux - 1.6, 4)), (1.6, round(TY - ax + 1.6, 4)), (ax, TY)])
for r, d in (('R41', 0), ('R42', 0.6), ('R43', -0.6), ('R44', 0)):          # each resistor straight up, to its own via on the trunk
    x, y = B.pad(r, 1); B.via('+170V', x + d, TY)
    B.track('+170V', T, [(x, y), (x, TY)] if not d else [(x, y), (x, TY + 0.6), (round(x + d, 4), TY)])
B.track('+170V', T, [(ax, TY), (B.pad('R44', 1)[0], TY)], 'In2')
B.track('/HV_BLEED', W, [B.pad('R45', 2), B.pad('R46', 1)])
x, y = B.pad('R46', 2); B.via('GND', x, y + 1.0); B.track('GND', T, [(x, y), (x, round(y + 1.0, 4))])     # away from the 170 V end
B.save(sys.argv[1])
