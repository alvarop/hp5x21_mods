#!/usr/bin/env python3
"""Stage 6: a via next to every GND / +3V3 surface pad that has none yet. Usage: stage6_planevias.py board"""
import sys, pcbnew
from rlib import Board
from viaplace import place_near_pad
B = Board(sys.argv[1]); b = B.b
b.BuildConnectivity(); con = b.GetConnectivity()
def reaches_via(p):
    todo, seen = [p], set()
    while todo:
        it = todo.pop()
        if it.m_Uuid.AsString() in seen: continue
        seen.add(it.m_Uuid.AsString())
        if it.GetClass() == 'PCB_VIA': return True
        if it.GetClass() == 'PAD' and it.HasHole(): return True
        todo += [c for c in con.GetConnectedItems(it) if c.GetClass() in ('PCB_TRACK', 'PCB_VIA', 'PAD')]
    return False
bad = []
for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    if f.GetReference() == 'U1': continue
    done = set()
    for p in f.Pads():
        if p.GetNetname() not in ('GND', '+3V3') or p.GetNumber() in done: continue
        done.add(p.GetNumber())
        if p.HasHole() or reaches_via(p): continue
        big = min(p.GetBoundingBox().GetWidth(), p.GetBoundingBox().GetHeight()) > 0.9e6
        try: place_near_pad(B, f.GetReference(), p.GetNumber(), ('N', 'S', 'W', 'E', 'NW', 'NE', 'SW', 'SE'), gap=0.12, stub=0.5 if big else 0.25); b.BuildConnectivity(); con = b.GetConnectivity()
        except RuntimeError as e: bad.append(str(e))
print('\n'.join(bad) or 'all plane pads have a via')
B.save(sys.argv[1])
