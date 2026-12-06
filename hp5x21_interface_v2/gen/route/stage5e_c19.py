#!/usr/bin/env python3
"""Stage 5e: C19 (second 10 uF, from the RPi minimal design's LDO output) moves to the RM2, above C40.
Edits the board in place.
- C19 lies horizontal above C40; +3V3 drops down the C40 / C41 gap onto the C40 -> RM2 pin 14 line;
  GND gets its own via above the pad.
- At U1, C19 had been the via end of pins 59/60 -> C20 -> C19 -> via. Keep that order without it:
  pins 59/60 -> C20 -> +3V3 via just east of C20."""
import sys, pcbnew
from rlib import Board
from viaplace import via_ok

B = Board(sys.argv[1])
b = B.b
P = B.pad
mm = lambda v: v / 1e6
TOL = 0.003


def near(p, q):
    return abs(p[0] - q[0]) < TOL and abs(p[1] - q[1]) < TOL


def drop(net, a, c):
    hit = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net and
           {(round(mm(t.GetStart().x), 3), round(mm(t.GetStart().y), 3)), (round(mm(t.GetEnd().x), 3), round(mm(t.GetEnd().y), 3))}
           == {a, c}]
    assert len(hit) == 1, (net, a, c, len(hit))
    b.Delete(hit[0])


def drop_via(net, p):
    hit = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == net and
           near((mm(t.GetPosition().x), mm(t.GetPosition().y)), p)]
    assert len(hit) == 1, (net, p, len(hit))
    b.Delete(hit[0])


def via(net, x, y):
    assert via_ok(b, net, x, y) is True, (net, x, y, via_ok(b, net, x, y, why=True))
    B.via(net, x, y)


# ---- off the U1 corner -----------------------------------------------------------------------------------
drop('+3V3', (151.74, 135.87), (152.82, 135.87))
drop('+3V3', (152.82, 135.87), (153.15, 136.2))
drop('+3V3', (153.15, 136.2), (153.15, 137.35))
drop_via('+3V3', (153.15, 137.35))
drop('GND', (155.05, 136.2), (156.15, 136.2))
drop_via('GND', (156.15, 136.2))

# ---- above C40 -------------------------------------------------------------------------------------------
# Beside C40 doesn't fit (0805 courtyards need ~1.95 mm, which puts C19's pad 0.2 from the edge). Above it, lying
# horizontal: the +3V3 pad sits over the C40 / C41 gap and drops straight down it (centred) onto the C40 -> pin 14
# diagonal; GND gets its own via north of the pad.
def pad_bb(ref, num):
    p = [q for q in b.FindFootprintByReference(ref).Pads() if q.GetNumber() == str(num)][0]
    return p.GetBoundingBox()


c40l, c41l = mm(pad_bb('C40', 1).GetRight()), mm(pad_bb('C41', 1).GetLeft())   # pad edges either side of the gap
xg = round((c40l + c41l) / 2, 3)                                    # gap centre
c19 = b.FindFootprintByReference('C19')
c19.SetOrientationDegrees(180)                                      # pad 1 (+3V3) east
c19.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(xg - 0.95), pcbnew.FromMM(116.3)))
p1, p2 = P('C19', 1), P('C19', 2)
assert abs(p1[0] - xg) < 0.01 and p1[0] > p2[0], (p1, p2, xg)
# join the diagonal (103.45,120.55) -> (104.4,121.5) at x = xg: split it there
a, c = (103.45, 120.55), (104.4, 121.5)
yj = round(a[1] + (xg - a[0]), 3)
drop('+3V3', a, c)
B.track('+3V3', 0.381, [a, (xg, yj), c])
B.track('+3V3', 0.381, [p1, (xg, yj)])
gv = (p2[0], round(p2[1] - 1.1, 3))
via('GND', *gv)
B.track('GND', 0.381, [p2, gv])

# ---- C20's via, now that C19 is gone from beside it ------------------------------------------------------
c20 = P('C20', 1)
V20 = (c20[0] + 0.85, c20[1])
via('+3V3', *V20)
B.track('+3V3', 0.2, [c20, V20])

B.save(sys.argv[1])
print('stage 5e done')
