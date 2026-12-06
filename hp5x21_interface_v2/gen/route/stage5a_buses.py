#!/usr/bin/env python3
"""Stage 5a: U1 -> shifter B-side buses (3.3 V side). Edits the board in place.
Every bus is a set of nested parallel traces: verticals, 45 deg diagonals and horizontals only. Adjacent
diagonals keep >= 0.5 mm in (x +/- y), i.e. 0.35 mm centre-to-centre at 45 deg (0.2 mm trace + 0.15 gap).
Width: 0.15 mm out of the QFN / between the decoupling caps, 0.2 mm from the first bend on.
- IC1 <- GPIO4-11 (U1 top row, right): up, jog right in two stacks (the west four pass north of C15's GND
  via), right, up-right into the pins.
- IC2 <- GPIO12-19: the four lanes between C17 and C8 jog left under the pins; pins 16-19 go diagonally
  up-left straight from the QFN.
- IC3 <- GPIO20-27 (pin 20 + left column 21-28): up-left off the corner, west under IC2, up-left into IC3.
  C21 (pin 24 decoupling) sat in that corner: it moves into the pocket between the pin 20 and pin 21 traces.
- ~OE gets a via under pin 22 of each shifter (the B.Cu run comes with the control signals)."""
import sys, pcbnew
from rlib import Board
from viaplace import via_ok, place_near_pad

B = Board(sys.argv[1])
b = B.b
P = B.pad
TH, W = 0.15, 0.2
r3 = lambda v: round(v, 4)


def net_of(ref, num):
    return [p.GetNetname() for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == str(num)][0]


def drop_tracks(net, keep=lambda t: False):
    for t in list(b.GetTracks()):
        if t.GetNetname() == net and t.GetClass() == 'PCB_TRACK' and not keep(t):
            b.Remove(t)


def via(net, x, y):
    assert via_ok(b, net, x, y), (net, x, y, via_ok(b, net, x, y, why=True))
    B.via(net, x, y)


def lane_end(net, y_end=121.35):
    """the stage-2 lane's last vertical segment for net (ends at y_end); returns (track, x)"""
    for t in b.GetTracks():
        if t.GetNetname() == net and t.GetClass() == 'PCB_TRACK':
            for q in (t.GetEnd(), t.GetStart()):
                if abs(q.y / 1e6 - y_end) < 1e-3:
                    return t, q.x / 1e6
    raise KeyError(net)


def set_lane(net, ya):
    """move the lane's end from 121.35 to ya (shorten or extend, still 0.15)"""
    t, x = lane_end(net)
    other = t.GetStart() if abs(t.GetEnd().y / 1e6 - 121.35) < 1e-3 else t.GetEnd()
    b.Remove(t)
    B.track(net, TH, [(other.x / 1e6, other.y / 1e6), (x, ya)])
    return x


def bpin(ic, n):
    return P(ic, n)


# ======================================================================================================
# IC1 <- U1 pins 9,8,7,6 | 4,3,2,1 (lanes west -> east) -> IC1 pins 14..21 (west -> east)
# ======================================================================================================
YB1 = 118.95                                   # end of the final diagonal; short vertical into the pad
ic1_pins = [14, 15, 16, 17, 18, 19, 20, 21]
u1_top1 = [9, 8, 7, 6, 4, 3, 2, 1]
rows1 = [119.91, 120.31, 120.71, 121.11, 121.51, 121.91, 122.31, 122.71]   # north -> south
for i, (up, ip) in enumerate(zip(u1_top1, ic1_pins)):
    net = net_of('U1', up)
    assert net == net_of('IC1', ip), (up, ip, net, net_of('IC1', ip))
    yh = rows1[i]
    if i < 4:   # west four: diagonal must stay NW of C15's GND via (149.64,121.565): x+y <= 270.566 - 0.5*(3-i)
        t, x = lane_end(net)
        k = 270.4025 - 0.5 * (3 - i)
        ya = k - x
    else:       # east four: short 45 deg step, k spaced 0.6 apart
        t, x = lane_end(net)
        ya = yh + 0.2
    set_lane(net, ya)
    x1, y1 = bpin('IC1', ip)
    d1 = ya - yh
    d2 = yh - YB1
    B.track(net, TH, [(x, ya), (x + d1, yh)])          # still at lane pitch: thin until the horizontal
    B.track(net, W, [(x + d1, yh), (x1 - d2, yh), (x1, YB1), (x1, y1)])

