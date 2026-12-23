#!/usr/bin/env python3
"""C60 + to R37, F.Cu only: straight out of R37, 45 deg, straight down into the pin. Same width as R37's other net. Usage: route_c60.py board"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); P = lambda r, n: b.FindFootprintByReference(r).FindPadByNumber(n)
p, q = P('R37', '2'), P('C60', '1'); assert p.GetNetname() == q.GetNetname() == 'Net-(C60-Pad1)'
W = {t.GetWidth() for t in b.GetTracks() if t.GetNetname() == 'Net-(U6-VBACKUP)' and t.GetClass() == 'PCB_TRACK'}; assert len(W) == 1, W
s, e = p.GetPosition(), q.GetPosition(); x1 = s.x + pcbnew.FromMM(1.0)
pts = [s, pcbnew.VECTOR2I(x1, s.y), pcbnew.VECTOR2I(e.x, s.y + e.x - x1), e]
for a, c in zip(pts, pts[1:]):
    t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(min(W)); t.SetLayer(pcbnew.F_Cu); t.SetNet(p.GetNet()); b.Add(t)
    print([round(v / 1e6 - 100, 3) for v in (a.x, a.y, c.x, c.y)], min(W) / 1e6)
b.BuildConnectivity(); pcbnew.SaveBoard(sys.argv[1], b)
