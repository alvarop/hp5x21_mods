#!/usr/bin/env python3
"""How traces leave pads (a preference, not a rule): normal to a pad edge, and on elongated pads out of a short end.
Usage: check_exits.py board.kicad_pcb
- angled: the segment crosses the pad edge at 45 deg
- side:   it leaves a long rectangular pad (> 1.4 : 1) through a long side"""
import math, sys, pcbnew
from layout import OX, OY
b = pcbnew.LoadBoard(sys.argv[1]); mm = lambda v: v / 1e6
out = {'angled': [], 'side': []}
trk = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetShape() in (pcbnew.PAD_SHAPE_CIRCLE,) or p.HasHole(): continue
        c, sz = p.GetPosition(), p.GetSize(); w, h = mm(sz.x), mm(sz.y); a = math.radians(p.GetOrientationDegrees())
        for t in trk:
            if t.GetNetCode() != p.GetNetCode() or not p.IsOnLayer(t.GetLayer()): continue
            i, o = p.HitTest(t.GetStart()), p.HitTest(t.GetEnd())
            if i == o: continue
            s, e = (t.GetStart(), t.GetEnd()) if i else (t.GetEnd(), t.GetStart())
            dx, dy = e.x - s.x, e.y - s.y; L = math.hypot(dx, dy)
            u, v = (dx * math.cos(a) - dy * math.sin(a)) / L, (dx * math.sin(a) + dy * math.cos(a)) / L     # in the pad's frame
            k = f'{f.GetReference()}.{p.GetNumber()} {p.GetNetname()} w{mm(t.GetWidth()):.2f} ({mm(c.x) - OX:.2f},{mm(c.y) - OY:.2f}) -> ({mm(e.x) - OX:.2f},{mm(e.y) - OY:.2f})'
            if min(abs(u), abs(v)) > 0.1: out['angled'].append(k)
            elif max(w, h) / min(w, h) > 1.4 and (abs(u) > 0.9) != (w > h): out['side'].append(k)
for k, l in out.items():
    print(f'{k}: {len(l)}'); [print('   ', x) for x in sorted(l)]
