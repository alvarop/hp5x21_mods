#!/usr/bin/env python3
"""Stage 5d: clean-up after the manual review edits, so DRC has no warnings and check_rules.py passes.
Edits the board in place. Geometry only: no part moves, no topology changes.
- Core regulator via pairs (+1V1, GND by C6/C7): 0.6 mm vias at 0.6 mm pitch touched ring-to-ring, leaving a
  sliver of copper (connection_width). Same positions as the RPi layout, 0.45 / 0.25 vias: 0.15 mm apart.
- 90 deg T junctions -> 45 deg branches: U1 pins 68/69 +3V3 stub, VBUS_SNS at C56, +5V branch to TP1 and
  into the U3 feed vias.
- Residue: duplicate / overlapping stubs, sub-0.05 mm jogs, vias a few um off their track end, one GND stub
  a few degrees off 45."""
import sys, math, pcbnew
from rlib import Board
from viaplace import via_ok

B = Board(sys.argv[1])
b = B.b
mm = lambda v: v / 1e6
TOL = 0.003


def near(p, q):
    return abs(p[0] - q[0]) < TOL and abs(p[1] - q[1]) < TOL


def seg(net, a, c, layer='F.Cu'):
    """the track net/layer with end points a, c (either order)"""
    hit = []
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net and t.GetLayerName() == layer:
            s, e = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
            if (near(s, a) and near(e, c)) or (near(s, c) and near(e, a)):
                hit.append(t)
    assert len(hit) == 1, (net, a, c, layer, len(hit))
    return hit[0]


def drop(net, a, c, layer='F.Cu'):
    t = seg(net, a, c, layer)
    w = mm(t.GetWidth())
    b.Delete(t)
    return w


def via_at(net, p):
    hit = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == net
           and near((mm(t.GetPosition().x), mm(t.GetPosition().y)), p)]
    assert len(hit) == 1, (net, p, len(hit))
    return hit[0]


def move_via(net, p, q, d=None, drill=None, check=True):
    v = via_at(net, p)
    d = d or mm(v.GetWidth(pcbnew.F_Cu))
    drill = drill or mm(v.GetDrillValue())
    b.Delete(v)
    if check:
        assert via_ok(b, net, q[0], q[1], d, drill) is True, (net, q, via_ok(b, net, q[0], q[1], d, drill, why=True))
    B.via(net, q[0], q[1], d, drill)


F = lambda net, w, pts: B.track(net, w, pts)

# ---- core regulator via pairs: 0.45 / 0.25 at the RPi positions ----------------------------------------
for net, pts in (('+1V1', [(154.04, 131.2), (154.64, 131.2)]), ('GND', [(153.79, 133.6), (154.39, 133.6)])):
    for p in pts:
        b.Delete(via_at(net, p))
    for p in pts:
        assert via_ok(b, net, p[0], p[1], 0.45, 0.25) is True, (net, p, via_ok(b, net, p[0], p[1], 0.45, 0.25, why=True))
        B.via(net, p[0], p[1], 0.45, 0.25)

# ---- U1 pins 68/69 (+3V3): one pin link, 45 deg stub from pin 69 to its via --------------------------
drop('+3V3', (152.34, 130.1), (152.34, 130.3))                  # overlapped the pin link
drop('+3V3', (152.34, 130.3), (151.615, 130.3))                 # 90 deg T off the link
F('+3V3', 0.2, [(152.34, 130.1), (151.815, 130.1), (151.615, 130.3)])

# ---- VBUS_SNS: C56 branches off the pin-53 line at 45 deg ---------------------------------------------
drop('/VBUS_SNS', (148.44, 134.4), (148.44, 135.87))
drop('/VBUS_SNS', (148.44, 135.87), (149.5, 135.87))
drop('/VBUS_SNS', (148.44, 135.87), (148.44, 138.1))
F('/VBUS_SNS', 0.15, [(148.44, 134.4), (148.44, 135.5)])
F('/VBUS_SNS', 0.2, [(148.44, 135.5), (148.44, 138.1)])
F('/VBUS_SNS', 0.15, [(148.44, 135.5), (148.81, 135.87), (149.5, 135.87)])

# ---- +5V: TP1 branch leaves C30 at 45 deg; runs into the U3 feed via instead of the via-to-via link -----
drop('+5V', (179.55, 126.0), (179.6, 126.0))                    # 0.05 mm jog inside C30's pad
drop('+5V', (179.6, 127.0), (177.0, 127.0))
drop('+5V', (177.0, 127.0), (175.9, 127.0))
F('+5V', 0.5, [(179.6, 126.5), (179.1, 127.0), (177.0, 127.0)])
F('+5V', 0.5, [(177.0, 127.0), (176.59, 127.0), (176.3, 127.0), (175.9, 127.4)])   # R33 joins at 176.59

