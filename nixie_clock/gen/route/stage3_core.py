#!/usr/bin/env python3
"""Stage 3, RP2354A: core regulator copper of Raspberry Pi's RP2350A minimal design, supply rings, decoupling, crystal.
Usage: stage3_core.py board"""
import sys
from rlib import Board
from layout import UX, UY
B = Board(sys.argv[1])
T = lambda pts: [(round(UX + x, 4), round(UY + y, 4)) for x, y in pts]
def z(net, prio, pts, name, minw=0.15): B.zone(net, T(pts), 'F', prio, 0.15, minw, name=name)
P = lambda r, n: B.pad(r, n)
# --- regulator corner and rings, as in the reference (coordinates relative to U1) ---
z('+1V1', 3, [(2.2, 2.2), (-2.2, 2.2), (-2.2, -2.2), (2.2, -2.2)], 'CORE_1V1_RING')
z('+3V3', 1, [(2.8, 2.8), (-2.8, 2.8), (-2.8, -2.8), (2.8, -2.8)], 'CORE_3V3_RING')
z('+1V1', 6, [(1.65, -5.3), (1.65, -8.05), (0.95, -8.05), (0.95, -6.2), (1.25, -5.9), (1.25, -5.75), (1.05, -5.75), (0.7, -6.1), (0.5, -6.1), (0.2, -5.8), (0.2, -5.2), (0.5, -4.9), (1.0, -4.9)], 'CORE_1V1_REG')
z('+3V3', 7, [(1.5, -2.7), (1.5, -4.05), (1.25, -4.3), (1.25, -4.85), (1.7, -4.85), (1.7, -2.7)], 'CORE_3V3_REG')
z('GND', 4, [(2.3, -3.15), (2.3, -4.85), (2.45, -4.85), (2.45, -5.3), (2.3, -5.3), (2.3, -5.8), (3.1, -5.8), (3.4, -5.5), (3.4, -4.75), (2.5, -3.85), (2.5, -3.15)], 'CORE_GND_REG')
z('/VREG_LX', 5, [(1.9, -3.15), (1.9, -3.95), (1.85, -4.0), (1.85, -6.15), (2.35, -6.65), (2.35, -8.05), (3.05, -8.05), (3.05, -6.35), (2.75, -6.05), (2.3, -6.05), (2.15, -5.9), (2.15, -4.0), (2.1, -3.95), (2.1, -3.15)], 'CORE_LX')
B.track('+1V1', 0.15, T([(1.175, -3.463), (1.175, -4.05), (0.9, -4.325), (0.9, -5.1)]))
for v in ((0.5, -2.15), (0.5, -5.1), (0.5, -5.8)): B.via('+1V1', *T([v])[0])
B.track('+1V1', 0.6, T([(0.5, -2.15), (0.5, -5.8)]), 'B')
B.track('/VREG_AVDD', 0.15, T([(2.8, -3.45), (2.8, -3.6), (3.64, -4.44), (3.64, -4.97), (4.2, -5.53)])); B.track('/VREG_AVDD', 0.2, T([(4.2, -5.53), (4.2, -6.39)]))
B.track('GND', 0.4, T([(4.2, -4.57), (4.2, -4.2), (3.85, -3.85)]))
for v in ((3.85, -3.85), (3.1, -4.85), (3.1, -5.55)): B.via('GND', *T([v])[0])
# --- supply pins: a stub inwards to the ring, and pin -> capacitor ---
for n, net in {1: '+3V3', 11: '+3V3', 20: '+3V3', 30: '+3V3', 38: '+3V3', 44: '+3V3', 45: '+3V3', 53: '+3V3', 54: '+3V3', 6: '+1V1', 23: '+1V1', 39: '+1V1'}.items():
    x, y = P('U1', n); r = 2.6 if net == '+3V3' else 2.05; dx, dy = x - UX, y - UY
    B.track(net, 0.2, [(x, y), (round(UX + (r if dx > 0 else -r), 4), y) if abs(dx) > 3.4 else (x, round(UY + (r if dy > 0 else -r), 4))])
for sx in (-1, 1):
    for sy in (-1, 1): B.via('+3V3', UX + 2.5 * sx, UY + 2.5 * sy)
