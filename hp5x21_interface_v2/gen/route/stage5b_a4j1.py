#!/usr/bin/env python3
"""Stage 5b: shifter A side (5 V) -> J2 (A4J1 edge connector). Edits the board in place.
Each shifter's eight A pins fan out to its J2 columns at 0.2 mm, nested, no crossings:
  up, 45 deg onto a row, horizontal, 45 deg up to x_t, straight up.
Number-row pads are entered from below. Letter-row pads are reached through the middle of the gap between
two number-row pads (x_letter - 1.98), then one 45 deg diagonal ends on the letter pad's centre.
Traces moving west take rows south -> north from the west-most out; traces moving east likewise from the
east-most; a trace whose shift is smaller than its two bends goes with a single 45 deg diagonal."""
import sys
from rlib import Board

B = Board(sys.argv[1])
b = B.b
P = B.pad
W = 0.2
ROW0, PITCH, D1, YV, YG = 110.6, 0.4, 0.3, 108.75, 105.55
GAP = 3.96 / 2


def net_of(ref, num):
    return [p.GetNetname() for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == str(num)][0]


j2 = {p.GetNetname(): (p.GetNumber(), p.GetPosition().x / 1e6, p.GetPosition().y / 1e6)
      for p in b.FindFootprintByReference('J2').Pads() if p.GetNetname().startswith('/IO')}

for ic in ('IC1', 'IC2', 'IC3'):
    pins = [10, 9, 8, 7, 6, 5, 4, 3]                    # A7 .. A0, west -> east
    tr = []
    for n in pins:
        net = net_of(ic, n)
        num, xj, yj = j2[net]
        letter = not num.isdigit()
        xa, ya = P(ic, n)
        tr.append(dict(net=net, xa=xa, ya=ya, xt=xj - GAP if letter else xj, xj=xj, yj=yj, letter=letter))
    xs = [t['xt'] for t in tr]
    assert xs == sorted(xs), (ic, xs)
    west = [t for t in tr if t['xt'] < t['xa']]
    east = [t for t in tr if t['xt'] >= t['xa']][::-1]  # east-most first
    for grp, s in ((west, -1), (east, +1)):
        for i, t in enumerate(grp):
            yr = ROW0 - PITCH * i
            d2 = yr - YV
            shift = abs(t['xt'] - t['xa'])
            xa, xt = t['xa'], t['xt']
            if shift <= D1 + d2:                       # one diagonal is enough
                pts = [(xa, t['ya']), (xa, YV + shift), (xt, YV)]
            else:
                pts = [(xa, t['ya']), (xa, yr + D1), (xa + s * D1, yr), (xt - s * d2, yr), (xt, YV)]
            if t['letter']:
                pts += [(xt, YG), (t['xj'], YG - GAP)]
                assert abs(YG - GAP - t['yj']) < 1e-6
            else:
                pts += [(xt, t['yj'])]
            B.track(t['net'], W, pts)

B.save(sys.argv[1])
print('stage 5b done')
