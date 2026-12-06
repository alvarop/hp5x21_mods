#!/usr/bin/env python3
"""Stage 1: copy Raspberry Pi's RP2350B minimal-design core-regulator copper onto our board.
Our U1 cluster (L1, C6, C7, R3, C9, C10) sits at the reference positions rotated -90 deg about U1, so the
reference copper is copied through the same transform. Reference B.Cu +1V1 trunks go to In2.Cu here.
Usage: stage1_core.py board.kicad_pcb  (edits in place)"""
import sys, pcbnew
from rlib import Board

REF = '/home/alvaro/Downloads/RP-010329-CA-1-RP2350B Minimal KiCAD/RPI-RP2350B-MINIMAL_R4-S1_public/RPI-RP2350B-MINIMAL_R4-S1.kicad_pcb'
R = pcbnew.LoadBoard(REF)
B = Board(sys.argv[1])
assert not any(t for t in B.b.GetTracks()), 'board already has copper: start from the unrouted board'
T = lambda x, y: (round(147.44 - (y - 100), 4), round(129.5 + (x - 100), 4))
mm = lambda v: (v.x / 1e6, v.y / 1e6)

CLUSTER = (100.3, 89.0, 107.0, 96.2)      # L1/C6/C7/R3/C9 corner, reference coords
PIN32 = (99.8, 104.0, 102.0, 108.5)       # pin 32 -> C10, reference coords
inbox = lambda p, bx: bx[0] <= p[0] <= bx[2] and bx[1] <= p[1] <= bx[3]

n_t = n_v = 0
for t in R.GetTracks():
    net = t.GetNetname()
    if t.GetClass() == 'PCB_VIA':
        p = mm(t.GetPosition())
        if net in ('GND', '+1V1') and (inbox(p, CLUSTER) or inbox(p, PIN32) or p in ((101.7, 97.8), (100.8, 102.3))):
            B.via(net, *T(*p), d=t.GetWidth(pcbnew.F_Cu) / 1e6, drill=t.GetDrill() / 1e6); n_v += 1
        continue
    s, e = mm(t.GetStart()), mm(t.GetEnd())
    if net not in ('GND', '+1V1', '/VREG_AVDD'):
        continue
    if t.GetLayer() == pcbnew.F_Cu and any(inbox(s, bx) and inbox(e, bx) for bx in (CLUSTER, PIN32)):
        B.track(net, t.GetWidth() / 1e6, [T(*s), T(*e)], 'F'); n_t += 1
    elif t.GetLayer() == pcbnew.B_Cu and net == '+1V1' and {s, e} & {(101.7, 92.8), (100.8, 107.22)}:
        B.track(net, t.GetWidth() / 1e6, [T(*s), T(*e)], 'In2'); n_t += 1   # trunk: B.Cu -> In2

n_z = 0
for z in R.Zones():
    if z.GetIsRuleArea() or z.GetLayer() != pcbnew.F_Cu or z.GetNetname() not in ('+1V1', '/VREG_LX', '+3V3', 'GND'):
        continue
    bb = z.Outline().BBox()
    c = (bb.Centre().x / 1e6, bb.Centre().y / 1e6)
    ring = z.GetNetname() == '+1V1' and abs(c[0] - 100) < 0.1 and abs(c[1] - 100) < 0.1   # +1V1 ring under the chip
    if not (ring or inbox(c, CLUSTER)):        # only the regulator corner (not e.g. the reference's crystal GND pour)
        continue
    o = z.Outline().Outline(0)
    pts = [T(o.CPoint(i).x / 1e6, o.CPoint(i).y / 1e6) for i in range(o.PointCount())]
    B.zone(z.GetNetname(), pts, 'F', z.GetAssignedPriority(), z.GetLocalClearance() / 1e6, z.GetMinThickness() / 1e6,
           solid=z.GetPadConnection() == pcbnew.ZONE_CONNECTION_FULL, name='RPI_REF_' + z.GetNetname().strip('/+'))
    n_z += 1

# Pins 10 and 51: C8/C11 sit ~1.2 mm closer to the chip than in the reference, leaving no room for the
# reference's outer via. Pin -> ring is a short inward stub instead, and pin -> cap a straight 0.2 mm stub.
for pin, cap in (('10', 'C8'), ('51', 'C11')):
    px, py = B.pad('U1', pin)
    cx, cy = B.pad(cap, '1')
    ring_y = 129.5 + (2.4 if py > 129.5 else -2.4)
    B.track('+1V1', 0.2, [(px, py), (px, ring_y)])
    B.track('+1V1', 0.2, [(px, py), (px, cy)] if abs(px - cx) < 0.02 else [(px, py), (cx, cy)])
print(f'copied {n_t} tracks, {n_v} vias, {n_z} zones')
B.save(sys.argv[1])