# ---- duplicates / residue --------------------------------------------------------------------------------
drop('/WL_ON', (142.54, 131.7), (141.75, 131.7))                # stage-2 stub left under the new breakout
drop('/+5V_A4', (173.24, 107.14), (173.24, 107.13))            # inside J2 pad 3
drop('/USB_DM', (152.34, 131.3), (152.362, 131.275))            # inside U1 pad 66 (RPi escape)
drop('+1V1', (152.337, 131.7), (152.362, 131.675))              # inside U1 pad 65 (RPi escape)
# +1V1 RPi escape: 0.024 mm jog between two collinear 45 deg pieces
drop('+1V1', (152.94, 131.675), (153.04, 131.575))
drop('+1V1', (153.04, 131.575), (153.064, 131.575))
drop('+1V1', (153.064, 131.575), (153.239, 131.4))
drop('+1V1', (153.239, 131.4), (154.44, 131.4))
F('+1V1', 0.15, [(152.94, 131.675), (153.215, 131.4), (154.44, 131.4)])
# C41 / C40 / U5 VDD: the C41 via sat on C40's diagonal with an overlapping stub: split the diagonal at the via
drop('+3V3', (104.4, 121.5), (104.5, 121.6))
w = drop('+3V3', (103.45, 120.55), (104.5, 121.6))
F('+3V3', w, [(103.45, 120.55), (104.4, 121.5), (104.5, 121.6)])
# C21 -> U1 pin 22: the hand-placed via sits exactly 0.127 from IO3_A and IO0_C; the diagonal into the pin
# had a 7 um jog and ran at 0.127 from IO0_C. Step east out of the via, then a 45 deg centred between the two
# bus traces (x - y = 14.85, 0.214 clear each side), then straight into the pin.
drop('+3V3', (140.958, 126.238), (140.965, 126.238))
drop('+3V3', (140.965, 126.238), (141.627, 126.9))
drop('+3V3', (141.627, 126.9), (142.54, 126.9))
F('+3V3', 0.15, [(140.958, 126.238), (141.088, 126.238), (141.75, 126.9), (142.54, 126.9)])
# IO5_C: 12 um jog before the breakout
drop('/IO5_C_3V', (141.788, 125.9), (141.8, 125.9))
drop('/IO5_C_3V', (141.8, 125.9), (142.0, 126.1))
drop('/IO5_C_3V', (142.0, 126.1), (142.54, 126.1))
F('/IO5_C_3V', 0.15, [(141.788, 125.9), (141.988, 126.1), (142.54, 126.1)])
# ~OE: via 45 um off the end of its 45 deg piece -> meet the via exactly
drop('/~{OE}', (158.5, 122.155), (158.5, 122.2))
drop('/~{OE}', (158.5, 122.2), (157.6, 123.1))
drop('/~{OE}', (157.6, 123.1), (155.6, 123.1))
F('/~{OE}', 0.2, [(155.6, 123.1), (157.555, 123.1), (158.5, 122.155)])
# vias a few um off their track ends: put them on the end
drop('+3V3', (129.58, 117.78), (129.6, 117.8))
move_via('+3V3', (129.6, 117.8), (129.58, 117.78))
drop('GND', (175.063, 126.2), (175.079, 126.217))
drop('GND', (174.51, 126.2), (175.063, 126.2))
# R14 GND: via 17 um north, onto the stub's line (hand-placed between R14 and the +5V trunk; tighter than
# via_ok's pad margin, DRC and check_rules decide)
# 0.45 / 0.25 (board standard): 0.508 on the stub's line is 0.139 from the +5V B.Cu trunk
move_via('GND', (175.079, 126.217), (175.079, 126.2), 0.45, 0.25, check=False)
F('GND', 0.152, [(174.51, 126.2), (175.079, 126.2)])
# C12 GND stub: 46 deg -> 45 deg (via 30 um east)
drop('GND', (154.73, 129.45), (155.335, 128.815))
move_via('GND', (155.335, 128.815), (155.365, 128.815))
F('GND', 0.2, [(154.73, 129.45), (155.365, 128.815)])

# ---- junctions without a vertex: split the through segment so every junction is a node -----------------
def split(net, a, c, pts, layer='F.Cu'):
    w = drop(net, a, c, layer)
    pts = sorted(pts, key=lambda p: math.dist(a, p))
    B.track(net, w, [a] + pts + [c], layer[0])


split('/+5V_A4', (172.44, 109.5), (130.175, 109.5), [(172.0, 109.5), (166.8, 109.5), (165.815, 109.5), (149.975, 109.5)], 'B.Cu')
split('+5V', (179.6, 126.0), (179.6, 128.4), [(179.6, 126.5)])
split('+5V', (172.9, 122.9), (172.9, 114.1), [(172.9, 114.48)], 'B.Cu')

B.save(sys.argv[1])
print('stage 5d done')
