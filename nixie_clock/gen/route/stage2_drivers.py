#!/usr/bin/env python3
"""Stage 2, drivers: base lines to the resistor packs, packs to the 595s, emitter vias. Usage: stage2_drivers.py board"""
import sys
from rlib import Board
from layout import Q, RN, SR_X, SR_Y, SWAP, ROW1_Y, ROW2_Y
B = Board(sys.argv[1]); W = 0.2
netof = lambda r, p: next(q.GetNetname() for q in B.b.FindFootprintByReference(r).Pads() if q.GetNumber() == str(p))

for q, (x, y, row, t, p) in Q.items():
    # emitter: via under the body, between the base and emitter pads (1 mm from the collector)
    ex, ey = B.pad(q, 2); vy = round(y - 1.18, 3)
    B.via('GND', x, vy); B.track('GND', 0.25, [(ex, ey), (round(ex + (ey - vy), 4), vy), (x, vy)])
    rn, el = SWAP['rn'][q]; rx, ry = B.pad(rn, 9 - el); bx, by = B.pad(q, 1); net = netof(q, 1); assert net == netof(rn, 9 - el)
    lx = x if row == 1 else bx                         # row 1 lines pass midway between two row 2 parts
    d = abs(lx - rx); top = 37.1
    pts = [(bx, by)]
    if row == 1: pts += [(bx, 44.4), (lx, round(44.4 - abs(lx - bx), 4))]
    pts += [(lx, round(top + d, 4)), (rx, top), (rx, ry)] if d > 0.001 else [(rx, ry)]
    B.track(net, W, pts)

# 595 -> packs. Q0 (pin 15) comes out under the body between pins 1 and 2.
left = lambda u: sorted(((B.pad(*SWAP_RN[n])[0], n) for n, (c, p) in SWAP['sr'].items() if c == u))
SWAP_RN = {f'T{(int(q[1:]) - 1) // 10 + 1}_D{(int(q[1:]) - 1) % 10}': tuple(v) for q, v in SWAP['rn'].items()}
outs = []
for i, X in enumerate(SR_X):
    u = f'U{11 + i}'
    for rx, n in left(u):
        pin = SWAP['sr'][n][1]; px, py = B.pad(u, pin); net = '/' + n; assert netof(u, pin) == net
        head = [(px, py)]
        if pin == '15':
            gx = round((B.pad(u, 1)[0] + B.pad(u, 2)[0]) / 2, 4)
            head = [(px, py), (px, SR_Y - 0.6), (gx, round(SR_Y - 0.6 + px - gx, 4))]; px = gx
        outs.append((px, rx, net, n, head))
assert [o[0] for o in outs] == sorted(o[0] for o in outs) and [o[1] for o in outs] == sorted(o[1] for o in outs)
# lanes counted from the packs (0) towards the 595s. Lines that pass in front of another line's pin or pad need a lower lane;
# four-line groups at levels 0-2, RN3 and RN1 step down in one 45 deg jog once the group in front of them has dropped into its pack.
W, STEP, M = 0.15, 0.3, 0.45
Y0 = B.pad('RN1', 1)[1] - 0.4 - 0.3                    # lane 0, 0.225 from the pack pads
LEVEL = {'RN5': (0,), 'RN4': (1,), 'RN3': (2, 0, 36.35), 'RN2': (1,), 'RN1': (2, 1, 20.6)}      # level, level after the jog, jog x
lane = {}
for seq, s in (([o for o in outs if o[1] < o[0]][::-1], 1), ([o for o in outs if o[1] > o[0]], -1)):
    done = []
    for o in seq:
        lane[o[2]] = max([lane[p[2]] + 1 for p in done if s * p[1] < s * o[0] + M], default=0); done.append(o)
for i, (px, rx, net, n, head) in enumerate(outs):
    k = i % 4; rn = SWAP_RN[n][0]; lv = LEVEL.get(rn)
    ry = B.pad(*SWAP_RN[n])[1]; s = 1 if rx > px else -1; c = min(0.35, abs(rx - px) / 2)
    y = round(Y0 - STEP * (4 * lv[0] + 3 - k if lv else lane[net]), 4)
    pts = head + [(px, round(y - c, 4)), (round(px + s * c, 4), y)]
    if lv and len(lv) == 3:
        xs = round(lv[2] - (3 - k) * STEP * 0.417, 4); d = 4 * STEP * (lv[0] - lv[1]); y2 = round(y + d, 4)
        pts += [(xs, y), (round(xs - d, 4), y2)]; y = y2
    if y > Y0 - 0.01: c = min(c, 0.25)                 # lane next to the pads: finish the corner before the pad
    pts += [(round(rx - s * c, 4), y), (rx, round(y + c, 4)), (rx, ry)]
    B.track(net, W, pts)
B.save(sys.argv[1])