# ======================================================================================================
# IC2 right four <- lanes between C17 and C8 (U1 pins 14,13,12,11) -> IC2 pins 18..21
# ======================================================================================================
YB2 = 119.05
rows2 = [120.7, 120.3, 119.9, 119.5]           # west lane is the south row
k_prev = None
for i, (up, ip) in enumerate(zip([14, 13, 12, 11], [18, 19, 20, 21])):
    net = net_of('U1', up)
    assert net == net_of('IC2', ip), (up, ip)
    t, x = lane_end(net)
    c = x - 121.35 if i == 0 else k_prev + 0.5          # x - y on the first up-left diagonal
    ya = min(121.35, x - c)
    k_prev = x - ya
    set_lane(net, ya)
    x1, y1 = bpin('IC2', ip)
    yh = rows2[i]
    B.track(net, TH, [(x, ya), (x - (ya - yh), yh)])
    B.track(net, W, [(x - (ya - yh), yh), (x1 + (yh - YB2), yh), (x1, YB2), (x1, y1)])

# ======================================================================================================
# IC2 left four <- U1 pins 19,18,17,16 straight up-left from the QFN -> IC2 pins 14..17
# ======================================================================================================
for i, (up, ip) in enumerate(zip([19, 18, 17, 16], [14, 15, 16, 17])):
    net = net_of('U1', up)
    assert net == net_of('IC2', ip), (up, ip)
    drop_tracks(net)
    px, py = P('U1', up)
    y1 = 124.0 - 0.1 * i
    x1, yp = bpin('IC2', ip)
    B.track(net, TH, [(px, py), (px, y1)])
    B.track(net, W, [(px, y1), (x1, y1 - (px - x1)), (x1, yp)])

# ======================================================================================================
# IC3 <- U1 pin 20 + left column 21,22,23,25,26,27,28 -> IC3 pins 21..14 (east -> west)
# ======================================================================================================
# C21 out of the corner, into the pocket between the pin 20 and pin 21 traces
c21 = b.FindFootprintByReference('C21')
old_vias = {(140.74, 123.715), (140.105, 125.28)}       # its stage-2 vias and stubs
pad_xy = [p.GetPosition() for p in c21.Pads()]
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_VIA':
        if (r3(t.GetPosition().x / 1e6), r3(t.GetPosition().y / 1e6)) in old_vias:
            b.Remove(t)
    elif t.GetStart() in pad_xy or t.GetEnd() in pad_xy:
        b.Remove(t)
c21.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(140.6), pcbnew.FromMM(122.93)))

YB3 = 119.05
u1_ic3 = [20, 21, 22, 23, 25, 26, 27, 28]
ic3_pins = [21, 20, 19, 18, 17, 16, 15, 14]
rows3 = [119.5 + 0.4 * i for i in range(8)]
cs = [None, 15.8, 15.3, 14.8, 14.3, 13.8, 13.3, 12.8]          # x - y of each left-column diagonal
for i, (up, ip) in enumerate(zip(u1_ic3, ic3_pins)):
    net = net_of('U1', up)
    assert net == net_of('IC3', ip), (up, ip)
    drop_tracks(net)
    px, py = P('U1', up)
    x1, yp = bpin('IC3', ip)
    yh = rows3[i]
    tail = [(x1 + (yh - YB3), yh), (x1, YB3), (x1, yp)]
    if i == 0:    # top-row corner pin: up, up-left, west under IC2's pins, up-left to its row
        B.track(net, TH, [(px, py), (px, 124.1)])
        B.track(net, W, [(px, 124.1), (px - 3.1, 121.0), (138.0, 121.0), (136.5, yh)] + tail)
    else:
        xt = cs[i] + py
        B.track(net, TH, [(px, py), (xt, py)])
        B.track(net, W, [(xt, py), (cs[i] + yh, yh)] + tail)

# C21 vias (east of its pads, inside the pocket)
place_near_pad(B, 'C21', 1, ['E'])
place_near_pad(B, 'C21', 2, ['E'])

# ======================================================================================================
# ~OE: via under pin 22 of each shifter
# ======================================================================================================
for ic in ('IC1', 'IC2', 'IC3'):
    x, y = P(ic, 22)
    via('/~{OE}', x, 119.0)
    B.track('/~{OE}', W, [(x, y), (x, 119.0)])

B.save(sys.argv[1])
print('stage 5a done')