def stub(net, a, b, w=0.2):                            # straight, then 45 deg into the capacitor pad
    (x1, y1), (x2, y2) = a, b
    if abs(x2 - x1) > abs(y2 - y1): m = (round(x2 - (1 if x2 > x1 else -1) * abs(y2 - y1), 4), y1)
    else: m = (x1, round(y2 - (1 if y2 > y1 else -1) * abs(x2 - x1), 4))
    B.track(net, w, [a, m, b])
for pin, cap, net in ((1, 'C13', '+3V3'), (11, 'C15', '+3V3'), (30, 'C16', '+3V3'), (38, 'C14', '+3V3'), (45, 'C17', '+3V3'),
                      (6, 'C8', '+1V1'), (23, 'C10', '+1V1'), (39, 'C11', '+1V1')):
    a, b = P('U1', pin), P(cap, 1)
    if pin in (38, 39, 45, 1):
        s = 1 if b[0] > a[0] else -1; e = round(b[0] - s * 0.35, 4); d = abs(b[1] - a[1])
        B.track(net, 0.2, [a, (round(e - s * d, 4), a[1]), (e, b[1]), b])
    elif pin == 30: e = round(b[0] - 0.29, 4); B.track(net, 0.2, [a, (a[0], round(b[1] - (e - a[0]), 4)), (e, b[1]), b])
    else: stub(net, a, b)
x20, y20 = P('U1', 20); cx, cy = P('C18', 1); B.track('+3V3', 0.2, [(x20, y20), (x20, round(cy - (x20 - cx), 4)), (cx, cy)])
x53, y53 = P('U1', 53); x54, _ = P('U1', 54); cx, cy = P('C12', 1)
B.track('+3V3', 0.15, [(x53, y53), (x53, 7.12), (x54, 6.72), (round(x54 - (6.72 - cy), 4), cy), (cx, cy)]); B.track('+3V3', 0.15, [(x54, y53), (x54, 6.72)])
# --- capacitor vias: 3V3 pad and GND pad each to its own via ---
V = {('C13', 1): (0, -.71), ('C13', 2): (0, -.71), ('C15', 1): (0, .71), ('C15', 2): (0, .71), ('C8', 2): (-.69, 0), ('C17', 1): (0, -.71), ('C17', 2): (.69, 0),
     ('C11', 2): (.69, 0), ('C14', 2): (.69, 0), ('C16', 1): (0, .71), ('C16', 2): (.69, 0), ('C18', 1): (-.72, 0), ('C18', 2): (-.72, 0),
     ('C12', 1): (0, .71), ('C12', 2): (0, -.69), ('R3', 1): (.73, 0), ('C3', 2): (-.69, 0), ('C4', 2): (.69, 0)}
for (r, n), (dx, dy) in V.items():
    x, y = P(r, n); net = 'GND' if n == 2 else '+3V3'
    B.via(net, x + dx, y + dy); B.track(net, 0.25, [(x, y), (round(x + dx, 4), round(y + dy, 4))])
# --- crystal ---
W = 0.15
px, py = P('U1', 21); xx, xy = P('X1', 1); lx = 46.6
B.track('/XIN', W, [(px, py), (px, round(15.6 - (px - lx), 4)), (lx, 15.6), (lx, 18.0)]); B.track('/XIN', W, [(xx, xy), P('C3', 1)])
px, py = P('U1', 22); rx, ry = P('R2', 1); B.track('/XOUT', W, [(px, py), (px, round(ry - (px - rx), 4)), (rx, ry)])
n = 'Net-(C4-Pad1)'; rx, ry = P('R2', 2); tx, ty = P('X1', 3)
B.track(n, W, [(rx, ry), (47.0, round(ry + rx - 47.0, 4)), (47.0, round(ty - 0.22, 4)), (47.22, ty), (tx, ty)]); B.track(n, W, [(tx, ty), P('C4', 1)])
gx, gy = P('X1', 4); cx, cy = P('C10', 2); B.track('GND', 0.25, [(cx, cy), (cx, round(gy - (cx - gx), 4)), (gx, gy)]); B.via('GND', gx + 1.1, gy); B.track('GND', 0.25, [(gx, gy), (gx + 1.1, gy)])
gx, gy = P('X1', 2); B.via('GND', gx - 1.1, gy); B.track('GND', 0.25, [(gx, gy), (gx - 1.1, gy)])
B.save(sys.argv[1])
